import os
import django
from django.conf import settings

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hr_portal.settings')
django.setup()

from django.contrib.auth import get_user_model
from apps.clients.models import Client, ClientMember
from apps.clients.services import ClientService
from apps.teams.models import Team, TeamProfile
from apps.teams.services import TeamService
from apps.core.models import Role, Permission

User = get_user_model()

def verify():
    print("--- Verification Phase 1 ---")
    
    # 1. Setup Actor (Admin)
    admin, _ = User.objects.get_or_create(username='admin_test', email='admin_test@example.com')
    admin.set_password('password')
    admin.save()
    
    # Assign 'client.create', 'client.view_all', 'team.create' via Role to admin
    role_admin, _ = Role.objects.get_or_create(name='TestAdmin')
    perms = Permission.objects.filter(codename__in=['client.create', 'client.view_all', 'team.create', 'client.assign_user'])
    role_admin.permissions.set(perms)
    admin.roles.add(role_admin)
    
    print(f"Admin setup complete. Perms: {[p.codename for p in perms]}")

    # 2. Test ClientService Create
    service = ClientService(actor=admin)
    try:
        client = service.create_client({
            'name': 'Test Client A',
            'contact_email': 'test@client-a.com'
        })
        print(f"PASS: Client created: {client}")
    except Exception as e:
        print(f"FAIL: Client create failed: {e}")
        return

    # 3. Test Team Creation
    team_service = TeamService(actor=admin)
    try:
        team = team_service.create_team(name='Engineering', description='Dev Team')
        print(f"PASS: Team created: {team}")
    except Exception as e:
        print(f"FAIL: Team create failed: {e}")

    # 4. Setup Employee and Test Visibility
    emp, _ = User.objects.get_or_create(username='emp_test', email='emp_test@example.com')
    
    # Emp has 'client.view' but NOT 'client.view_all'
    role_emp, _ = Role.objects.get_or_create(name='TestEmployee')
    perm_view = Permission.objects.get(codename='client.view')
    role_emp.permissions.add(perm_view)
    emp.roles.add(role_emp)
    
    emp_service = ClientService(actor=emp)
    visible = emp_service.get_visible_clients()
    print(f"Employee visible clients (should be 0): {visible.count()}")
    if visible.count() != 0:
        print("FAIL: Employee sees unassigned clients")
    
    # Assign Employee to Client
    print("Assigning Employee to Client A...")
    service.assign_user(client.pk, emp.pk, 'VIEWER')
    
    visible_after = emp_service.get_visible_clients()
    print(f"Employee visible clients (should be 1): {visible_after.count()}")
    if visible_after.count() == 1:
        print("PASS: Assignment visibility check.")
    else:
        print("FAIL: Visibility check after assignment.")

    # 5. Verify Audit Log (Indirectly check if table has entries)
    from apps.audit.models import AuditLog
    logs = AuditLog.objects.filter(target_model='Client')
    print(f"Audit Logs for Client: {logs.count()}")
    if logs.count() > 0:
        print("PASS: Audit logging active.")
    else:
        print("WARN: No audit logs found (might be async or signal issue).")

if __name__ == '__main__':
    verify()
