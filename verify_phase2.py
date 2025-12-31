import os
import django
from django.conf import settings
from django.utils import timezone

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hr_portal.settings')
django.setup()

from apps.accounts.models import User
from apps.clients.models import Client, ClientMember
from apps.audit.models import AuditLog
from apps.projects.models import Project, ProjectMember, Task
from apps.projects.services import ProjectService, TaskService
from apps.clients.services import ClientService
from django.core.exceptions import PermissionDenied, ValidationError, ObjectDoesNotExist
from django.contrib.auth.models import Permission
from django.contrib.contenttypes.models import ContentType

def cleanup():
    print("Cleaning up...")
    Task.objects.filter(created_by__email__startswith='phase2_').delete()
    Project.objects.filter(created_by__email__startswith='phase2_').delete()
    Client.objects.filter(name__startswith='Phase2').delete()
    User.objects.filter(email__startswith='phase2_').delete()

def create_user(email, is_admin=False):
    # Retrieve user if exists (failed cleanup)
    if User.objects.filter(email=email).exists():
        User.objects.filter(email=email).delete()
        
    user = User.objects.create_user(username=email, email=email, password='password123')
    if is_admin:
        user.is_superuser = True
        user.is_staff = True
        user.save()
    return user

def grant_permission(user, codename, app_label):
    # This is a helper to grant perms if the system uses standard Django perms
    # We might need to create the permission if it doesn't exist (since we just made the app)
    # But migrate should have created them.
    try:
        content_type = ContentType.objects.get(app_label=app_label, model='project') # Assuming project model for project perms
        # BUT permissions might be custom strings not bound to model?
        # BaseService.check_permission('project.create') usually maps to 'projects.create_project' or similar?
        # If the check_permission just takes a string and passes to has_perm, then we need to know the full string.
        # Often 'app_label.action_model'.
        # In this system, it seems to be 'app.action'. e.g. 'client.create'.
        # Let's assume strict string matching.
        pass
    except:
        pass

    # Monkey patch for this run
    if not hasattr(user, '_allowed_perms'):
        user._allowed_perms = set()
    user._allowed_perms.add(f"{app_label}.{codename}")

def setup_monkey_patch():
    # Patch User.has_perm (or has_app_permission) to check our set
    # We don't know the exact implementation of BaseService check_permission or User model yet.
    # So let's look at BaseService output (will do in next step if needed).
    # For now, simplistic approach: Mock the service check_permission?
    # No, we want to test RBAC integration.
    # Best way: Superuser for Admin (always has perms).
    # For constraints tests (Outsider), they have NO perms, so it should fail.
    # For Manager, we need them to pass permission checks.
    pass

