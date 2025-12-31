import re
from django.contrib.auth import get_user_model
from apps.notifications.models import Notification

User = get_user_model()

class MentionService:
    @staticmethod
    def process_mentions(text, source_object, actor, title_template="You were mentioned in {source}", message_template="{actor} mentioned you in {source}: {preview}"):
        """
        Parses text for @username mentions and creates notifications.
        
        Args:
            text (str): The text content to parse.
            source_object (object): The object where the mention happened (Task, TeamMessage, etc).
            actor (User): The user who mentioned others.
            title_template (str): Template for notification title.
            message_template (str): Template for notification message.
        """
        if not text or not actor:
            return

        # Regex to find @username
        # Matches @ followed by characters allowed in Django usernames: \w . @ + -
        mentions = re.findall(r'@([\w.@+-]+)', text)
        if not mentions:
            return

        # Unique usernames
        usernames = set(mentions)
        
        # Find users
        users = User.objects.filter(username__in=usernames)
        
        for user in users:
            if user == actor:
                continue # Don't notify self

            # Determine source name for template
            source_name = str(source_object)
            if hasattr(source_object, 'title'):
                source_name = source_object.title
            elif hasattr(source_object, 'task'):
                source_name = source_object.task.title
            elif hasattr(source_object, 'team'):
                # For chat, source is team
                source_name = source_object.team.name
            
            # Create Notification
            Notification.objects.create(
                recipient=user,
                title=title_template.format(source=source_name),
                message=message_template.format(actor=actor.get_full_name() or actor.username, source=source_name, preview=text[:50]),
                notification_type='INFO'
            )
