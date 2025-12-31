from django.core.exceptions import PermissionDenied, ValidationError, ObjectDoesNotExist
from django.db.models import Q
from ..models import Project, ProjectMember, Task, TaskComment, TaskAttachment
from apps.teams.models import TeamMember, TeamProject
from apps.clients.models import ClientMember
from apps.clients.services import ClientService
from apps.core.services.mention_service import MentionService
from django.utils.translation import gettext_lazy as _

class TaskService:
    @staticmethod
    def create_task(creator, project : Project, data : dict) -> Task:
        """
        Creates a task enforcing Admin/Team Lead rules.
        """
        # Determine Source
        is_admin = creator.is_superuser or creator.is_staff
        # Check if user is a Project Lead
        is_project_lead = ProjectMember.objects.filter(project=project, user=creator, role=ProjectMember.Role.LEAD).exists()
        
        # Check if user is a Team Lead of an assigned team
        is_assigned_team_lead = False
        project_team_ids = TeamProject.objects.filter(project=project).values_list('team_id', flat=True)
        if project_team_ids:
             is_assigned_team_lead = TeamMember.objects.filter(
                 team_id__in=project_team_ids, 
                 user=creator, 
                 role=TeamMember.Role.LEAD
             ).exists()

        task_source = None
        if is_admin:
             task_source = Task.TaskSource.ADMIN
        elif is_project_lead or is_assigned_team_lead:
            task_source = Task.TaskSource.TEAM_LEAD
        else:
             raise PermissionDenied(_("Only Admins and Team Leads can create tasks."))

        # Validate Team Lead Scope
        if task_source == Task.TaskSource.TEAM_LEAD:
             # If they are a team lead, they must be linked to the project either via ProjectMember or TeamProject
             has_access = False
             if is_project_lead:
                  has_access = True
             if is_assigned_team_lead:
                  has_access = True
                  
             if not has_access:
                  # This technically shouldn't be reached if logic above stands, but good for safety
                  raise ValidationError(_("Team Leads can only create tasks for projects they are members of."))

        task = Task(
            project=project,
            created_by=creator,
            task_source=task_source,
            title=data.get('title'),
            description=data.get('description', ''),
            priority=data.get('priority', Task.Priority.MEDIUM),
            deadline=data.get('deadline'),
            due_date=data.get('deadline').date() if data.get('deadline') else None
        )
        task.save()
        
        if 'labels' in data:
            task.labels.set(data['labels'])
            
        if 'assigned_to' in data and data['assigned_to']:
            TaskService.assign_task(task, data['assigned_to'])
            
        return task

    @staticmethod
    def assign_task(task : Task, user):
        """
        Assigns a task to a user enforcing visibility rules.
        """
        if not user:
            task.assigned_to = None
            task.save()
            return

        # Visibility Check
        client = task.project.client
        is_client_member = ClientMember.objects.filter(client=client, user=user).exists()
        
        # Check Team Membership
        is_team_member = False
        if task.project.assigned_team:
             is_team_member = task.project.assigned_team.members.filter(user=user).exists()
        
        # Also check other assigned teams via TeamProject link?
        if not is_team_member:
             linked_team_ids = TeamProject.objects.filter(project=task.project).values_list('team_id', flat=True)
             if linked_team_ids:
                  is_team_member = TeamMember.objects.filter(team_id__in=linked_team_ids, user=user).exists()

        if not is_client_member and not is_team_member:
            raise ValidationError(_("Cannot assign task: User is not a member of the client or assigned team."))
        
        task.assigned_to = user
        task.save()

    @staticmethod
    def change_status(task : Task, user, new_status):
        """
        Changes task status.
        Only assigned employee can change status.
        Admin can override.
        """
        if task.assigned_to != user and not (user.is_superuser or user.is_staff):
            raise PermissionDenied(_("Only the assigned user or an admin can change the status."))
            
        task.status = new_status
        task.save()

    @staticmethod
    def add_comment(task : Task, user, body, attachments=None):
        """
        Adds a comment to a task.
        """
        comment = TaskComment.objects.create(
            task=task,
            author=user,
            body=body
        )
        
        if attachments:
            for file in attachments:
                TaskAttachment.objects.create(comment=comment, file=file)
                
        # Trigger Mentions
        MentionService.process_mentions(
            text=body,
            source_object=comment,
            actor=user,
            title_template="Mentioned in Task: {source}",
            message_template="{actor} mentioned you in a comment on task '{source}'"
        )

        return comment

    @staticmethod
    def clone_task(task : Task, creator):
        """
        Clones a task.
        Clones: Title, Description, Labels.
        Does NOT clone: Status, Comments, Attachments.
        """
        new_task = Task.objects.create(
            project=task.project,
            title=task.title,
            description=task.description,
            priority=task.priority,
            created_by=creator,
            deadline=task.deadline,
            due_date=task.deadline.date() if task.deadline else None
        )
        
        # Recalculate source
        is_admin = creator.is_superuser or creator.is_staff
        is_team_lead = ProjectMember.objects.filter(project=task.project, user=creator, role=ProjectMember.Role.LEAD).exists()
        
        if is_admin:
             new_task.task_source = Task.TaskSource.ADMIN
        elif is_team_lead:
            new_task.task_source = Task.TaskSource.TEAM_LEAD
        else:
             raise PermissionDenied(_("Only Admins and Team Leads can clone tasks."))
             
        new_task.save()
        new_task.labels.set(task.labels.all())
        
        return new_task

    @staticmethod
    def get_visible_tasks(user):
        """
        Tasks visible to the current user.
        Inherits from Project -> Client.
        """
        if not user or not user.is_authenticated:
            return Task.objects.none()

        # Admin View All
        if user.is_superuser or user.is_staff: # Or explicit permission
             return Task.objects.all()

        # Standard users: If they can see the client, they can see the project.
        client_service = ClientService(user)
        visible_clients = client_service.get_visible_clients()
        
        return Task.objects.filter(
            Q(project__client__in=visible_clients) | 
            Q(project__assigned_team__members__user=user) |
            Q(project__assigned_teams__team__members__user=user)
        ).distinct()
