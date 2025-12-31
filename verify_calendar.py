import os
import django
import sys
from datetime import timedelta
from django.utils import timezone

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hr_portal.settings')
django.setup()

from django.contrib.auth import get_user_model
from apps.calendar.models import CalendarEvent, CalendarReminder
from apps.calendar.services import CalendarService
from apps.projects.models import Project, Task, ProjectMember
from apps.clients.models import Client, ClientMember
from apps.core.models import Permission, Role

User = get_user_model()

def setup_users_and_roles():
    print("Setting up users and roles...")
    
    admin_user, _ = User.objects.get_or_create(username='cal_admin', email='cal_admin@example.com')
    admin_user.set_password('password')
    admin_user.save()
    
    emp1, _ = User.objects.get_or_create(username='cal_emp1', email='cal_emp1@example.com')
    emp1.set_password('password')
    emp1.save()
    
    emp2, _ = User.objects.get_or_create(username='cal_emp2', email='cal_emp2@example.com')
    emp2.set_password('password')
    emp2.save()

    # Assign permissions
    from apps.core.models import Permission, Role
    
    # Create required permissions
    p, _ = Permission.objects.get_or_create(
        codename='calendar.create_event', 
        defaults={'description': 'Create Event', 'module': 'Calendar'}
    )
    p2, _ = Permission.objects.get_or_create(
        codename='calendar.view_others', 
        defaults={'description': 'View Others', 'module': 'Calendar'}
    )
    
    p3, _ = Permission.objects.get_or_create(
        codename='client.view', 
        defaults={'description': 'View Assigned Clients', 'module': 'Clients'}
    )
    p4, _ = Permission.objects.get_or_create(
        codename='project.view', 
        defaults={'description': 'View Assigned Projects', 'module': 'Projects'}
    )

    # Create Role and assign to users
    role, _ = Role.objects.get_or_create(name='EmployeeRole')
    role.permissions.add(p)
    role.permissions.add(p2)
    role.permissions.add(p3)
    role.permissions.add(p4)
    
    emp1.roles.add(role)
    emp2.roles.add(role)
    admin_user.roles.add(role)

    return admin_user, emp1, emp2

def test_task_deadline_sync(user):
    print("\n--- Testing Task Deadline Sync ---")
    
    # 1. Create client and project (prerequisites)
    client = Client.objects.create(name="Cal Test Client", status=Client.Status.ACTIVE)
    # Ensure user is client member
    ClientMember.objects.create(client=client, user=user, role='Member')
    
    project = Project.objects.create(
        name="Cal Test Project", 
        client=client, 
        created_by=user,
        status=Project.Status.ACTIVE
    )
    
    # 2. Create Task with due date
    due_date = timezone.now().date() + timedelta(days=5)
    print(f"Creating task with due date: {due_date}")
    task = Task.objects.create(
        project=project,
        title="Deadline Task",
        created_by=user,
        assigned_to=user,
        due_date=due_date
    )
    
    # 3. Check Reminder
    reminders = CalendarReminder.objects.filter(
        user=user, 
        source_type=CalendarReminder.SourceType.TASK, 
        source_id=task.pk
    )
    
    if reminders.exists():
        print("PASS: Reminder created for task.")
        reminder = reminders.first()
        print(f"Reminder time: {reminder.remind_at}")
    else:
        print("FAIL: Reminder NOT created for task.")
        return

    # 4. Update Task Deadline
    new_due_date = due_date + timedelta(days=2)
    print(f"Updating task due date to: {new_due_date}")
    task.due_date = new_due_date
    task.save()
    
    reminder.refresh_from_db()
    
    # Check if reminder updated (compare dates)
    # Reminder is datetime, task is date.
    expected_remind_at = timezone.make_aware(timezone.datetime.combine(new_due_date, timezone.datetime.min.time().replace(hour=9)))
    
    # Allow some float precision/timezone diff matches
    if reminder.remind_at == expected_remind_at:
        print("PASS: Reminder updated correctly.")
    else:
        print(f"FAIL: Reminder date mismatch. Got {reminder.remind_at}, Expected {expected_remind_at}")

    # 5. Remove Assignment
    print("Removing assignment...")
    task.assigned_to = None
    task.save()
    
    if not CalendarReminder.objects.filter(pk=reminder.pk).exists():
        print("PASS: Reminder deleted after assignment removal.")
    else:
        print("FAIL: Reminder persists after assignment removal.")

