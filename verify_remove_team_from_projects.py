import os
import django
from django.conf import settings

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hr_portal.settings')
django.setup()

from django.contrib.auth import get_user_model
from django.contrib.auth import get_user_model
# from django.contrib.auth.models import Permission # Removing standard permission
# from django.contrib.contenttypes.models import ContentType # Removing CT
from apps.clients.models import Client, ClientMember
from apps.projects.models import Project, ProjectMember
from apps.teams.models import Team, TeamProfile
from apps.core.models import Role, Permission # Import custom Permission
from apps.projects.services import ProjectService
from apps.clients.services import ClientService
from django.core.exceptions import PermissionDenied, ObjectDoesNotExist

User = get_user_model()

def run_verification():
    print("--- Starting Verification: Remove Team from Projects ---")

    # 1. Setup Data
    print("\n[1] Setting up test data...")
    
    # Create Permissions
    # Custom Permission model uses 'module' and 'codename'
    
    perm_client_view, _ = Permission.objects.get_or_create(
        codename='client.view',
        defaults={'description': 'View Client', 'module': 'clients'}
    )
    perm_project_view, _ = Permission.objects.get_or_create(
        codename='project.view',
        defaults={'description': 'View Project', 'module': 'projects'}
    )
    
    # Create Role
    role_employee, _ = Role.objects.get_or_create(name='Employee Verify')
    role_employee.permissions.add(perm_client_view, perm_project_view)
    
    # Create Admin
    admin_user, _ = User.objects.get_or_create(username="admin_verifier", defaults={'email': 'admin@example.com', 'is_superuser': True, 'is_staff': True})
    
    # Create Users and Assign Role
    user_team_only, _ = User.objects.get_or_create(username="user_team_only", defaults={'email': 'team@example.com'})
    user_team_only.roles.add(role_employee)
    
    user_client_only, _ = User.objects.get_or_create(username="user_client_only", defaults={'email': 'client@example.com'})
    user_client_only.roles.add(role_employee)
    
    user_both, _ = User.objects.get_or_create(username="user_both", defaults={'email': 'both@example.com'})
    user_both.roles.add(role_employee)
    
    # Create Team
    team_alpha, _ = Team.objects.get_or_create(name="Alpha Team")
    
    # Create Client
    client_acme, _ = Client.objects.get_or_create(name="Acme Corp")
    
    # Helper to assign client access
    # Assuming ClientMember or similar exists, but ClientService check_permission uses 'get_visible_clients'.
    # Based on codebase, typically we might have a ClientMember model or logic.
    # Let's inspect ClientService briefly if needed, but for now we'll assume we need to give them permissions or membership.
    # Looking at previous context, there is ClientMember or User.clients related name? 
    # Let's try to find how to give access. "Building Client and Team Backbone" mentions explicit relationships.
    # We will assume a simple assignment logic or use the service if available.
    
    # CHECK: Does Project model have 'team' field?
    print("\n[2] Checking Project model structure...")
    if hasattr(Project, 'team'):
        print("FAIL: Project model still has 'team' field.")
        return
    else:
        print("PASS: Project model DOES NOT have 'team' field.")

    # Create Project
    print("\n[3] Creating Project...")
    project_svc_admin = ProjectService(admin_user)
    try:
        project_x = project_svc_admin.create_project({
            'name': 'Project X',
            'client': client_acme,
            'description': 'Test Project'
        })
        print(f"PASS: Project '{project_x.name}' created successfully.")
    except Exception as e:
        # If it already exists from previous run
        project_x = Project.objects.filter(name='Project X').first()
        if project_x:
            print(f"PASS: Project '{project_x.name}' retrieved.")
        else:
            print(f"FAIL: Could not create project. {e}")
            return

    # Assign Users to Team
    # TeamProfile links user to team
    TeamProfile.objects.update_or_create(user=user_team_only, defaults={'team': team_alpha})
    TeamProfile.objects.update_or_create(user=user_both, defaults={'team': team_alpha})
    # user_client_only has NO team
    TeamProfile.objects.filter(user=user_client_only).update(team=None)

    # Assign Client Access
    try:
        ClientMember.objects.update_or_create(
            client=client_acme, 
            user=user_client_only, 
            defaults={'role': ClientMember.Role.VIEWER}
        )
        ClientMember.objects.update_or_create(
            client=client_acme, 
            user=user_both, 
            defaults={'role': ClientMember.Role.VIEWER}
        )
        # user_team_only has NO client access
        ClientMember.objects.filter(client=client_acme, user=user_team_only).delete()
    except Exception as e:
        print(f"WARNING: ClientMember setup failed: {e}")

    # 4. Verify Visibility
    print("\n[4] Verifying Visibility Rules...")

    # Case A: User in Team ONLY (Should NOT see project)
    svc_team_only = ProjectService(user_team_only)
    visible_projects_team = svc_team_only.get_visible_projects()
    if project_x in visible_projects_team:
        print("FAIL: User in Team (but no Client access) CAN see Project.")
    else:
        print("PASS: User in Team (no Client access) CANNOT see Project.")

    # Case B: User in Client ONLY (Should see project)
    svc_client_only = ProjectService(user_client_only)
    visible_projects_client = svc_client_only.get_visible_projects()
    
    if project_x in visible_projects_client:
        print("PASS: User in Client (no Team) CAN see Project.")
    else:
        # Debug why failed
        print("FAIL: User in Client (no Team) CANNOT see Project.")
        client_svc = ClientService(user_client_only)
        if client_acme in client_svc.get_visible_clients():
             print("DEBUG: Client IS visible. Permission issue?")
        else:
             print("DEBUG: Client IS NOT visible. Permission 'client.view' missing?")


    # Case C: User in Both (Should see project)
    svc_both = ProjectService(user_both)
    visible_both = svc_both.get_visible_projects()
    if project_x in visible_both:
         print("PASS: User in Both CAN see Project.")
    else:
         print("FAIL: User in Both CANNOT see Project (Check permissions).")

    # 5. Verify Team Changes have Zero Impact
    print("\n[5] Verifying Dynamic Team Changes...")
    
    # Remove user_both from Team
    tp = TeamProfile.objects.get(user=user_both)
    tp.team = None
    tp.save()
    
    # Check visibility again
    svc_both_after = ProjectService(user_both)
    if project_x in svc_both_after.get_visible_projects():
        print("PASS: Removing User from Team did NOT revoke Project access.")
    else:
        print("FAIL: Removing User from Team DID revoke Project access!")

    # Add user_team_only to Team (already there, but let's confirm explicit add doesn't help)
    # They still have no client access.
    if project_x in svc_team_only.get_visible_projects():
        print("FAIL: User in Team still sees project without Client access.")
    else:
        print("PASS: User strictly in Team (no Client access) still CANNOT see project.")

    print("\n--- Verification Complete ---")

if __name__ == '__main__':
    run_verification()
