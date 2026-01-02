import os
import django
from django.utils.text import slugify

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "hr_portal.settings")
django.setup()

from django.contrib.auth import get_user_model
from apps.core.models import Role

def populate_employees():
    User = get_user_model()
    roles = Role.objects.all().order_by('name')
    
    print(f"{'Role':<30} | {'Email':<40} | {'Password':<15} | {'Status'}")
    print("-" * 100)

    for role in roles:
        # Create a unique email based on the role name
        slug = slugify(role.name).replace('-', '_')
        email = f"{slug}@hrportal.com"
        password = "password123"
        
        user, created = User.objects.get_or_create(
            email=email,
            defaults={
                'username': email,
                'first_name': f"Test",
                'last_name': role.name,
                'is_active': True,
                'is_staff': True # Assuming they are employees
            }
        )
        
        if created:
            user.set_password(password)
            user.save()
            status = "Created"
        else:
            status = "Exists"
            
        # Assign role if not already assigned
        if not user.roles.filter(id=role.id).exists():
            user.roles.add(role)
            status += " & Role Assigned"
        
        print(f"{role.name:<30} | {email:<40} | {password:<15} | {status}")

if __name__ == "__main__":
    populate_employees()
