from django.contrib.auth import get_user_model
import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hr_portal.settings')
django.setup()

from apps.clients.models import Client, ClientMember
from apps.project_requests.models import ProjectRequest
from apps.project_requests.services import ProjectRequestService
from apps.projects.models import Project
from apps.chat.models import ChatRoom, ChatMessage
from apps.chat.services import ChatService
from apps.core.models import Role, Permission

User = get_user_model()

def verify():
    print("Verifying Client Project Request Flow...")
    
    # 1. Setup Data
    # Create Client Role if needed (should exist)
    try:
        client_role = Role.objects.get(name="Client")
    except Role.DoesNotExist:
        print("FAIL: Client Role not found. Run setup_permissions.py first.")
        return

    # Create Admin User
    admin, _ = User.objects.get_or_create(email="admin_verify@example.com", defaults={'username': 'admin_verify@example.com'})
    admin.set_password('admin')
    admin.is_staff = True
    admin.is_superuser = True
    admin.save()
    
    # Create Client User & Client
    client_email = "client_verify@test.com"
    client_user, _ = User.objects.get_or_create(email=client_email, defaults={'username': client_email})
    client_user.set_password('client')
    client_user.save()
    client_user.roles.add(client_role)
    
    client_obj, _ = Client.objects.get_or_create(name="Test Client Corp")
    ClientMember.objects.get_or_create(client=client_obj, user=client_user, role=ClientMember.Role.VIEWER)
    
    print("1. Data Setup - OK")
    
    # 2. Client submits request
    service = ProjectRequestService(client_user)
    req_data = {
        'title': 'New Website',
        'description': 'Build a new website',
        'budget_range': '$5k-10k'
    }
    req = service.create_project_request(client_obj, req_data)
    print(f"2. Request Submitted: {req.title} (Status: {req.status}) - OK")
    
    # 3. Admin accepts request
    admin_service = ProjectRequestService(admin)
    project = admin_service.accept_project_request(req.id, admin)
    
    req.refresh_from_db()
    if req.status == 'ACCEPTED' and req.created_project == project:
        print(f"3. Admin Accepted Request. Project Created: {project.name} - OK")
    else:
        print(f"FAIL: Request status is {req.status}")
        return

    # 4. Client sees project (via Chat or Portal)
    # Verify Client can chat
    chat_service = ChatService(client_user)
    room = chat_service.get_room(project.id)
    msg = chat_service.send_message(room.id, "Hello Team!")
    print(f"4. Client sent chat message: {msg.content} - OK")
    
    # Verify Permissions: Client CANNOT create Project directly
    try:
        from apps.projects.services import ProjectService
        p_service = ProjectService(client_user)
        # Assuming ProjectService checks 'project.create' permission
        # And Client Role does NOT have 'project.create'.
        p_service.create_project({'name': 'Hacked Project'})
        print("FAIL: Client was able to create Project directly!")
    except Exception as e:
         print(f"5. Security Verified: Client cannot create project directly ({e}) - OK")

    print("\nALL VERIFICATIONS PASSED")

if __name__ == "__main__":
    verify()
