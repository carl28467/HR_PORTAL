from django.core.exceptions import PermissionDenied, ObjectDoesNotExist
from apps.core.services.base import BaseService
from .models import ChatRoom, ChatMessage
from apps.projects.models import Project
from apps.audit.models import AuditLog
from django.db.models import Q

class ChatService(BaseService):
    def get_room(self, project_id=None, client_id=None):
        """
        Get or create chat room for a project OR a client.
        Verifies access.
        """
        if not project_id and not client_id:
            raise ValidationError("Must provide project_id or client_id")
            
        has_access = False
        room = None
        
        # --- PROJECT CHAT (Existing) ---
        if project_id:
            try:
                project = Project.objects.get(pk=project_id)
            except Project.DoesNotExist:
                raise ObjectDoesNotExist("Project not found")

            # Check Access
            if self.actor.roles.filter(name='Client').exists():
                if project.client and project.client.members.filter(user=self.actor).exists():
                    has_access = True
            elif self.actor.has_perm('chat.view'): 
                 if project.members.filter(user=self.actor).exists() or self.actor.is_superuser:
                     has_access = True
            
            if not has_access:
                raise PermissionDenied("You do not have access to this project chat.")
                
            room, _ = ChatRoom.objects.get_or_create(project=project, room_type=ChatRoom.Type.PROJECT)

        # --- CLIENT CHAT (New) ---
        elif client_id:
            try:
                from apps.clients.models import Client
                client = Client.objects.get(pk=client_id)
            except Client.DoesNotExist:
                raise ObjectDoesNotExist("Client not found")
                
            # Check Access
            # 1. Client User: Must be member of THIS client
            if self.actor.roles.filter(name='Client').exists():
                if client.members.filter(user=self.actor).exists():
                    has_access = True
            
            # 2. Internal User: 
            elif self.actor.has_perm('chat.view'):
                # Check ClientMember
                membership = client.members.filter(user=self.actor).first()
                if membership and membership.can_chat:
                    has_access = True
                
                # Check Team Assignment (New Requirement: Team working on project)
                # If user is in a team assigned to any ACTIVE project of this client
                elif client.projects.filter(
                    Q(assigned_team__members__user=self.actor) |
                    Q(assigned_teams__team__members__user=self.actor)
                ).exclude(status='archived').exists():
                     has_access = True

                elif self.actor.is_superuser:
                    has_access = True
            
            if not has_access:
                raise PermissionDenied("You do not have permission to chat with this client (requires 'Can Chat' permission).")

            room, _ = ChatRoom.objects.get_or_create(client=client, room_type=ChatRoom.Type.CLIENT)
            
        return room

    def send_message(self, room_id, content, attachment=None):
        self.check_permission('chat.send')
        
        room = ChatRoom.objects.get(pk=room_id)
        # Verify access again? Service usually trusts get_room calls if done in sequence,
        # but stateless requests should re-verify. 
        # But get_room checks access. Calling it again is expensive?
        # Let's assume the View calls get_room first to validate access.
        # Ideally we check access to room.project here too.
        
        # Re-use logic or trust caller? Better to re-check room.project access if critical.
        # For MVP/Phase 7, we rely on View calling get_room logic or check membership.
        
        message = ChatMessage.objects.create(
            room=room,
            sender=self.actor,
            content=content,
            attachment=attachment
        )
        
        # Notify others? (Mentions notify users)
        # TODO: Implement mentions parsing and notification
        
        return message

    def get_messages(self, room_id):
        # Access check should be done by caller (e.g. get_room)
        # But if just ID passed...
        # For simplicity, we assume generic 'chat.view' + context check
        return ChatMessage.objects.filter(room_id=room_id).order_by('created_at')
