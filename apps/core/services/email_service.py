import logging
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.conf import settings

logger = logging.getLogger(__name__)

class EmailService:
    @staticmethod
    def send_email(subject, template_name, context, recipient_list, from_email=None):
        """
        Send an email using a template.
        Swallows exceptions to ensure core actions are not blocked.
        """
        if not from_email:
            from_email = getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@hrportal.com')
            
        try:
            html_message = render_to_string(template_name, context)
            plain_message = strip_tags(html_message) # Need to import strip_tags
            
            send_mail(
                subject,
                plain_message,
                from_email,
                recipient_list,
                html_message=html_message,
                fail_silently=False, # We want to catch the error ourselves to log it
            )
            logger.info(f"Email '{subject}' sent to {recipient_list}")
            return True
        except Exception as e:
            logger.error(f"Failed to send email '{subject}' to {recipient_list}: {str(e)}")
            return False

# Function alias for easier usage
def send_notification_email(subject, template_name, context, recipient_list):
    return EmailService.send_email(subject, template_name, context, recipient_list)

from django.utils.html import strip_tags
