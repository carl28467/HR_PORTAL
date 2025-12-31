
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hr_portal.settings')
django.setup()

from apps.core.models import Role, Permission

def fix_perms():
    print("Fixing Chat Permissions...")
    try:
        dev_role = Role.objects.get(name='Developer')
        perm, _ = Permission.objects.get_or_create(
            codename='chat.view',
            defaults={'name': 'View Chat', 'module': 'chat'}
        )
        if not dev_role.permissions.filter(pk=perm.pk).exists():
            dev_role.permissions.add(perm)
            print("Added 'chat.view' to Developer role.")
        else:
            print("'chat.view' already exists for Developer role.")
            
        # Also ensure chat.send is there for good measure
        perm_send, _ = Permission.objects.get_or_create(
            codename='chat.send',
            defaults={'name': 'Send Chat', 'module': 'chat'}
        )
        if not dev_role.permissions.filter(pk=perm_send.pk).exists():
            dev_role.permissions.add(perm_send)
            print("Added 'chat.send' to Developer role.")

        print(f"Developer Perms: {list(dev_role.permissions.values_list('codename', flat=True))}")
        
    except Role.DoesNotExist:
        print("Role 'Developer' not found.")

if __name__ == "__main__":
    fix_perms()
