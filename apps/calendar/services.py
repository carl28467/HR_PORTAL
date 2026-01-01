from django.core.exceptions import PermissionDenied, ValidationError, ObjectDoesNotExist
from django.db.models import Q
from apps.core.services.base import BaseService
from apps.projects.models import Project, Task, ProjectMember
from apps.clients.services import ClientService
from apps.projects.services import ProjectService
from .models import CalendarEvent, CalendarReminder
from apps.teams.models import Team, TeamMember
from apps.notifications.models import Notification
from django.utils import timezone
import datetime

class CalendarService(BaseService):
    def create_event(self, data):
        # Allow any authenticated user to create personal events
        if not self.actor.is_authenticated:
            raise PermissionDenied("User must be authenticated.")
        
        # self.check_permission('calendar.create_event') # Disabled strictly admin check
        
        # Validate visibility rules
        from dateutil.parser import parse
        
        # Parse datetimes if strings
        if 'start_datetime' in data and isinstance(data['start_datetime'], str):
            data['start_datetime'] = parse(data['start_datetime'])
        if 'end_datetime' in data and isinstance(data['end_datetime'], str):
            data['end_datetime'] = parse(data['end_datetime'])
            
        visibility = data.get('visibility', CalendarEvent.Visibility.PRIVATE)
        related_client = data.get('related_client')
        related_project = data.get('related_project')
        related_team = data.get('related_team')

        # Resolve IDs to instances
        if related_team and not isinstance(related_team, Team):
            try:
                related_team = Team.objects.get(pk=related_team)
                data['related_team'] = related_team
            except Team.DoesNotExist:
                raise ValidationError("Invalid Team ID.")
        elif not related_team:
             data['related_team'] = None

        if related_project and not isinstance(related_project, Project):
             # Ensure we have Project model or use service? Project is imported.
             try:
                 related_project = Project.objects.get(pk=related_project)
                 data['related_project'] = related_project
             except Project.DoesNotExist:
                 raise ValidationError("Invalid Project ID.")
        elif not related_project:
            data['related_project'] = None

        if visibility == CalendarEvent.Visibility.CLIENT and not related_client:
            raise ValidationError("Client context required for Client visibility.")

        if related_client == "":
            data['related_client'] = None
            related_client = None
            raise ValidationError("Client context required for Client visibility.")

        if visibility == CalendarEvent.Visibility.TEAM and not related_team:
            raise ValidationError("Team context required for Team visibility.")

        # Check permission to share with client/project
        if related_client:
             client_service = ClientService(self.actor)
             if not client_service.get_visible_clients().filter(pk=related_client.pk).exists():
                 raise PermissionDenied("Cannot attach event to a client you cannot access.")

        if related_project:
             project_service = ProjectService(self.actor)
             if not project_service.get_visible_projects().filter(pk=related_project.pk).exists():
                 raise PermissionDenied("Cannot attach event to a project you cannot access.")

        if related_team:
             if not TeamMember.objects.filter(team=related_team, user=self.actor).exists():
                 raise PermissionDenied("Cannot attach event to a team you are not a member of.")

        event = CalendarEvent.objects.create(created_by=self.actor, **data)

        # Send Notifications for TEAM visibility
        if visibility == CalendarEvent.Visibility.TEAM and related_team:
            members = TeamMember.objects.filter(team=related_team).exclude(user=self.actor)
            for member in members:
                Notification.objects.create(
                    recipient=member.user,
                    title=f"New Team Event: {event.title}",
                    message=f"{self.actor.get_full_name()} created a new event for team {related_team.name} on {event.start_datetime.strftime('%Y-%m-%d %H:%M')}.",
                    notification_type='INFO',
                    link=f"/calendar/full/" # Link to calendar
                )
        return event

    def update_event(self, event_id, data):
        event = self.get_event(event_id)
        
        # Only creator or Admin can edit
        # Only creator or Admin can edit
        if event.created_by != self.actor and not self.actor.has_app_permission('calendar.admin_edit'):
            raise PermissionDenied("You can only edit your own events.")

        # Resolve IDs to instances
        if 'related_team' in data:
            related_team = data['related_team']
            if related_team and not isinstance(related_team, Team):
                try:
                    data['related_team'] = Team.objects.get(pk=related_team)
                except Team.DoesNotExist:
                    raise ValidationError("Invalid Team ID.")
            elif not related_team: # Handle empty/None
                data['related_team'] = None

        if 'related_project' in data:
            related_project = data['related_project']
            if related_project and not isinstance(related_project, Project):
                try:
                    data['related_project'] = Project.objects.get(pk=related_project)
                except Project.DoesNotExist:
                     raise ValidationError("Invalid Project ID.")
            elif not related_project:
                data['related_project'] = None

        if 'related_client' in data:
             related_client = data['related_client']
             # Check for empty string or None
             if not related_client:
                 data['related_client'] = None
             elif not isinstance(related_client, Client):
                 # We need to import Client or rely on what's available. 
                 # Client is imported at top? Yes 'from apps.clients.models import Client'
                 # But wait, imports in view_file showed 'from apps.clients.models import Client' at line 5 of models.py? 
                 # Let's check imports in services.py. 
                 # line 5: from apps.clients.services import ClientService
                 # It doesn't seem to import Client model directly. 
                 # Let's verify imports or import it local.
                 pass
        
        # Checking imports in services.py from previous view_file:
        # 1: ...
        # 4: from apps.projects.models import Project, Task, ProjectMember
        # 5: from apps.clients.services import ClientService
        # ...
        # 8: from apps.teams.models import Team, TeamMember
        
        # Missing Client model import. I should just import it.
        from apps.clients.models import Client

        if 'related_client' in data:
            related_client = data['related_client']
            if related_client and not isinstance(related_client, Client):
                 try:
                     data['related_client'] = Client.objects.get(pk=related_client)
                 except Client.DoesNotExist:
                     raise ValidationError("Invalid Client ID.")
            elif not related_client:
                data['related_client'] = None

        # Parse datetimes if strings (just in case)
        from dateutil.parser import parse
        if 'start_datetime' in data and isinstance(data['start_datetime'], str):
            data['start_datetime'] = parse(data['start_datetime'])
        if 'end_datetime' in data and isinstance(data['end_datetime'], str):
            data['end_datetime'] = parse(data['end_datetime'])

        for key, value in data.items():
            setattr(event, key, value)
        event.save()
        return event

    def delete_event(self, event_id):
        event = self.get_event(event_id)
        
        if event.created_by != self.actor and not self.actor.has_app_permission('calendar.admin_delete'):
             raise PermissionDenied("You can only delete your own events.")
             
        event.delete()

    def get_user_calendar(self, user, start_date=None, end_date=None):
        """
        Returns all events and reminders visible to the user.
        """
        if user != self.actor and not self.actor.has_app_permission('calendar.view_others'):
             raise PermissionDenied("Cannot view another user's calendar.")

        # 1. Personal Events (Created by user)
        # 2. Shared Events (Visible to user)
        #    - PRIVATE: Only creator (handled above)
        #    - CLIENT: If user is in ClientMember for related_client? 
        #      User prompt: "Clients... Can view shared events". 
        #      "Sharing... Only works if recipient already has visibility"
        #      So if event is CLIENT visibility, user must have access to that client.
        
        # Let's start with events created by user
        events_q = Q(created_by=user)
        # Also include events where user is the assignee of the related task
        events_q |= Q(related_task__assigned_to=user)
        
        # Team visibility: If user is member of related_project
        # Get projects user is member of
        project_ids = ProjectMember.objects.filter(user=user).values_list('project_id', flat=True)
        events_q |= Q(visibility=CalendarEvent.Visibility.TEAM, related_project__in=project_ids)

        # Team visibility (New): If user is member of related_team
        team_ids = TeamMember.objects.filter(user=user).values_list('team_id', flat=True)
        events_q |= Q(visibility=CalendarEvent.Visibility.TEAM, related_team__in=team_ids)
        
        # Client visibility: If user has access to client
        # This might be expensive to query all clients? 
        # Rely on ClientService?
        client_service = ClientService(user) # Use the target user's perspective
        visible_clients = client_service.get_visible_clients()
        events_q |= Q(visibility=CalendarEvent.Visibility.CLIENT, related_client__in=visible_clients)

        # Apply filtering
        events = CalendarEvent.objects.filter(events_q).distinct()
        
        if start_date:
            events = events.filter(end_datetime__gte=start_date)
        if end_date:
            events = events.filter(start_datetime__lte=end_date)
            
        return events

    def get_user_reminders(self, user, start_date=None, end_date=None):
        """
        Returns all deadline reminders for the user.
        """
        if user != self.actor and not self.actor.has_app_permission('calendar.view_others'):
             raise PermissionDenied("Cannot view another user's calendar.")

        reminders = CalendarReminder.objects.filter(user=user)
        
        if start_date:
            reminders = reminders.filter(remind_at__gte=start_date)
        if end_date:
            reminders = reminders.filter(remind_at__lte=end_date)
            
        return reminders

    def get_event(self, event_id):
        # Todo: Implement proper visibility check specific for single event
        # For now, simplistic check
        try:
            event = CalendarEvent.objects.get(pk=event_id)
        except CalendarEvent.DoesNotExist:
            raise ObjectDoesNotExist("Event not found.")
            
        # Check read permission
        # If I created it -> OK
        if event.created_by == self.actor:
            return event
            
        # If TEAM -> check project membership
        if event.visibility == CalendarEvent.Visibility.TEAM:
            if event.related_project and ProjectMember.objects.filter(project=event.related_project, user=self.actor).exists():
                return event
            if event.related_team and TeamMember.objects.filter(team=event.related_team, user=self.actor).exists():
                return event
                
        # If CLIENT -> check client access
        if event.visibility == CalendarEvent.Visibility.CLIENT:
            client_service = ClientService(self.actor)
            if client_service.get_visible_clients().filter(pk=event.related_client_id).exists():
                return event
        
        # If Admin -> OK?
        if self.actor.has_app_permission('calendar.view_all'):
            return event

        raise PermissionDenied("You do not have permission to view this event.")


