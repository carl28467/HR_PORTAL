from django.core.exceptions import PermissionDenied
from .models import TeamMessage
from apps.teams.models import TeamMember, Team
from apps.audit.models import AuditLog
from apps.core.services.base import BaseService
from apps.core.services.mention_service import MentionService

class ChatService(BaseService):
    def send_message(self, team_id, message):
        # self.check_permission('team.chat')
        
        # Validation: Must be a member
        if not TeamMember.objects.filter(team_id=team_id, user=self.actor).exists():
            raise PermissionDenied("You must be a member of this team to send messages.")
            
        team = Team.objects.get(pk=team_id)
        
        msg = TeamMessage.objects.create(
            team=team,
            sender=self.actor,
            message=message
        )
        
        # Audit? Chat might be high volume, maybe not audit every message? 
        # Prompt doesn't explicit ask for AuditLog on chat, but good practice for "System".
        # I'll skip AuditLog for chat messages to avoid noise, unless required. "No workflow triggers".
        
        # Trigger Mentions
        MentionService.process_mentions(
            text=message,
            source_object=msg,
            actor=self.actor,
            title_template="Mentioned in Team Chat: {source}",
            message_template="{actor} mentioned you in {source}: {preview}"
        )
        
        return msg

    def get_messages(self, team_id, limit=50):
        # self.check_permission('team.chat') # Removed strict permission, Membership is enough
        
        # Validation: Must be a member
        if not TeamMember.objects.filter(team_id=team_id, user=self.actor).exists():
             raise PermissionDenied("You must be a member of this team to view messages.")
             
        return TeamMessage.objects.filter(team_id=team_id).select_related('sender').order_by('-created_at')[:limit]
