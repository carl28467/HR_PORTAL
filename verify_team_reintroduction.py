import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hr_portal.settings')
django.setup()

from django.contrib.auth import get_user_model
from apps.clients.models import Client, ClientMember
from apps.projects.models import Project
from apps.teams.models import Team, TeamMember, TeamProject, Team
from apps.teams.services import TeamService
from apps.team_chat.services import ChatService
from django.core.exceptions import ValidationError, PermissionDenied

User = get_user_model()

def clean_db():
    print("Cleaning up...")
    emails = ['admin@test.com', 'userA@test.com', 'userB@test.com', 'userC@test.com']
    users = User.objects.filter(email__in=emails)
    
    # Delete dependent projects/invoices/clients created by these users or linked to them
    from apps.invoices.models import Invoice
    from apps.payments.models import Payment
    Payment.objects.filter(invoice__project__created_by__in=users).delete()
    Invoice.objects.filter(project__created_by__in=users).delete() # Cascade usually handles this if project deleted, but let's be sure
    Project.objects.filter(created_by__in=users).delete()
    Client.objects.filter(name='TestClient').delete()
    Team.objects.filter(name='TestTeam').delete()
    
    users.delete()

def run_verification():
    clean_db()
    print("\n--- Starting Verification ---")

    # 1. Setup Users
    admin = User.objects.create_superuser('admin@test.com', 'admin@test.com', 'password')
    user_a = User.objects.create_user('userA@test.com', 'userA@test.com', 'password')
    user_b = User.objects.create_user('userB@test.com', 'userB@test.com', 'password')
    user_c = User.objects.create_user('userC@test.com', 'userC@test.com', 'password')

    # 2. Setup Client and Project
    client = Client.objects.create(name='TestClient', status='ACTIVE')
    project = Project.objects.create(client=client, name='TestProject', created_by=admin)

    # 3. Setup Permissions
    from apps.core.models import Role, Permission
    from django.contrib.contenttypes.models import ContentType
    
    # Create Permissions
    ct = ContentType.objects.get_for_model(Team)
    perm_chat, _ = Permission.objects.get_or_create(codename='team.chat', name='Can chat in team', content_type=ct, module='team')
    perm_create, _ = Permission.objects.get_or_create(codename='team.create', name='Can create team', content_type=ct, module='team')
    perm_manage, _ = Permission.objects.get_or_create(codename='team.manage_members', name='Can manage team members', content_type=ct, module='team')
    
    # Create Role
    role_emp, _ = Role.objects.get_or_create(name='Employee Verify')
    role_emp.permissions.add(perm_chat)
    
    role_admin, _ = Role.objects.get_or_create(name='Admin Verify')
    role_admin.permissions.add(perm_chat, perm_create, perm_manage)
    
    user_a.roles.add(role_emp)
    user_b.roles.add(role_emp)
    admin.roles.add(role_admin)

    # Grant Client Access only to A
    ClientMember.objects.create(client=client, user=user_a, role='VIEWER')
    print("[OK] Created Users, Permissions, Client, Project. User A has access.")

    service = TeamService(admin)

    # 4. Create Team and Add Members
    team = service.create_team("TestTeam", "Description")
    service.add_member(team.id, user_a.id)
    print("[OK] Created Team and added User A.")

    # 5. Try to Link Project (User B is NOT in team yet) -> Should Succeed
    # Wait, A is in team. A has access. 
    # Current members: A.
    # Link -> Check members access -> A has access. OK.
    
    # BUT, plan says: "Test 1... Add A and B... Try to Link -> Fail".
    # Let's add B first (who has NO access).
    
    try:
        service.add_member(team.id, user_b.id)
        # B has no access to any linked project? No linked projects yet. So adding B is ALLOWED.
        # "Validation Rule ... When linking... FOR EACH team member..."
        # Does adding a member require they have access to *future* linked projects? No.
        # But if projects are *already* linked, adding B should fail.
        # Currently 0 linked projects. So B should be added successfully.
        print("[OK] Added User B to Team (No linked projects yet).")
    except Exception as e:
        print(f"[FAIL] Adding User B failed unexpectedly: {e}")

    # Now we have Team [A, B]. A has access. B has NO access.
    
    # 6. Try to Link Project -> Should Fail because B has no access
    try:
        service.link_project(team.id, project.id)
        print("[FAIL] Project linked despite User B lacking access!")
    except ValidationError as e:
        print(f"[OK] Project linking blocked as expected: {e}")

    # 7. Remove User B
    service.remove_member(team.id, user_b.id)
    print("[OK] Removed User B.")

    # 8. Try Linking Project -> Should Succeed (Only A is member, A has access)
    try:
        service.link_project(team.id, project.id)
        print("[OK] Project linked successfully (User A has access).")
    except Exception as e:
        print(f"[FAIL] Project linking failed unexpectedly: {e}")

    # 9. Try Adding User B to Team (Project is Linked) -> Should Fail
    try:
        service.add_member(team.id, user_b.id)
        print("[FAIL] User B added to team despite lacking access to linked project!")
    except ValidationError as e:
        print(f"[OK] User B addition blocked as expected: {e}")

    # 10. Chat Isolation
    chat_service = ChatService(user_a) # A is in team
    chat_service.send_message(team.id, "Hello Team")
    print("[OK] User A sent message.")

    chat_service_b = ChatService(user_b) # B is NOT in team
    try:
        chat_service_b.get_messages(team.id)
        print("[FAIL] User B (non-member) could read messages!")
    except PermissionDenied:
        print("[OK] User B (non-member) blocked from reading messages.")

    try:
        chat_service_b.send_message(team.id, "Intruder")
        print("[FAIL] User B (non-member) could send message!")
    except PermissionDenied:
         print("[OK] User B (non-member) blocked from sending.")
         
    print("\n--- Verification Complete ---")

if __name__ == '__main__':
    run_verification()