class ReminderService:
    """
    Service to handle synchronization of Tasks/Projects to CalendarReminders.
    Run as 'system' usually, or as part of clean signals.
    """
    
    @staticmethod
    def sync_task_deadline(task):
        # 1. If task has no due_date -> delete reminder
        if not task.due_date:
            CalendarReminder.objects.filter(
                source_type=CalendarReminder.SourceType.TASK,
                source_id=task.pk
            ).delete()
            return

        # 2. If task is unassigned -> delete reminder ?
        # "Task Deadlines: A CalendarReminder will be created only for the assigned_to user."
        if not task.assigned_to:
             CalendarReminder.objects.filter(
                source_type=CalendarReminder.SourceType.TASK,
                source_id=task.pk
            ).delete()
             return

        # 3. Create or update reminder for assigned user
        # Reminder date: Start of the due date? End? 
        # Task due_date is just DateField. Let's assume 9 AM or start of day?
        # Or better yet, make it 9 AM system time.
        # But wait, date vs datetime. 
        # User prompt: "CalendarReminder... remind_at (DateTime)"
        # Let's default to deadline at end of day or specific time? 
        # Usually deadlines are EOD. Let's say 17:00? 
        # For simplicity, let's use 9:00 AM on due date to remind them "Today is the day".
        import datetime
        remind_time = datetime.datetime.combine(task.due_date, datetime.time(9, 0))
        remind_time = timezone.make_aware(remind_time)

        # Clear reminders for OLD assigned users if reassigned (handled by delete/create)
        # Delete reminders for this task for ANY user that is NOT the current assigned_to
        CalendarReminder.objects.filter(
             source_type=CalendarReminder.SourceType.TASK,
             source_id=task.pk
        ).exclude(user=task.assigned_to).delete()

        CalendarReminder.objects.update_or_create(
            user=task.assigned_to,
            source_type=CalendarReminder.SourceType.TASK,
            source_id=task.pk,
            defaults={'remind_at': remind_time}
        )

    @staticmethod
    def sync_project_deadline(project):
        # 1. If project has no end_date -> delete reminders
        if not project.end_date:
            CalendarReminder.objects.filter(
                source_type=CalendarReminder.SourceType.PROJECT,
                source_id=project.pk
            ).delete()
            return
            
        remind_time = datetime.datetime.combine(project.end_date, datetime.time(9, 0))
        remind_time = timezone.make_aware(remind_time)

        # 2. Sync for ALL project members
        members = project.members.all()
        member_user_ids = [m.user_id for m in members]
        
        # Delete reminders for users who are NO LONGER members
        CalendarReminder.objects.filter(
             source_type=CalendarReminder.SourceType.PROJECT,
             source_id=project.pk
        ).exclude(user_id__in=member_user_ids).delete()
        
        # Update/Create for current members
        for member in members:
            CalendarReminder.objects.update_or_create(
                user=member.user,
                source_type=CalendarReminder.SourceType.PROJECT,
                source_id=project.pk,
                defaults={'remind_at': remind_time}
            )

    @staticmethod
    def handle_member_update(project, user, action):
        # When a member is added or removed, sync reminders for THAT user (or all).
        # Reuse sync_project_deadline is safest but might be heavy?
        # It's fine for now.
        ReminderService.sync_project_deadline(project)

