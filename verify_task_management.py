import os
import django
from django.utils import timezone
import datetime

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hr_portal.settings')
django.setup()

from django.contrib.auth import get_user_model
from apps.clients.models import Client, ClientMember
from apps.projects.models import Project, ProjectMember, Task, Label
from apps.projects.services import TaskService
from apps.calendar.models import CalendarEvent
from apps.notifications.models import Notification
from django.core.exceptions import ValidationError, PermissionDenied

User = get_user_model()

def run_verification():
    print(">>> Setting up test data...")
    # Safe Cleanup: Delete only our test data if it exists
    prefix = "TEST_TASK_MGMT_"
    
    # Delete dependent Tasks first
    Task.objects.filter(project__name__startswith=prefix).delete()
    
    # Delete dependent Projects
    Project.objects.filter(name__startswith=prefix).delete()
    
    # Delete Clients
    Client.objects.filter(name__startswith=prefix).delete()
    
    # Delete Users
    User.objects.filter(username__startswith=prefix).delete()
    
    # Create Users
    # Create Users
    import random
    suffix = random.randint(1000, 9999)
    try:
        admin, _ = User.objects.get_or_create(username=f'{prefix}admin', defaults={'email': f'admin{suffix}@example.com', 'is_staff': True, 'is_superuser': True})
        if not admin.check_password('password'): admin.set_password('password'); admin.save()
        
        lead, _ = User.objects.get_or_create(username=f'{prefix}lead', defaults={'email': f'lead{suffix}@example.com'})
        if not lead.check_password('password'): lead.set_password('password'); lead.save()

        employee, _ = User.objects.get_or_create(username=f'{prefix}emp', defaults={'email': f'emp{suffix}@example.com'})
        if not employee.check_password('password'): employee.set_password('password'); employee.save()

        outsider, _ = User.objects.get_or_create(username=f'{prefix}out', defaults={'email': f'out{suffix}@example.com'})
        if not outsider.check_password('password'): outsider.set_password('password'); outsider.save()
        
        # Create Client
        client = Client.objects.create(name=f"{prefix}Client_{suffix}", status=Client.Status.ACTIVE)
        
        # Client Membership
        ClientMember.objects.create(client=client, user=lead, role='Manager')
        ClientMember.objects.create(client=client, user=employee, role='Member')
        
        # Create Project
        project = Project.objects.create(client=client, name=f"{prefix}Project", created_by=admin, status=Project.Status.ACTIVE)
        
        # Project Membership
        ProjectMember.objects.create(project=project, user=lead, role=ProjectMember.Role.LEAD)
    except Exception as e:
        print(f"Setup Failed: {e}")
        return

    print("\n>>> Test 1: Admin Task Creation")
    task_data = {
        'title': 'Admin Task',
        'deadline': timezone.now() + datetime.timedelta(days=1),
        'priority': Task.Priority.HIGH
    }
    task1 = TaskService.create_task(admin, project, task_data)
    print(f"Task Created: {task1.title}, Source: {task1.task_source}")
    assert task1.task_source == Task.TaskSource.ADMIN, "Source should be ADMIN"
    
    print("\n>>> Test 2: Team Lead Creation (Success)")
    task2 = TaskService.create_task(lead, project, {'title': 'Lead Task'})
    print(f"Task Created: {task2.title}, Source: {task2.task_source}")
    assert task2.task_source == Task.TaskSource.TEAM_LEAD, "Source should be TEAM_LEAD"
    
    print("\n>>> Test 3: Team Lead Creation (Failure - Not Member)")
    project2 = Project.objects.create(client=client, name=f"{prefix}OtherProject", created_by=admin)
    try:
        TaskService.create_task(lead, project2, {'title': 'Fail Task'})
        print("ERROR: Lead should NOT be able to create task in non-member project")
    except ValidationError as e:
        print(f"SUCCESS: Caught expected error: {e}")
    except PermissionDenied as e: 
        print(f"SUCCESS: Caught expected error: {e}")

    print("\n>>> Test 4: Task Assignment (Visibility Check)")
    # Assign to employee (Client Member) -> Should PASS
    task1.assigned_to = None 
    task1.save()
    TaskService.assign_task(task1, employee)
    print(f"Assigned to {employee}: Success")
    
    # Assign to outsider (Not Client Member) -> Should FAIL
    try:
        TaskService.assign_task(task1, outsider)
        print("ERROR: Should fail to assign to outsider")
    except ValidationError as e:
        print(f"SUCCESS: Caught expected error: {e}")
    
    print("\n>>> Test 1: Admin Task Creation")
    task_data = {
        'title': 'Admin Task',
        'deadline': timezone.now() + datetime.timedelta(days=1),
        'priority': Task.Priority.HIGH
    }
    task1 = TaskService.create_task(admin, project, task_data)
    print(f"Task Created: {task1.title}, Source: {task1.task_source}")
    assert task1.task_source == Task.TaskSource.ADMIN, "Source should be ADMIN"
    
    print("\n>>> Test 2: Team Lead Creation (Success)")
    task2 = TaskService.create_task(lead, project, {'title': 'Lead Task'})
    print(f"Task Created: {task2.title}, Source: {task2.task_source}")
    assert task2.task_source == Task.TaskSource.TEAM_LEAD, "Source should be TEAM_LEAD"
    
    print("\n>>> Test 3: Team Lead Creation (Failure - Not Member)")
    project2 = Project.objects.create(client=client, name="Other Project", created_by=admin)
    try:
        TaskService.create_task(lead, project2, {'title': 'Fail Task'})
        print("ERROR: Lead should NOT be able to create task in non-member project")
    except ValidationError as e:
        print(f"SUCCESS: Caught expected error: {e}")
    except PermissionDenied as e: # Catch PermissionDenied too if logic raises that
        print(f"SUCCESS: Caught expected error: {e}")

    print("\n>>> Test 4: Task Assignment (Visibility Check)")
    # Assign to employee (Client Member) -> Should PASS
    task1.assigned_to = None 
    task1.save()
    TaskService.assign_task(task1, employee)
    print(f"Assigned to {employee}: Success")
    
    # Assign to outsider (Not Client Member) -> Should FAIL
    try:
        TaskService.assign_task(task1, outsider)
        print("ERROR: Should fail to assign to outsider")
    except ValidationError as e:
        print(f"SUCCESS: Caught expected error: {e}")
        
    print("\n>>> Test 5: Calendar Sync")
    # Task 1 has deadline and assigned to `employee`. Should have CalendarEvent.
    events = CalendarEvent.objects.filter(related_task=task1)
    if events.exists():
        event = events.first()
        print(f"SUCCESS: Calendar Event found: {event.title} for {event.created_by}")
        assert event.created_by == employee, "Event owner should be assignee"
        assert event.start_datetime == task1.deadline, "Event start should match deadline"
    else:
        print("ERROR: No Calendar Event found for Task 1")

    # Update deadline -> Check Event update
    new_deadline = timezone.now() + datetime.timedelta(days=5)
    task1.deadline = new_deadline
    task1.save() # Triggers signal
    
    event.refresh_from_db()
    if event.start_datetime == new_deadline:
        print("SUCCESS: Calendar Event updated with new deadline")
    else:
        print(f"ERROR: Calendar Event did not update. Expected {new_deadline}, got {event.start_datetime}")

    # Remove Assignee -> Check Event deletion
    TaskService.assign_task(task1, None) # Triggers update/sync
    # Sync triggers on post_save of Task. assign_task calls save().
    # Sync logic: "If no deadline or no assignee -> Delete Event"
    
    if not CalendarEvent.objects.filter(related_task=task1).exists():
        print("SUCCESS: Calendar Event deleted after unassigning")
    else:
        print("ERROR: Calendar Event still exists")

    print("\n>>> Test 6: Notifications")
    # Check notifications for employee
    notifs = Notification.objects.filter(recipient=employee)
    print(f"Employee has {notifs.count()} notifications")
    if notifs.exists():
        print(f"Last Notification: {notifs.last().message}")
        
    # Mentions
    print("\n>>> Test 7: Mentions")
    TaskService.add_comment(task2, lead, f"Hello @{employee.username}")
    mentions = Notification.objects.filter(recipient=employee, title__contains="mentioned")
    if mentions.exists():
        print("SUCCESS: Mention notification received")
    else:
        print("ERROR: No mention notification")

    print("\nVERIFICATION COMPLETE")

if __name__ == '__main__':
    run_verification()
