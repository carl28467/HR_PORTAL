from django.core.exceptions import PermissionDenied, ObjectDoesNotExist
from django.db import transaction
from django.db.models import Q
from apps.core.services.base import BaseService
from .models import Client, ClientMember
from apps.audit.models import AuditLog

class ClientService(BaseService):
    def create_client(self, data):
        self.check_permission('client.create')
        
        # Extract user data if present
        password = data.pop('password', None)
        password_confirm = data.pop('password_confirm', None) 
        
        with transaction.atomic():
            client = Client.objects.create(**data)
            AuditLog.objects.create(
                    actor=self.actor,
                    action='CREATE',
                    target_model='Client',
                    target_id=str(client.id),
                    changes=data
            )
            
            # Create user if password provided and email exists
            if password and client.contact_email:
                from django.contrib.auth import get_user_model
                User = get_user_model()
                
                # Check if user already exists
                if not User.objects.filter(email=client.contact_email).exists():
                    # Get names from client name or use placeholder
                    first_name = client.name
                    last_name = "Client"
                    
                    user = User.objects.create_user(
                        username=client.contact_email,
                        email=client.contact_email,
                        password=password,
                        first_name=first_name,
                        last_name=last_name,
                        phone_number=client.contact_phone
                    )
                    
                    # Assign Viewer role (handled by assign_user, but we do it manually to ensure 'Client' role)
                    self.assign_user(client.id, user.id, ClientMember.Role.OWNER)
                    
                    # Assign 'Client' system role
                    from apps.core.models import Role
                    client_role, _ = Role.objects.get_or_create(name="Client", defaults={'description': 'External Client User'})
                    user.roles.add(client_role)
        
        return client

    def update_client(self, client_id, data):
        self.check_permission('client.update')
        client = Client.objects.get(pk=client_id)
        
        for key, value in data.items():
            setattr(client, key, value)
        client.save()
        AuditLog.objects.create(
                actor=self.actor,
                action='UPDATE',
                target_model='Client',
                target_id=str(client.id),
                changes=data
        )
        return client

    def archive_client(self, client_id):
        self.check_permission('client.archive')
        client = Client.objects.get(pk=client_id)
        client.status = Client.Status.ARCHIVED
        client.save()
        AuditLog.objects.create(
                actor=self.actor,
                action='ARCHIVE',
                target_model='Client',
                target_id=str(client.id),
                changes={'status': 'ARCHIVED'}
        )
        return client

    def unarchive_client(self, client_id):
        self.check_permission('client.archive') # Using same permission for unarchiving
        client = Client.objects.get(pk=client_id)
        client.status = Client.Status.ACTIVE
        client.save()
        AuditLog.objects.create(
                actor=self.actor,
                action='UNARCHIVE',
                target_model='Client',
                target_id=str(client.id),
                changes={'status': 'ACTIVE'}
        )
        return client

    def assign_user(self, client_id, user_id, role):
        self.check_permission('client.assign_user')
        
        # Ensure client exists
        client = Client.objects.get(pk=client_id)
        
        # Create or update membership
        member, created = ClientMember.objects.update_or_create(
            client_id=client_id,
            user_id=user_id,
            defaults={'role': role}
        )
        AuditLog.objects.create(
                actor=self.actor,
                action='ASSIGN_USER',
                target_model='ClientMember',
                target_id=str(member.id),
                changes={'client_id': client_id, 'user_id': user_id, 'role': role}
        )
        return member

    def remove_user(self, client_id, user_id):
        self.check_permission('client.assign_user')
        
        try:
            member = ClientMember.objects.get(client_id=client_id, user_id=user_id)
            member_id = member.id # capture for log
            member.delete()
            
            AuditLog.objects.create(
                actor=self.actor,
                action='REMOVE_USER',
                target_model='ClientMember',
                target_id=str(member_id),
                changes={'client_id': client_id, 'user_id': user_id}
            )
        except ClientMember.DoesNotExist:
            pass # Idempotent

    def get_visible_clients(self):
        """
        Returns clients visible to the current user.
        """
        if not self.actor or not self.actor.is_authenticated:
            return Client.objects.none()

        # If user has global view permission, return all? 
        # Or does 'client.view' mean "Can view clients I am assigned to"?
        # Usually Admins see all.
        
        if self.actor.has_app_permission('client.view_all'):
             return Client.objects.exclude(status=Client.Status.ARCHIVED)

        if self.actor.has_app_permission('client.view'):
            # Return assigned clients OR clients of assigned projects (via Member or Team)
            return Client.objects.filter(
                Q(members__user=self.actor) |
                Q(projects__members__user=self.actor) |
                Q(projects__assigned_team__members__user=self.actor) |
                Q(projects__assigned_teams__team__members__user=self.actor)
            ).exclude(status=Client.Status.ARCHIVED).distinct()
            
        return Client.objects.none()

    def get_client(self, client_id):
        """
        Get a single client if visible.
        """
        qs = self.get_visible_clients()
        return qs.get(pk=client_id)
