from django.core.management.base import BaseCommand
from apps.core.models import Role, Permission

class Command(BaseCommand):
    help = 'Update leave permissions for all internal roles'

    def handle(self, *args, **options):
        # 1. Get the permissions we want to grant
        try:
            perm_view_own = Permission.objects.get(codename='leaves.view_own_leave')
            perm_request = Permission.objects.get(codename='leaves.request_leave')
        except Permission.DoesNotExist as e:
            self.stdout.write(self.style.ERROR(f"Permission not found: {e}"))
            return

        # 2. Get all roles
        roles = Role.objects.all()
        
        updated_count = 0
        skipped_count = 0

        for role in roles:
            # 3. Filter for internal roles (Exclude Client)
            if role.name in ['Client']: 
                self.stdout.write(f"Skipping external role: {role.name}")
                skipped_count += 1
                continue

            # 4. Grant permissions
            role.permissions.add(perm_view_own, perm_request)
            self.stdout.write(self.style.SUCCESS(f"Granted leave permissions to: {role.name}"))
            updated_count += 1

        self.stdout.write(self.style.SUCCESS(f"\nDone! Updated {updated_count} roles. Skipped {skipped_count} roles."))
