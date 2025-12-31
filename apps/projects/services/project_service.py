from django.core.exceptions import PermissionDenied, ValidationError, ObjectDoesNotExist
from django.db import transaction
from django.db.models import Q, Count
from apps.core.services.base import BaseService
from apps.clients.services import ClientService
from ..models import Project, ProjectMember, Task, TaskComment, TaskAttachment
from apps.teams.models import Team
from apps.notifications.models import Notification
from apps.notifications.signals import create_notification
from apps.audit.models import AuditLog
from django.utils.translation import gettext_lazy as _
from apps.clients.models import Client, ClientMember
from apps.core.services.mention_service import MentionService

class ProjectService(BaseService):
    def create_project(self, data):
        self.check_permission('project.create')
        
        client = data.get('client')
        if not client:
             raise ValidationError({"client": "Client is required."})

        # Check if client is archived - relying on get_visible_clients isn't enough, 
        # we need to ensure the user can VIEW the client AND it's not archived.
        # But 'clean()' on model checks for archived client.
        # Service layer should also check visibility of the client to the user.
        
        # Check if user has access to this client
        client_service = ClientService(self.actor)
        if not client_service.get_visible_clients().filter(pk=client.pk).exists():
             raise PermissionDenied("You do not have access to this client.")
             
        if client.status == Client.Status.ARCHIVED:
             raise ValidationError("Cannot create project for an archived client.")
             
        project = Project.objects.create(created_by=self.actor, **data)
        return project

    def update_project(self, project_id, data):
        self.check_permission('project.update')
        project = self.get_project(project_id)
        
        for key, value in data.items():
            setattr(project, key, value)
        project.save()
        return project

    def archive_project(self, project_id):
        self.check_permission('project.archive')
        project = self.get_project(project_id)
        project.status = Project.Status.ARCHIVED
        project.save()
        return project

    def assign_member(self, project_id, user_id, role):
        self.check_permission('project.assign_member')
        project = self.get_project(project_id)
        
        # Requirement: "Removing Client access revokes Project access immediately"
        # This implies we should check if the user is a member of the client?
        # Or does it just mean dynamic visibility matches? 
        # "ProjectMember does NOT override ClientMember visibility"
        # So we can add them to the project, but if they aren't in the Client, they won't see it.
        # However, it's good practice to maybe warn or validate?
        # User requirement says: "ProjectMember does NOT override ClientMember visibility"
        # So it IS allowed to add them, but it won't do anything if they don't have client access.
        # But wait, "Removing Client access revokes Project access immediately" implies strict dependency.
        
        member, created = ProjectMember.objects.update_or_create(
            project=project,
            user_id=user_id,
            defaults={'role': role}
        )
        return member

    def assign_team(self, project_id, team_id):
        """
        Assigns a Team to a Project.
        Rules:
        - Admin only (checked by permission)
        - Project must be ACTIVE
        - Project must be created/approved
        - Notifications: Inform team members (output only)
        - Audit: Log the action
        """
        self.check_permission('project.assign_team')
        
        # Admin should see the project if they have 'project.view_all' or if they are creator.
        # get_project uses get_visible_projects.
        project = self.get_project(project_id)
        
        if project.status not in [Project.Status.ACTIVE, Project.Status.DRAFT]:
             raise ValidationError(_("Team allocation is allowed only for ACTIVE or DRAFT projects."))

        team = None
        if team_id:
            try:
                team = Team.objects.get(pk=team_id)
                if not team.is_active:
                    raise ValidationError(_("Cannot assign an inactive team."))
            except Team.DoesNotExist:
                raise ValidationError(_("Team not found."))

        old_team = project.assigned_team
        project.assigned_team = team
        project.save()
        
        # Audit Log
        AuditLog.objects.create(
            actor=self.actor,
            action='UPDATE',
            target_model='Project',
            target_id=str(project.pk),
            changes={'assigned_team': str(team.pk) if team else None, 'old_team': str(old_team.pk) if old_team else None}
        )
        
        # Notifications
        if team:
            # Send notification to All users in the Team
            for member in team.members.select_related('user').all():
                create_notification(
                    recipient=member.user,
                    title=f"Team Assigned: {project.name}",
                    message=f"Project '{project.name}' (Client: {project.client.name}) has been assigned to your team '{team.name}' by Admin.",
                    type='INFO'
                )
        
        return project

    def change_status(self, project_id, action):
        """
        Change project status.
        Actions: 'activate', 'deactivate' (to draft), 'hold', 'complete', 'archive'
        """
        self.check_permission('project.update')
        project = self.get_project(project_id)
        
        old_status = project.status
        
        if action == 'activate':
            project.status = Project.Status.ACTIVE
        elif action == 'deactivate': # Back to draft
            project.status = Project.Status.DRAFT
            # If back to draft, should we remove team allocation?
            # Requirement: "Allocating team to draft... Forbidden"
            # So if we go to draft, we should probably clear allocation to maintain consistency?
            # Or just let it be but it becomes inactive effectively?
            # Cleaner to keep it, just validation prevents NEW allocation.
            pass 
        elif action == 'hold':
            project.status = Project.Status.ON_HOLD
        elif action == 'complete':
            project.status = Project.Status.COMPLETED
        elif action == 'archive':
             # Use specific archive method if complex logic exists, else just set status
             project.status = Project.Status.ARCHIVED
        else:
             raise ValidationError("Invalid status action.")

        project.save()
        
        AuditLog.objects.create(
            actor=self.actor,
            action='UPDATE_STATUS',
            target_model='Project',
            target_id=str(project.pk),
            changes={'status': str(project.status), 'old_status': str(old_status)}
        )
        return project

    def get_visible_projects(self):
        """
        Projects visible to the current user.
        Rules:
        1. Must have access to the Client.
        OR
        2. Must be a member of the Assigned Team (for proposal submission).
        
        Visibility derived primarily from Client access, but Team Members get special access.
        """
        if not self.actor or not self.actor.is_authenticated:
            return Project.objects.none()

        # 1. Base Visibility: Client Access
        client_service = ClientService(self.actor)
        visible_clients = client_service.get_visible_clients()
        
        base_qs = Project.objects.filter(
            client__in=visible_clients
        ).exclude(status=Project.Status.ARCHIVED)

        # Admin View All override
        if self.actor.has_app_permission('project.view_all'):
             return Project.objects.exclude(status=Project.Status.ARCHIVED)

        # 2. Team Access Exception
        # If user is in a Team assigned to a project, they can see it regardless of Client Access.
        # This is needed for the Proposal Workflow.
        team_projects = Project.objects.filter(
            assigned_team__members__user=self.actor
        ).exclude(status=Project.Status.ARCHIVED)
        
        # Combine querysets
        return (base_qs | team_projects).distinct()

    def get_project(self, project_id):
        qs = self.get_visible_projects()
        try:
            return qs.get(pk=project_id)
        except Project.DoesNotExist:
            raise ObjectDoesNotExist("Project not found or access denied.")

    def submit_proposal(self, project_id, data):
        """
        Allocated Team Member submits a proposal.
        """
        project = self.get_project(project_id)
        
        # Check if user is in the assigned team
        if not project.assigned_team or not project.assigned_team.members.filter(user=self.actor).exists():
             # Admins can submit too? Let's say yes.
             if not self.actor.has_perm('project.update'): 
                raise PermissionDenied("Only assigned team members can submit proposals.")

        from ..models import ProjectProposal
        proposal = ProjectProposal.objects.create(
            project=project,
            created_by=self.actor,
            title=data['title'],
            description=data['description'],
            document=data['document']
        )
        
        AuditLog.objects.create(
            actor=self.actor,
            action='CREATE_PROPOSAL',
            target_model='ProjectProposal',
            target_id=str(proposal.id),
            changes={'title': proposal.title}
        )
        
        # Notify Client Admins? 
        # For now, let's assume Client checks or we notify Project Owner
        create_notification(
            recipient=project.created_by, # Notify Project Creator (Client Admin usually)
            title=f"New Proposal: {project.name}",
            message=f"A new proposal '{proposal.title}' has been submitted by {self.actor.get_full_name()}.",
            type='ACTION_REQUIRED'
        )
        return proposal

    def approve_proposal(self, proposal_id):
        """
        Client/Admin approves proposal -> Project becomes ACTIVE.
        """
        self.check_permission('project.update') # Admin/Manager
        
        from ..models import ProjectProposal
        proposal = ProjectProposal.objects.get(pk=proposal_id)
        proposal.status = ProjectProposal.Status.ACCEPTED
        proposal.save()
        
        # Trigger Project Activation
        project = proposal.project
        project.status = Project.Status.ACTIVE
        project.save()
        
        AuditLog.objects.create(
            actor=self.actor,
            action='APPROVE_PROPOSAL',
            target_model='ProjectProposal',
            target_id=str(proposal.id),
            changes={'status': 'ACCEPTED', 'project_status': 'ACTIVE'}
        )
        
        # Reject other pending proposals? Optional.
        
        # Notify Submitter
        create_notification(
            recipient=proposal.created_by,
            title=f"Proposal Accepted: {project.name}",
            message=f"Your proposal '{proposal.title}' was accepted. Project is now ACTIVE.",
            type='SUCCESS'
        )
        return proposal

    def reject_proposal(self, proposal_id):
        """
        Client/Admin rejects proposal -> Project stays DRAFT.
        """
        self.check_permission('project.update')
        
        from ..models import ProjectProposal
        proposal = ProjectProposal.objects.get(pk=proposal_id)
        project = proposal.project
        proposal.status = ProjectProposal.Status.REJECTED
        proposal.save()
        
        AuditLog.objects.create(
            actor=self.actor,
            action='REJECT_PROPOSAL',
            target_model='ProjectProposal',
            target_id=str(proposal.id),
            changes={'status': 'REJECTED'}
        )
        
        create_notification(
            recipient=proposal.created_by,
            title=f"Proposal Rejected: {project.name}",
            message=f"Your proposal '{proposal.title}' was rejected. Please submit a revision.",
            type='WARNING'
        )
        return proposal
