from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.contrib.contenttypes.models import ContentType
from apps.leaves.models import LeaveRequest

User = get_user_model()

def grant_perms():
    content_type = ContentType.objects.get_for_model(LeaveRequest)
    
    # Permissions to grant to all users
    codenames = ['request_leave', 'view_own_leave']
    perms = []
    for codename in codenames:
        try:
            perm = Permission.objects.get(codename=codename, content_type=content_type)
            perms.append(perm)
        except Permission.DoesNotExist:
            print(f"Permission {codename} not found!")

    if not perms:
        print("No permissions found to grant.")
        return

    users = User.objects.all()
    count = 0
    for user in users:
        # Grant permissions
        # Note: If you have groups, it's better to add to a group. 
        # But for direct fix:
        for perm in perms:
            user.user_permissions.add(perm)
        user.save()
        count += 1
    
    print(f"Granted {codenames} to {count} users.")

if __name__ == '__main__':
    grant_perms()
