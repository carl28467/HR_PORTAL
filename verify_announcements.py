import os
import django
from django.conf import settings
from django.utils import timezone
from datetime import timedelta

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hr_portal.settings')
django.setup()

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.db import transaction
from django.core.exceptions import PermissionDenied, ValidationError

from apps.announcements.models import Announcement
from apps.announcements.services import AnnouncementService
from apps.core.models import Role # Assuming Role based RBAC
from apps.core.utils import USER_TYPE_EMPLOYEE, USER_TYPE_CLIENT

User = get_user_model()

def setup_test_users():
    print("Setting up test users...")
    # Admin User
    admin, _ = User.objects.get_or_create(
        email='admin@test.com', 
        defaults={'username': 'admin_test', 'is_superuser': True, 'is_staff': True}
    )
    admin.is_superuser = True
    admin.is_staff = True
    admin.save()

    # Employee User
    employee, _ = User.objects.get_or_create(
        email='employee@test.com', 
        defaults={'username': 'employee_test', 'is_staff': True}
    )
    employee.is_superuser = False
    employee.is_staff = True
    # clear roles/perms
    employee.user_permissions.clear()
    employee.groups.clear()
    employee.save()

    # Client User
    client_user, _ = User.objects.get_or_create(
        email='client@test.com', 
        defaults={'username': 'client_test', 'is_staff': False}
    )
    client_user.is_superuser = False
    client_user.is_staff = False
    # Make sure they are identified as client
    # Assuming role Assignment handles this or Core Utils.
    # We'll need to mock the Role or ClientMember if needed.
    # For now, let's assign a Client Role if it exists, or rely on 'is_client_member' attribute via ClientService Logic?
    # Our `get_user_type` checks: `user.roles.filter(name='Client').exists()`
    
    client_role, _ = Role.objects.get_or_create(name='Client', defaults={'description': 'Client Access'})
    client_user.roles.add(client_role)
    client_user.save()

    # Grant Admin permissions
    create_perm = Permission.objects.get(codename='create_announcement')
    publish_perm = Permission.objects.get(codename='publish_announcement')
    # view_perm = Permission.objects.get(codename='view_announcement') # Removed custom, using default? No, we removed it.
    
    admin.user_permissions.add(create_perm, publish_perm)

    return admin, employee, client_user

def test_announcements():
    print("\nStarting Advertisement Verification...")
    
    admin, employee, client = setup_test_users()

    # 1. Admin Create Draft
    print("\n1. Testing Admin Create Draft...")
    data = {
        'title': 'Test Announcement',
        'message': 'This is a test.',
        'audience': Announcement.Audience.BOTH
    }
    announcement = AnnouncementService.create_announcement(admin, data)
    assert announcement.status == Announcement.Status.DRAFT
    assert announcement.created_by == admin
    print("   [PASS] Admin created draft.")

    # 2. Employee Create (Should Fail)
    print("\n2. Testing Employee Create (Should Fail)...")
    try:
        AnnouncementService.create_announcement(employee, data)
        print("   [FAIL] Employee should not be able to create.")
    except PermissionDenied:
        print("   [PASS] Employee blocked from creating.")

    # 3. Publish Announcement
    print("\n3. Testing Publish...")
    published = AnnouncementService.publish_announcement(admin, announcement)
    assert published.status == Announcement.Status.PUBLISHED
    assert published.published_at is not None
    print("   [PASS] Announcement published.")

    # 4. Audience Visibility
    print("\n4. Testing Audience Visibility...")
    
    # Create specific announcements
    emp_ann = AnnouncementService.create_announcement(admin, {'title': 'Emp Only', 'message': 'Hi', 'audience': Announcement.Audience.EMPLOYEES})
    AnnouncementService.publish_announcement(admin, emp_ann)

    client_ann = AnnouncementService.create_announcement(admin, {'title': 'Client Only', 'message': 'Hi', 'audience': Announcement.Audience.CLIENTS})
    AnnouncementService.publish_announcement(admin, client_ann)

    # Verify Employee sees: BOTH (published above) + EMPLOYEES
    # Should NOT see CLIENTS
    emp_visible = AnnouncementService.get_announcements_for_user(employee)
    titles = [a.title for a in emp_visible]
    assert 'Test Announcement' in titles  # BOTH
    assert 'Emp Only' in titles          # EMPLOYEES
    assert 'Client Only' not in titles   # CLIENTS
    print(f"   [PASS] Employee sees: {titles}")

    # Verify Client sees: BOTH + CLIENTS
    # Should NOT see EMPLOYEES
    client_visible = AnnouncementService.get_announcements_for_user(client)
    titles = [a.title for a in client_visible]
    assert 'Test Announcement' in titles  # BOTH
    assert 'Client Only' in titles       # CLIENTS
    assert 'Emp Only' not in titles      # EMPLOYEES
    print(f"   [PASS] Client sees: {titles}")

    print("\nVerification Complete. All tests passed!")


if __name__ == "__main__":
    try:
        # Wrap in transaction to rollback changes
        with transaction.atomic():
            test_announcements()
            raise Exception("Rolling back test data (Success)")
    except Exception as e:
        if str(e) == "Rolling back test data (Success)":
            print("\nTest finished successfully (Database rolled back).")
        else:
            raise e
