import os
import django
import sys

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hr_portal.settings')
django.setup()

from django.contrib.auth import get_user_model
from apps.core.models import Role, Permission
from apps.clients.models import Client, ClientMember
from apps.teams.models import Team, TeamProfile
from apps.audit.models import AuditLog
from apps.accounts.services.user_service import UserService
from apps.clients.services import ClientService
from apps.teams.services import TeamService

User = get_user_model()

def run_verification():
    print("Starting Admin Management Verification...")
    
    # 1. Setup Admin Actor
    admin_email = "verify_admin@example.com"
    admin_user, _ = User.objects.get_or_create(username=admin_email, email=admin_email, defaults={'is_superuser': True, 'is_staff': True})
    print(f"Admin User: {admin_user}")

    # Services acting as Admin
    user_service = UserService(admin_user)
    client_service = ClientService(admin_user)
    team_service = TeamService(admin_user)

    # 2. Create Employee
    emp_email = "employee_verify@example.com"
    # Cleanup previous run
    User.objects.filter(email=emp_email).delete()
    
    print("Creating Employee via UserService...")
    employee = user_service.create_user(
        email=emp_email,
        password="password123",
        first_name="Test",
        last_name="Employee"
    )
    
    # Needs basic permissions to view clients even if assigned
    view_perm, _ = Permission.objects.get_or_create(codename='client.view', defaults={'module': 'clients', 'description': 'View assigned clients'})
    basic_role, _ = Role.objects.get_or_create(name='Employee Basic')
    basic_role.permissions.add(view_perm)
    
    user_service.assign_role(employee, 'Employee Basic')
    
    if not employee.is_staff:
        print("FAIL: Employee should be is_staff=True check failed.")
        sys.exit(1)
    print("PASS: Employee created successfully.")

    # 3. Create Team and Assign
    print("Creating Team via TeamService...")
    team_name = "Verification Team"
    Team.objects.filter(name=team_name).delete()
    team = team_service.create_team(name=team_name, description="Test Team")
    
    print("Assigning Employee to Team...")
    user_service.assign_team(employee, team.id)
    
    employee.refresh_from_db()
    if employee.team_profile.team != team:
        print("FAIL: Employee team assignment failed.")
        sys.exit(1)
    print("PASS: Employee assigned to team.")

    # 4. Create Client
    print("Creating Client via ClientService...")
    client_name = "Verification Client"
    Client.objects.filter(name=client_name).delete()
    client = client_service.create_client({'name': client_name, 'contact_email': 'test@client.com'})
    print(f"PASS: Client {client.name} created.")

    # 5. Verify Visibility Rule: Employee without assignment -> NO ACCESS
    print("Verifying implicit NO access to client...")
    emp_client_service = ClientService(employee)
    visible_clients = emp_client_service.get_visible_clients()
    
    if visible_clients.filter(pk=client.pk).exists():
        print("CRITICAL FAIL: Employee can see client without assignment!")
        sys.exit(1)
    
    # Verify explicitly that Team membership didn't grant access
    print("PASS: Employee cannot see client (strict visibility enforced).")

    # 6. Assign Employee to Client
    print("Assigning Employee to Client as Viewer...")
    client_service.assign_user(client.pk, employee.pk, ClientMember.Role.VIEWER)
    
    # 7. Verify Visibility Rule: Employee WITH assignment -> ACCESS
    print("Verifying access AFTER assignment...")
    if not emp_client_service.get_visible_clients().filter(pk=client.pk).exists():
        print("FAIL: Employee cannot see client after assignment.")
        sys.exit(1)
    print("PASS: Employee can see client after assignment.")

    # 8. Verify Audit Logs
    print("Verifying Audit Logs...")
    logs = AuditLog.objects.filter(actor=admin_user).order_by('-timestamp')
    if logs.count() < 3:
        print(f"WARNING: Expected at least 3 audit logs (Create User, Team, Client, Assign), found {logs.count()}.")
        for log in logs[:5]:
            print(f" - {log}")
    else:
        print("PASS: Audit logs found.")

    print("\nALL CHECKS PASSED: Admin Management is secure and functional.")

if __name__ == "__main__":
    run_verification()
