
import os
import django

import sys
import os
sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hr_portal.settings')
django.setup()

from django.contrib.auth import get_user_model
from apps.projects.models import Project, ProjectProposal
from apps.clients.models import ClientMember, Client

User = get_user_model()

print("--- Debugging Permissions ---")

# List all users and their client memberships
for user in User.objects.all():
    print(f"\nUser: {user.username} ({user.email})")
    memberships = ClientMember.objects.filter(user=user)
    if memberships.exists():
        for m in memberships:
            print(f"  - Member of Client: '{m.client.name}' (ID: {m.client.id}) | Role: {m.role}")
    else:
        print("  - No Client Memberships")

print("\n--- Projects and Proposals ---")
# List recent projects and their clients
for project in Project.objects.all().order_by('-created_at')[:5]:
    client_name = project.client.name if project.client else "None"
    client_id = project.client.id if project.client else "None"
    print(f"\nProject: '{project.name}' (ID: {project.id})")
    print(f"  - Client: '{client_name}' (ID: {client_id})")
    
    proposals = ProjectProposal.objects.filter(project=project)
    for p in proposals:
        print(f"  - Proposal: {p.title} (ID: {p.id}) | Status: {p.status}")

print("\n--- Check Logic ---")
# Simulate the check for the first project with a proposal and a client owner
for project in Project.objects.all():
    if not project.client:
        continue
    
    # metrics
    owner_membership = ClientMember.objects.filter(client=project.client, role=ClientMember.Role.OWNER).first()
    if owner_membership:
        user = owner_membership.user
        print(f"\nSimulating check for User '{user.username}' on Project '{project.name}':")
        
        # The check from views.py
        membership = ClientMember.objects.filter(client=project.client, user=user).first()
        print(f"  - Found Membership: {membership}")
        if membership:
            print(f"  - Role: {membership.role}")
            print(f"  - Expected Roles: {[ClientMember.Role.OWNER, ClientMember.Role.MANAGER]}")
            
            if membership.role not in [ClientMember.Role.OWNER, ClientMember.Role.MANAGER]:
                 print("  -> RESULT: Permission Denied (Role mismatch)")
            else:
                 print("  -> RESULT: Permission Allowed")
        else:
             print("  -> RESULT: Permission Denied (No membership)")
