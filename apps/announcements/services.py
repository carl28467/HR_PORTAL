from django.utils import timezone
from django.core.exceptions import PermissionDenied, ValidationError
from apps.core.utils import get_user_type, USER_TYPE_CLIENT
from .models import Announcement

class AnnouncementService:
    @staticmethod
    def create_announcement(user, data):
        """
        Creates a new announcement in DRAFT status.
        User must have 'announcements.create_announcement' permission.
        """
        if not user.has_perm('announcements.create_announcement'):
            raise PermissionDenied("You do not have permission to create announcements.")

        return Announcement.objects.create(
            title=data.get('title'),
            message=data.get('message'),
            audience=data.get('audience', Announcement.Audience.EMPLOYEES),
            created_by=user,
            status=Announcement.Status.DRAFT
        )

    @staticmethod
    def publish_announcement(user, announcement):
        """
        Publishes a DRAFT announcement.
        User must have 'announcements.publish_announcement' permission.
        """
        if not user.has_perm('announcements.publish_announcement'):
            raise PermissionDenied("You do not have permission to publish announcements.")

        if announcement.status != Announcement.Status.DRAFT:
            raise ValidationError("Only draft announcements can be published.")

        announcement.status = Announcement.Status.PUBLISHED
        announcement.published_at = timezone.now()
        announcement.save()

        # Send Notifications
        AnnouncementService._send_notifications(announcement)
        return announcement
    
    @staticmethod
    def _send_notifications(announcement):
        from apps.notifications.models import Notification
        from django.contrib.auth import get_user_model
        User = get_user_model()
        
        recipients = User.objects.none()

        # Determine target users
        if announcement.audience == Announcement.Audience.EMPLOYEES:
            # Employees: is_staff=True OR has roles (but not Client role, usually)
            # Simplification: is_staff=True is a good proxy for internal users in this system context
            recipients = User.objects.filter(is_staff=True)
        elif announcement.audience == Announcement.Audience.CLIENTS:
            # Clients: Have 'Client' role
            recipients = User.objects.filter(roles__name='Client')
        elif announcement.audience == Announcement.Audience.BOTH:
            # Union of both
            recipients = User.objects.filter(is_staff=True) | User.objects.filter(roles__name='Client')
        
        # Deduplicate
        recipients = recipients.distinct()

        # Create Notifications in bulk
        notifications = []
        # Link to details page
        # Getting absolute url would be better, but we construct relative for now
        link = f"/announcements/{announcement.pk}/" 

        for user in recipients:
            notifications.append(Notification(
                recipient=user,
                title=f"New Announcement: {announcement.title}",
                message=announcement.message[:100] + "...", # Truncate message for notification
                notification_type='INFO',
                link=link
            ))
        
        Notification.objects.bulk_create(notifications)

    @staticmethod
    def get_announcements_for_user(user):
        """
        Returns visible announcements for the given user.
        - Employees see EMPLOYEES and BOTH.
        - Clients see CLIENTS and BOTH.
        - Admins see all (including DRAFTs in admin panel, but here we return visible).
        """
        queryset = Announcement.objects.filter(status=Announcement.Status.PUBLISHED)
        
        user_type = get_user_type(user)

        if user_type == USER_TYPE_CLIENT:
            return queryset.filter(audience__in=[Announcement.Audience.CLIENTS, Announcement.Audience.BOTH])
        
        # internal employees (ADMIN or EMPLOYEE)
        return queryset.filter(audience__in=[Announcement.Audience.EMPLOYEES, Announcement.Audience.BOTH])

    @staticmethod
    def get_all_announcements_for_admin(user):
        """
        Returns all announcements for admin management.
        """
        if not user.has_perm('announcements.view_announcement'):
            raise PermissionDenied("You do not have permission to view announcements.")
        return Announcement.objects.all()
