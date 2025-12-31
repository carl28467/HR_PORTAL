
import os
import django
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import RequestFactory
from django.contrib.auth import get_user_model
from django.contrib.messages.middleware import MessageMiddleware
from django.contrib.sessions.middleware import SessionMiddleware

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hr_portal.settings')
django.setup()

from apps.projects.models import Project, Task, TaskComment, TaskAttachment
from apps.projects.views import TaskDetailView
from apps.clients.models import Client

User = get_user_model()

def verify_comments():
    print("Verifying Task Comments...")
    
    # Setup
    user = User.objects.filter(is_superuser=True).first()
    if not user:
        user = User.objects.create_superuser('admin_verifier', 'admin@example.com', 'password')
        
    client = Client.objects.create(name="Test Client")
    project = Project.objects.create(name="Test Project", client=client, created_by=user, status=Project.Status.ACTIVE)
    task = Task.objects.create(project=project, title="Test Task", created_by=user)
    
    # Test Data
    comment_body = "This is a test comment."
    file_content = b"Content of the test file"
    uploaded_file = SimpleUploadedFile("test_file.txt", file_content, content_type="text/plain")
    
    # Simulate POST request
    factory = RequestFactory()
    data = {'body': comment_body, 'attachments': uploaded_file}
    
    request = factory.post(f'/projects/tasks/{task.pk}/', data=data, format='multipart')
    request.user = user
    # request.FILES['attachments'] = uploaded_file # REQUEST FACTORY HANDLES THIS
    print(f"DEBUG: request.FILES keys: {request.FILES.keys()}")

    
    # Add middleware for messages
    middleware = SessionMiddleware(lambda x: x)
    middleware.process_request(request)
    request.session.save()
    middleware = MessageMiddleware(lambda x: x)
    middleware.process_request(request)
    
    # Instantiate View
    view = TaskDetailView.as_view()
    
    try:
        response = view(request, pk=task.pk)
        print(f"Response Status Code: {response.status_code}")
        
        if response.status_code == 302:
            print("Redirected successfully (expected behavior for success).")
        else:
            print(f"Failed? Status: {response.status_code}")
            if hasattr(response, 'context_data'):
                if 'comment_form' in response.context_data:
                    print(f"Form Errors: {response.context_data['comment_form'].errors}")
            
    except Exception as e:
        print(f"View execution failed: {e}")
        import traceback
        traceback.print_exc()

    # Verify Data
    comments = TaskComment.objects.filter(task=task)
    if comments.count() == 1:
        print("SUCCESS: Comment created.")
        comment = comments.first()
        if comment.body == comment_body:
             print("SUCCESS: Body matches.")
        else:
             print(f"FAILURE: Body mismatch. Got '{comment.body}'")
             
        attachments = comment.attachments.all()
        if attachments.count() == 1:
            print("SUCCESS: Attachment created.")
            print(f"File Name: {attachments.first().file.name}")
        else:
            print(f"FAILURE: Attachment count mismatch. Expected 1, got {attachments.count()}")
    else:
        print(f"FAILURE: Comment count mismatch. Expected 1, got {comments.count()}")
        
    # Cleanup
    # client.delete() # Cascade deletes project and task
    print("Verification execution finished.")

if __name__ == "__main__":
    try:
        verify_comments()
    except Exception as e:
        print(f"Verification Script Error: {e}")
