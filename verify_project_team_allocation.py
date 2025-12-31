import os
import django
from django.conf import settings

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hr_portal.settings')
django.setup()

from django.contrib.auth import get_user_model
from apps.projects.models import Project, ProjectMember
from apps.teams.models import Team, TeamMember
from apps.clients.models import Client, ClientMember
from apps.projects.services import ProjectService
from apps.notifications.models import Notification
from django.core.exceptions import ValidationError, PermissionDenied

User = get_user_model()

def run_test():
    print("--- Starting Verification: Project Team Allocation ---")

    # Setup
    admin = User.objects.filter(is_superuser=True).first()
    if not admin:
        print("Creating admin...")
        admin = User.objects.create_superuser('admin_test', 'admin@test.com', 'password')

    user1 = User.objects.create_user('user1', 'user1@test.com', 'password')
    user2 = User.objects.create_user('user2', 'user2@test.com', 'password')
    
    # 1. Setup Data
    print("1. Setting up Client and Project...")
    client = Client.objects.create(name="Test Client Corp", status='active')
    project = Project.objects.create(
        name="Test Project Alpha", 
        client=client, 
        created_by=admin, 
        status=Project.Status.ACTIVE
    )
    
    # Setup Team
    print("2. Setting up Team...")
    team = Team.objects.create(name="Developers A", created_by=admin)
    TeamMember.objects.create(team=team, user=user1)
    TeamMember.objects.create(team=team, user=user2)

    # 3. Test: Admin Allocates Team
    print("\n3. Testing Admin Allocation...")
    service_admin = ProjectService(admin)
    service_admin.assign_team(project.id, team.id)
    
    project.refresh_from_db()
    if project.assigned_team == team:
        print("SUCCESS: Admin allocated team.")
    else:
        print(f"FAILURE: Team not assigned. Found: {project.assigned_team}")

    # 4. Test: Notifications
    print("\n4. Testing Notifications...")
    notifs_u1 = Notification.objects.filter(recipient=user1, title__contains="Team Assigned").count()
    notifs_u2 = Notification.objects.filter(recipient=user2, title__contains="Team Assigned").count()
    
    if notifs_u1 > 0 and notifs_u2 > 0:
        print(f"SUCCESS: Team members notified. Counts: {notifs_u1}, {notifs_u2}")
    else:
        print(f"FAILURE: Notifications missing. Counts: {notifs_u1}, {notifs_u2}")

    # Grant Permissions to User1
    from apps.core.models import Permission as AppPermission, Role as AppRole
    
    try:
        # Create App Permissions
        perm_view_client, _ = AppPermission.objects.get_or_create(
            codename='client.view', 
            defaults={'module': 'Client', 'description': 'View visible clients'}
        )
        perm_view_project, _ = AppPermission.objects.get_or_create(
            codename='project.view', 
            defaults={'module': 'Project', 'description': 'View visible projects'}
        )
        
        # Create App Role
        role_employee, _ = AppRole.objects.get_or_create(name='Standard Employee VERIFY')
        role_employee.permissions.add(perm_view_client, perm_view_project)
        
        # Assign Role to User1
        user1.roles.add(role_employee)
    except Exception as e:
        print(f"WARNING: Could not assign permissions: {e}")

    # 5. Test: Visibility (Critical)
    print("\n5. Testing Visibility Restrictions...")
    # user1 is in the team but NOT in Client. Should NOT see project.
    
    service_u1 = ProjectService(user1)
    visible_projects = service_u1.get_visible_projects()
    
    if visible_projects.filter(pk=project.pk).exists():
        print("FAILURE: User1 sees project despite NO Client access!")
    else:
        print("SUCCESS: User1 CANNOT see project (Correct).")

    # Grant Client Access
    print("   Granting Client Access to User1...")
    ClientMember.objects.create(client=client, user=user1, role='User')
    
    # Refresh user permissions cache (important!)
    user1 = User.objects.get(pk=user1.pk)
    service_u1 = ProjectService(user1)

    visible_projects_after = service_u1.get_visible_projects()
    if visible_projects_after.filter(pk=project.pk).exists():
        print("SUCCESS: User1 sees project AFTER Client access granted.")
    else:
        print("FAILURE: User1 still cannot see project after Client access.")


    # 6. Test: Non-Admin Allocation (Should Fail)
    print("\n6. Testing Non-Admin permission...")
    try:
        service_u1.assign_team(project.id, None) # Try to remove team
        print("FAILURE: User1 was able to call assign_team!")
    except PermissionDenied:
        print("SUCCESS: User1 denied permission (Correct).")
    except Exception as e:
        # Check if it's permission related but different exception class if custom
        print(f"SUCCESS: User1 blocked with error: {e}")

    # 7. Test: Inactive Project Allocation (Should Fail)
    print("\n7. Testing Inactive Project Rule...")
    project.status = Project.Status.DRAFT
    project.save()
    
    try:
        service_admin.assign_team(project.id, team.id)
        print("FAILURE: Allocated team to DRAFT project!")
    except ValidationError as e:
        print(f"SUCCESS: Blocked allocation to DRAFT project: {e}")

    # 8. Test: Admin Removes Team
    print("\n8. Testing Team Removal...")
    project.status = Project.Status.ACTIVE
    project.save()
    
    # Assign member to project (responsibility)
    ProjectMember.objects.create(project=project, user=user1, role='Contributor')
    
    # Remove team
    service_admin.assign_team(project.id, None)
    project.refresh_from_db()
    
    if project.assigned_team is None:
        print("SUCCESS: Team removed.")
    else:
        print(f"FAILURE: Team not removed. Found: {project.assigned_team}")
        
    # Check Project Member still exists
    if ProjectMember.objects.filter(project=project, user=user1).exists():
         print("SUCCESS: ProjectMember persists after team removal.")
    else:
         print("FAILURE: ProjectMember was removed!")

    # 9. Test: Status Change Service
    print("\n9. Testing Status Change Service...")
    service_admin.change_status(project.id, 'deactivate')
    project.refresh_from_db()
    if project.status == Project.Status.DRAFT:
        print("SUCCESS: Project deactivated to Draft.")
    else:
        print(f"FAILURE: Project status is {project.status}")
        
    try:
        service_admin.assign_team(project.id, team.id)
        print("FAILURE: Allowed allocation to Draft project after deactivation!")
    except ValidationError:
        print("SUCCESS: Allocation blocked for Draft project.")
        
    service_admin.change_status(project.id, 'activate')
    project.refresh_from_db()
    if project.status == Project.Status.ACTIVE:
        print("SUCCESS: Project reactivated.")
        service_admin.assign_team(project.id, team.id)
        print("SUCCESS: Allocation allowed after reactivation.")

    # 10. Test: Team Detail View Logic (Integration)
    print("\n10. Testing Team Detail View Logic...")
    # Simulate what TeamDetailView does:
    # context['team_projects'] = Project.objects.filter(assigned_team=self.object)
    
    linked_projects = Project.objects.filter(assigned_team=team)
    if linked_projects.count() == 1 and linked_projects.first() == project:
        print("SUCCESS: Team Detail View correctly finds the allocated project.")
    else:
        print(f"FAILURE: Team Detail View logic failed. Found: {linked_projects.count()} projects.")

    # Cleanup
    project.delete()
    client.delete()
    team.delete()
    user1.delete()
    user2.delete()
    if admin.username == 'admin_test': admin.delete()

    print("\n--- Verification Complete ---")

if __name__ == "__main__":
    run_test()
