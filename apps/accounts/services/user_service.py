from django.db import transaction
from django.contrib.auth import get_user_model
from apps.core.services.base import BaseService
from apps.core.models import Role
from apps.teams.services import TeamService
from apps.audit.models import AuditLog

User = get_user_model()

from django.utils import timezone
from apps.accounts.models import RoleHistory

class UserService(BaseService):
    def create_user(self, email, password, first_name, last_name, employee_id=None, phone_number=None, address=None, avatar=None, role_name=None, team_id=None, reports_to_id=None, is_active=True):
        """
        Creates a new internal user (Employee).
        """
        self.check_permission('user.create')
        
        with transaction.atomic():
            user = User.objects.create_user(
                username=email, 
                email=email,
                password=password,
                first_name=first_name,
                last_name=last_name,
                employee_id=employee_id,
                phone_number=phone_number,
                address=address,
                avatar=avatar,
                is_active=is_active,
                is_staff=True,
                reports_to_id=reports_to_id
            )
            
            AuditLog.objects.create(
                actor=self.actor,
                action='CREATE',
                target_model='User',
                target_id=str(user.id),
                changes={'email': email, 'employee_id': employee_id, 'is_staff': True, 'reports_to_id': reports_to_id}
            )
            
            if role_name:
                self.assign_role(user, role_name, reason="Initial Assignment")
                
            if team_id:
                self.assign_team(user, team_id)
                
            return user

    def update_user(self, user, data, files=None):
        """
        Updates user details.
        """
        self.check_permission('user.update')
        
        with transaction.atomic():
            updated = False
            changes = {}
            # Update basic fields
            for field in ['first_name', 'last_name', 'email', 'is_active', 'employee_id', 'phone_number', 'address', 'reports_to']:
                # validation for reports_to done by serializer/form usually, here we expect object or ID if logic allows
                # simplify: reports_to is passing ID or object? data usually has cleaned_data
                if field == 'reports_to' and 'reports_to' in data:
                     # special handling if data['reports_to'] is a User object
                     if user.reports_to != data['reports_to']:
                         changes['reports_to'] = str(data['reports_to'])
                         user.reports_to = data['reports_to']
                         updated = True
                elif field in data and getattr(user, field) != data[field]:
                    changes[field] = data[field]
                    setattr(user, field, data[field])
                    updated = True
            
            # Update file fields if present
            if files and 'avatar' in files:
                user.avatar = files['avatar']
                updated = True
                changes['avatar'] = 'Updated'

            if 'password' in data and data['password']:
                user.set_password(data['password'])
                updated = True
                changes['password'] = 'Changed'
                
            if updated:
                user.save()
                AuditLog.objects.create(
                    actor=self.actor,
                    action='UPDATE',
                    target_model='User',
                    target_id=str(user.id),
                    changes=changes
                )
            
            # Handle Roles
            if 'roles' in data and data['roles']:
                # Assuming single role assignment for this flow
                self.assign_role(user, data['roles'][0], reason="Role Update", replace_existing=True)
                
            if 'team_id' in data:
                 self.assign_team(user, data['team_id'])

            return user

    def assign_role(self, user, role_name, reason=None, replace_existing=False):
        """
        Assigns a role and tracks history.
        If replace_existing is True, ends all current roles.
        """
        self.check_permission('user.assign_role')
        try:
            new_role = Role.objects.get(name=role_name)
            
            # Check if user already has this role to avoid duplicate history if not changing
            if new_role in user.roles.all() and not replace_existing:
                return

            with transaction.atomic():
                if replace_existing:
                    # End existing roles in history
                    current_roles = user.roles.all()
                    for role in current_roles:
                        # Find open history entry
                        history_entry = RoleHistory.objects.filter(user=user, role=role, end_date__isnull=True).first()
                        if history_entry:
                            history_entry.end_date = timezone.now().date()
                            history_entry.save()
                    
                    user.roles.clear()

                user.roles.add(new_role)
                
                # Create history entry
                RoleHistory.objects.create(
                    user=user,
                    role=new_role,
                    reason=reason or "Role Assignment",
                    start_date=timezone.now().date()
                )

        except Role.DoesNotExist:
            pass

    def assign_team(self, user, team_id):
        # Delegate to TeamService to ensure consistency (e.g. Profile creation)
        # We instantiate TeamService with the same actor
        team_service = TeamService(self.actor)
        # Note: TeamService auditing and logic handles strictness
        # Was assign_to_team, now add_member
        team_service.add_member(team_id=team_id, user_id=user.id)

