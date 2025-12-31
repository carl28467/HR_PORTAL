
import sys
import os
import django

sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hr_portal.settings')
django.setup()

from django.test import RequestFactory
from django.contrib.auth import get_user_model
from apps.projects.views import TaskStatusChangeView
from apps.projects.models import Task, Project
from apps.projects.services import TaskService

User = get_user_model()

print("--- Verifying Status Update Functionality ---")
# Setup
email = 'alice.dev@company.com' 
user = User.objects.filter(email=email).first()
project = Project.objects.filter(name='Jet Pack').first()

if not user or not project:
    print("Test environment invalid.")
    sys.exit(1)

# Create a clean task
task = Task.objects.create(
    project=project,
    title='Status Update Test Task',
    created_by=user,
    priority='Medium',
    assigned_to=user
)
print(f"Created Task: {task.id} - Status: {task.status}")

# Verify Assigned User can update
factory = RequestFactory()
from django.contrib.messages.middleware import MessageMiddleware
from django.contrib.sessions.middleware import SessionMiddleware

request = factory.post(f'/projects/tasks/{task.id}/status/in_progress/')
request.user = user

# Add session and message support
middleware = SessionMiddleware(lambda x: x)
middleware.process_request(request)
request.session.save()

messages = MessageMiddleware(lambda x: x)
messages.process_request(request)

view = TaskStatusChangeView.as_view()
response = view(request, pk=task.id, action='in_progress')

task.refresh_from_db()
print(f"Status after update (assigned user): {task.status}")

if task.status == Task.Status.IN_PROGRESS:
    print("SUCCESS: Assigned user updated status.")
else:
    print("FAILURE: Assigned user failed to update status.")

# Verify Unauthorized User cannot update
other_user = User.objects.exclude(id=user.id).exclude(is_superuser=True).first()
print(f"Testing Unauthorized User: {other_user.email}")

request = factory.post(f'/projects/tasks/{task.id}/status/done/')
request.user = other_user
middleware.process_request(request)
request.session.save()
messages.process_request(request)

try:
    response = view(request, pk=task.id, action='done')
    task.refresh_from_db()
    print(f"Status after unauthorized attempt: {task.status}")
    
    if task.status == Task.Status.IN_PROGRESS: # Should remain unchanged
         print("SUCCESS: Unauthorized update prevented (PermissionDenied would be ideal but service checks it).")
         # Actually TaskService 'change_status' raises PermissionDenied. 
         # Providing view catches it and adds error message, so status should not change.
    else:
         print("FAILURE: Unauthorized user CHANGED status!")

except Exception as e:
    print(f"Exception caught (Expected logic handles it via messages): {e}")

# Clean up
task.delete()