class CalendarSyncService:
    """
    Service to sync Tasks to CalendarEvents.
    """
    @staticmethod
    @staticmethod
    def sync_task_event(task):
        """
        Syncs a Task to a CalendarEvent.
        Rules:
        - If task has deadline AND assigned_to -> Create/Update Event.
        - Event owner = task.created_by.
        - Assignee sees it via related_task logic.
        - Date = deadline.
        - If no deadline or no assignee -> Delete Event.
        """
        # Delete existing event if criteria not met
        if not task.deadline or not task.assigned_to:
            CalendarEvent.objects.filter(related_task=task).delete()
            return

        # Create or Update
        # Title: Task Title
        # Start/End: Deadline (Use 1 hour duration or just deadline?)
        # "date = task.deadline". If DateTime, we use it.
        # Let's assume 1 hour duration.
        start = task.deadline
        end = task.deadline + datetime.timedelta(hours=1)
        
        # Explicitly update/create
        event, created = CalendarEvent.objects.update_or_create(
            related_task=task,
            defaults={
                'title': f"Deadline: {task.title}",
                'description': f"Task deadline for {task.title}. Priority: {task.priority}",
                'start_datetime': start,
                'end_datetime': end,
                'created_by': task.created_by, # Use Task creator as Event creator
                'visibility': CalendarEvent.Visibility.PRIVATE, 
                'related_project': task.project,
                'related_client': task.project.client
            }
        )