def test_project_deadline_sync(admin, user1, user2):
    print("\n--- Testing Project Deadline Sync ---")
    
    client = Client.objects.create(name="Cal Proj Client", status=Client.Status.ACTIVE)
    # Add admins/users to client
    ClientMember.objects.create(client=client, user=admin, role='Member')
    ClientMember.objects.create(client=client, user=user1, role='Member')
    
    # User2 is NOT a client member initially, to test project visibility blocking?
    # Wait, if user2 is NOT client member, they can't see project. 
    # But test wants to verify "If I add member to Project, they get reminder".
    # Adding member to Project technically allows assignment. 
    # But visibility is blocked.
    # CalendarReminder service does NOT check visibility. It trusts ProjectMember list.
    # So even if user2 can't see project details in dashboard, they gets a reminder?
    # That implies they SHOULD see it.
    # Let's add user2 to ClientMember to allow clean test.
    ClientMember.objects.create(client=client, user=user2, role='Member')

    deadline = timezone.now().date() + timedelta(days=10)
    
    project = Project.objects.create(
        name="Deadline Project", 
        client=client, 
        created_by=admin,
        status=Project.Status.ACTIVE,
        end_date=deadline
    )
    
    # Add members
    print("Adding members to project...")
    ProjectMember.objects.create(project=project, user=user1, role=ProjectMember.Role.CONTRIBUTOR)
    
    # Check user1 reminder
    if CalendarReminder.objects.filter(user=user1, source_type=CalendarReminder.SourceType.PROJECT, source_id=project.pk).exists():
        print("PASS: User1 has project reminder.")
    else:
        print("FAIL: User1 missing project reminder.")

    # Check user2 (member now but not project member)
    if not CalendarReminder.objects.filter(user=user2, source_type=CalendarReminder.SourceType.PROJECT, source_id=project.pk).exists():
        print("PASS: User2 (non-member) has no reminder.")
    else:
        print("FAIL: User2 should not have reminder.")
        
    # Add user2
    print("Adding User2...")
    ProjectMember.objects.create(project=project, user=user2, role=ProjectMember.Role.OBSERVER)
    
    if CalendarReminder.objects.filter(user=user2, source_type=CalendarReminder.SourceType.PROJECT, source_id=project.pk).exists():
        print("PASS: User2 got reminder after joining.")
    else:
        print("FAIL: User2 did not get backfilled reminder.")

    # Verify manual reminder edit doesn't affect project
    reminder = CalendarReminder.objects.get(user=user1, source_type=CalendarReminder.SourceType.PROJECT, source_id=project.pk)
    original_end_date = project.end_date
    
    print("Attempting to modify reminder...")
    reminder.remind_at = timezone.now()
    reminder.save()
    
    project.refresh_from_db()
    if project.end_date == original_end_date:
        print("PASS: Project deadlin UNTOUCHED by reminder edit.")
    else:
        print(f"FAIL: Project deadline changed! {project.end_date}")

def test_calendar_events(user1, user2):
    print("\n--- Testing Calendar Events ---")
    service = CalendarService(user1)
    
    # Create personal event
    start = timezone.now()
    end = start + timedelta(hours=1)
    
    event = service.create_event({
        'title': "Personal Meeting",
        'start_datetime': start,
        'end_datetime': end,
        'visibility': CalendarEvent.Visibility.PRIVATE
    })
    print("Created personal event.")
    
    # Verify visibility
    service2 = CalendarService(user2)
    events2 = service2.get_user_calendar(user2)
    
    if events2.filter(pk=event.pk).exists():
        print("FAIL: User2 can see User1's private event.")
    else:
        print("PASS: User2 cannot see private event.")
        
    # Create Team Event
    # Need shared project
    client = Client.objects.create(name="Team Client", status=Client.Status.ACTIVE)
    ClientMember.objects.create(client=client, user=user1, role='Member')
    ClientMember.objects.create(client=client, user=user2, role='Member')

    project = Project.objects.create(name="Team Project", client=client, created_by=user1)
    ProjectMember.objects.create(project=project, user=user1, role='Lead')
    ProjectMember.objects.create(project=project, user=user2, role='Contributor')
    
    team_event = service.create_event({
        'title': "Team Sync",
        'start_datetime': start,
        'end_datetime': end,
        'visibility': CalendarEvent.Visibility.TEAM,
        'related_project': project
    })
    print("Created Team event.")
    
    events2 = service2.get_user_calendar(user2)
    if events2.filter(pk=team_event.pk).exists():
        print("PASS: User2 sees Team event.")
    else:
        print("FAIL: User2 cannot see Team event.")

if __name__ == "__main__":
    try:
        admin, u1, u2 = setup_users_and_roles()
        test_task_deadline_sync(u1)
        test_project_deadline_sync(admin, u1, u2)
        test_calendar_events(u1, u2)
        print("\nAll Tests Completed.")
    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()
