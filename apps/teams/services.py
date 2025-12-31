from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.db.models import Q
from apps.core.services.base import BaseService
from .models import Team, TeamMember, TeamProject
from apps.projects.models import Project
from apps.clients.models import ClientMember
from django.contrib.auth import get_user_model
from apps.audit.models import AuditLog

User = get_user_model()

class TeamService(BaseService):
    def create_team(self, name, description, created_by_id=None):
        self.check_permission('team.create')
        
        # fallback if created_by_id not passed, use actor
        created_by = self.actor
        if created_by_id:
             created_by = User.objects.get(pk=created_by_id)

        team = Team.objects.create(
            name=name,
            description=description,
            created_by=created_by
        )
        AuditLog.objects.create(
                actor=self.actor,
                action='CREATE',
                target_model='Team',
                target_id=str(team.id),
                changes={'name': name}
        )
        return team

    def update_team(self, team_id, name, description, is_active=None):
        self.check_permission('team.manage_members') # or team.update if separate
        
        team = Team.objects.get(pk=team_id)
        changes = {}
        if team.name != name:
            changes['name'] = name
            team.name = name
        if team.description != description:
            changes['description'] = description
            team.description = description
        if is_active is not None and team.is_active != is_active:
             changes['is_active'] = is_active
             team.is_active = is_active
             
        if changes:
             team.save()
             AuditLog.objects.create(
                actor=self.actor,
                action='UPDATE',
                target_model='Team',
                target_id=str(team.id),
                changes=changes
             )
        return team

    def add_member(self, team_id, user_id, role=TeamMember.Role.MEMBER):
        self.check_permission('team.manage_members')
        
        team = Team.objects.get(pk=team_id)
        user = User.objects.get(pk=user_id)
        
        # VALIDATION: Check visibility of all linked projects
        linked_projects = TeamProject.objects.filter(team=team).select_related('project__client')
        
        for tp in linked_projects:
            # User must be ClientMember of project.client
            has_access = ClientMember.objects.filter(
                client=tp.project.client, 
                user=user
            ).exists()
            
            if not has_access:
                raise ValidationError(f"User {user.email} does not have access to Client '{tp.project.client.name}' (Project: {tp.project.name}). Cannot add to team.")

        # VALIDATION: User cannot be in multiple teams (Single Team Rule)
        # Check if user is already a member of ANY other team
        # We exclude the current team just in case this is a role update (though get_or_create handles that)
        existing_teams = TeamMember.objects.filter(user=user).exclude(team=team)
        if existing_teams.exists():
            current_team_name = existing_teams.first().team.name
            raise ValidationError(f"User {user.email} is already in team '{current_team_name}'. They must be removed from that team before joining a new one.")

        member, created = TeamMember.objects.get_or_create(
            team=team,
            user=user,
            defaults={'role': role}
        )
        
        if not created and member.role != role:
             member.role = role
             member.save()

        AuditLog.objects.create(
                actor=self.actor,
                action='UPDATE',
                target_model='Team',
                target_id=str(team.id),
                changes={'added_member': str(user.email), 'role': role}
        )
        return member

    def remove_member(self, team_id, user_id):
        self.check_permission('team.manage_members')
        
        TeamMember.objects.filter(team_id=team_id, user_id=user_id).delete()
        
        AuditLog.objects.create(
                actor=self.actor,
                action='UPDATE',
                target_model='Team',
                target_id=str(team_id),
                changes={'removed_member': str(user_id)}
        )

    def link_project(self, team_id, project_id):
        self.check_permission('team.manage_members') # or similar
        
        team = Team.objects.get(pk=team_id)
        project = Project.objects.get(pk=project_id)
        
        # VALIDATION: All current team members must have visibility
        members = team.members.select_related('user')
        
        for member in members:
             has_access = ClientMember.objects.filter(
                 client=project.client,
                 user=member.user
             ).exists()
             
             if not has_access:
                  raise ValidationError(f"Team member '{member.user.email}' does not have access to Client '{project.client.name}'. Cannot link project.")

        tp, created = TeamProject.objects.get_or_create(team=team, project=project)
        
        if created:
            AuditLog.objects.create(
                    actor=self.actor,
                    action='UPDATE',
                    target_model='Team',
                    target_id=str(team.id),
                    changes={'linked_project': project.name}
            )
            
            # NOTIFICATION: Notify all team members regarding allocation
            from apps.notifications.models import Notification
            for member in members:
                Notification.objects.create(
                    recipient=member.user,
                    title="New Project Allocated",
                    message=f"Team '{team.name}' has been allocated to project '{project.name}'.",
                    notification_type='INFO'
                )
        return tp

    def unlink_project(self, team_id, project_id):
        self.check_permission('team.manage_members')
        TeamProject.objects.filter(team_id=team_id, project_id=project_id).delete()
        
    def get_user_teams(self, user):
        return Team.objects.filter(members__user=user, is_active=True)
