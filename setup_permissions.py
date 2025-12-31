import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hr_portal.settings')
django.setup()

from apps.core.models import Permission

PERMISSIONS = [
    # Clients
    {'codename': 'client.view', 'module': 'Clients', 'description': 'View client details (assigned only unless view_all)'},
    {'codename': 'client.view_all', 'module': 'Clients', 'description': 'View all clients'},
    {'codename': 'client.create', 'module': 'Clients', 'description': 'Create new clients'},
    {'codename': 'client.update', 'module': 'Clients', 'description': 'Update client details'},
    {'codename': 'client.archive', 'module': 'Clients', 'description': 'Archive clients'},
    {'codename': 'client.assign_user', 'module': 'Clients', 'description': 'Assign users to clients'},
    
    # Teams
    # Project Requests
    {'codename': 'project_request.submit', 'module': 'ProjectRequests', 'description': 'Submit project requests'},
    {'codename': 'project_request.review', 'module': 'ProjectRequests', 'description': 'Review project requests'},

    # Chat
    {'codename': 'chat.send', 'module': 'Chat', 'description': 'Send chat messages'},
    {'codename': 'chat.view', 'module': 'Chat', 'description': 'View chat messages'},
]

def setup_permissions():
    print("Setting up permissions...")
    for perm in PERMISSIONS:
        obj, created = Permission.objects.get_or_create(
            codename=perm['codename'],
            defaults={'module': perm['module'], 'description': perm['description']}
        )
        if created:
            print(f"Created permission: {perm['codename']}")
    
    # Setup Client Role
    from apps.core.models import Role
    client_role, _ = Role.objects.get_or_create(name="Client", defaults={'description': 'External Client User'})
    
    client_perms = [
        'client.view', 
        'client.update', 
        'project_request.submit', 
        'chat.send', 
        'chat.view',
        'invoice.view',
        'estimate.view',
        'project.view',
    ]
    
    for codename in client_perms:
        try:
            perm = Permission.objects.get(codename=codename)
            client_role.permissions.add(perm)
        except Permission.DoesNotExist:
            print(f"Warning: Permission {codename} not found")
    
    print("Client role updated.")


if __name__ == '__main__':
    setup_permissions()