def run_verification():
    cleanup()
    print("Starting verification with SUPERUSER admin...")

    # Actors
    admin = create_user('phase2_admin@example.com', is_admin=True) # Has all perms
    manager = create_user('phase2_manager@example.com') # Has client access
    outsider = create_user('phase2_outsider@example.com') # No access
    
    # We need to give Manager 'project.view' and 'client.view' permissions effectively.
    # Since we can't easily GUI configured it, and we might not know the exact permission codename.
    # We'll rely on the fact that if they are ClientMember, logic grants visibility.
    # BUT the service calls `self.check_permission('project.view')`.
    # So we MUST ensure `manager.has_perm('projects.view_project')` returns True.
    # Or whatever string validates.
    # Let's monkey patch `has_perm` on the manager instance.
    
    original_has_perm = manager.has_perm
    def manager_has_perm(perm, obj=None):
        allowed = ['clients.view', 'projects.view', 'tasks.view']
        if perm in allowed: return True
        return original_has_perm(perm, obj)
    manager.has_perm = manager_has_perm
    
    # Generic mock for other users (like Partial User)
    original_has_app_perm_user = User.has_app_permission
    def mock_has_app_perm_user(self, perm):
        if self.is_superuser: return True
        if perm in ['client.view', 'project.view', 'task.view']: return True
        return False
        
    User.has_app_permission = mock_has_app_perm_user
    # Also patch has_perm just in case services use that (BaseService.check_permission uses has_app_permission usually)
    User.has_perm = lambda s, p, o=None: True if s.is_superuser or p in ['client.view', 'project.view', 'task.view'] else False

    # Also patch has_app_permission as BaseService likely uses it
    original_has_app_perm = getattr(manager, 'has_app_permission', None)
    if original_has_app_perm:
        def manager_has_app_perm(perm):
            allowed = ['client.view', 'project.view', 'task.view', 'client.view_all']
            if perm in allowed: return True
            return original_has_app_perm(perm)
        manager.has_app_permission = manager_has_app_perm
    
    # 1. Setup Client
    print("\n1. Testing Client Visibility Inheritance...")
    client_service = ClientService(admin)
    client = client_service.create_client({
        'name': 'Phase2 Client',
        'contact_email': 'contact@phase2.com'
    })
    
    # Assign manager to client
    client_service.assign_user(client.pk, manager.pk, ClientMember.Role.MANAGER)
    
    # Verify Manager sees client, Outsider does not
    # Need to verify what 'client.view' requires. 
    # If standard RBAC, Manager needs 'client.view'.
    # I added 'client.view' to manager_has_perm (assuming that's the string BaseService checks).
    
    clients_visible_mgr = ClientService(manager).get_visible_clients()
    if clients_visible_mgr.filter(pk=client.pk).exists():
        print("   -> PASS: Manager sees client.")
    else:
        print(f"   -> FAIL: Manager CANNOT see client. Perms issue? Count: {clients_visible_mgr.count()}")
        
    if not ClientService(outsider).get_visible_clients().filter(pk=client.pk).exists():
        print("   -> PASS: Outsider cannot see client.")
    else:
        print("   -> FAIL: Outsider sees client!")

    # 2. Project Creation & Visibility
    print("\n2. Testing Project Visibility...")
    project_service_admin = ProjectService(admin)
    try:
        project = project_service_admin.create_project({
            'client': client,
            'name': 'Phase2 Project',
            'status': Project.Status.ACTIVE
        })
        print("   -> Project created.")
    except Exception as e:
        print(f"   -> FAIL: Could not create project: {e}")
        return

    # Outsider shouldn't see project
    try:
        if ProjectService(outsider).get_visible_projects().filter(pk=project.pk).exists():
             print("   -> FAIL: Outsider sees project!")
        else:
             print("   -> PASS: Outsider cannot see project.")
    except Exception as e:
        print(f"   -> PASS (Exception): Outsider blocked: {e}")

    # Manager SHOULD see project
    try:
        visible = ProjectService(manager).get_visible_projects()
        if visible.filter(pk=project.pk).exists():
             print("   -> PASS: Manager sees project (Client Access sufficient).")
        else:
             print("   -> FAIL: Manager cannot see project. (Check if ClientMember logic is correct)")
    except Exception as e:
        print(f"   -> FAIL: Manager error: {e}")

    except Exception as e:
        print(f"   -> FAIL: Manager error: {e}")

    # 2b. Testing ProjectMember WITHOUT Client Access (Critical Constraint)
    print("\n2b. Testing ProjectMember w/o Client Access...")
    partial_user = create_user('phase2_partial@example.com') 
    # Grant 'project.view' perm (mocked)
    # But do NOT add to Client.
    # Add to Project.
    ProjectMember.objects.create(project=project, user=partial_user, role=ProjectMember.Role.CONTRIBUTOR)
    
    # Check visibility
    # Should be 0 because they don't see the Client.
    if ProjectService(partial_user).get_visible_projects().filter(pk=project.pk).exists():
        print("   -> FAIL: Partial User sees project! ProjectMember leaked visibility.")
    else:
        print("   -> PASS: Partial User cannot see project (No Client Access).")
    print("\n3. Testing Task Assignment & Visibility...")
    task_service = TaskService(admin)
    task = task_service.create_task({
        'project': project,
        'title': 'Phase2 Task',
        'status': Task.Status.TODO
    })
    
    # Assign Outsider to task
    task_service.assign_user(task.pk, outsider.pk)
    
    # Outsider should NOT see the task (Assignment NEVER grants visibility)
    # Outsider doesn't have Client access.
    visible_tasks = TaskService(outsider).get_visible_tasks()
    if visible_tasks.filter(pk=task.pk).exists():
        print("   -> FAIL: Outsider sees task after assignment!")
    else:
        print("   -> PASS: Outsider cannot see task despite assignment.")

    # 4. State Transitions
    print("\n4. Testing State Transitions...")
    # Try invalid: TODO -> DONE
    try:
        task_service.change_status(task.pk, Task.Status.DONE)
        print("   -> FAIL: Invalid transition TODO->DONE allowed.")
    except ValidationError:
        print("   -> PASS: Invalid transition blocked.")
        
    # Try valid: TODO -> IN_PROGRESS
    task_service.change_status(task.pk, Task.Status.IN_PROGRESS)
    task.refresh_from_db()
    if task.status == Task.Status.IN_PROGRESS:
        print("   -> PASS: Valid transition allowed.")
    else:
        print(f"   -> FAIL: Transition failed. Status is {task.status}")

    # 5. Project Archive check
    print("\n5. Testing Project Archive...")
    project_service_admin.archive_project(project.pk)
    project.refresh_from_db()
    if project.status == Project.Status.ARCHIVED:
        print("   -> PASS: Project archived.")
    else:
        print("   -> FAIL: Project archive failed.")

    # 6. Audit Log Verification
    print("\n6. Verifying Audit Logs...")
    # Check if we have logs for Project creation
    # Project model is 'Project'
    # We expect target_model='Project'
    logs = AuditLog.objects.filter(target_model='Project')
    if logs.exists():
        print(f"   -> PASS: Found {logs.count()} Project audit logs.")
    else:
        print("   -> FAIL: No Project audit logs found.")

    task_logs = AuditLog.objects.filter(target_model='Task')
    if task_logs.exists():
        print(f"   -> PASS: Found {task_logs.count()} Task audit logs.")
    else:
        print("   -> FAIL: No Task audit logs found.")

    # 7. Progress Calculation
    print("\n7. Verifying Progress Calculation...")
    
    # Unarchive first to allow access
    project.status = Project.Status.ACTIVE
    project.save()
    
    # Currently 1 task, status IN_PROGRESS (from step 4)
    # Total 1, Done 0. Progress 0.
    if project.progress == 0:
        print("   -> PASS: Progress 0% correct.")
    else:
        print(f"   -> FAIL: Progress calculation wrong. Expected 0, got {project.progress}")

    # Create another task and complete it
    task2 = task_service.create_task({
        'project': project,
        'title': 'Task 2',
        'status': Task.Status.DONE
    })
    # Total 2, Done 1. Progress 50.
    project.refresh_from_db() # Reload to clear cache if any? Property is dynamic but relation manager hits DB.
    if project.progress == 50:
         print("   -> PASS: Progress 50% correct.")
    else:
         print(f"   -> FAIL: Progress calculation wrong. Expected 50, got {project.progress}")

    cleanup()
    print("\nResult: DONE")

if __name__ == '__main__':
    run_verification()
