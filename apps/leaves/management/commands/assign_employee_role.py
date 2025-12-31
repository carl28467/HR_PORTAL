from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from apps.core.models import Role

class Command(BaseCommand):
    help = "Assign 'Employee' role to all internal staff/employees who lack it"

    def handle(self, *args, **options):
        User = get_user_model()
        employee_role, _ = Role.objects.get_or_create(name='Employee')
        
        count = 0
        # Iterate all users
        for user in User.objects.all():
            # Skip Clients
            if user.roles.filter(name='Client').exists():
                continue
                
            # Skip Superusers (optional, but they usually have all perms anyway)
            # Actually, sometimes superusers want to test as employees, so let's skip ONLY if they are ONLY superusers?
            # Safe bet: assign to everyone who is not a client.
            
            if not user.roles.filter(name='Employee').exists():
                user.roles.add(employee_role)
                self.stdout.write(f"Assigned 'Employee' role to {user.email}")
                count += 1

        self.stdout.write(self.style.SUCCESS(f"Assigned Employee role to {count} users."))
