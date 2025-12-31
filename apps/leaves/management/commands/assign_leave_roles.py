from django.core.management.base import BaseCommand
from apps.core.models import Role, Permission

class Command(BaseCommand):
    help = 'Assign Leave permissions to Roles'

    def handle(self, *args, **options):
        # 1. Get Permissions
        try:
            p_request = Permission.objects.get(codename='leave.request')
            p_view_own = Permission.objects.get(codename='leave.view_own')
            p_view_team = Permission.objects.get(codename='leave.view_team')
            p_approve = Permission.objects.get(codename='leave.approve')
            p_manage = Permission.objects.get(codename='leave.manage_types')
        except Permission.DoesNotExist:
            self.stdout.write(self.style.ERROR("Permissions not found! Run 'init_leave_permissions' first."))
            return

        # 2. Assign to Roles
        
        # Admin / SuperUser Role
        # Assuming there is a role named 'Admin' or similar. 
        # If not, we'll try to find common names or create if needed? 
        # Better to query existing roles safely.
        
        admin_role = Role.objects.filter(name__iexact='Admin').first()
        if admin_role:
            admin_role.permissions.add(p_request, p_view_own, p_view_team, p_approve, p_manage)
            self.stdout.write(self.style.SUCCESS(f"Assigned ALL leave perms to {admin_role.name}"))

        # Employee Role
        employee_role = Role.objects.filter(name__iexact='Employee').first()
        if employee_role:
            employee_role.permissions.add(p_request, p_view_own)
            self.stdout.write(self.style.SUCCESS(f"Assigned basic leave perms to {employee_role.name}"))

        # HR Manager / Manager
        manager_role = Role.objects.filter(name__in=['HR Manager', 'Manager', 'Supervisor']).first()
        if manager_role:
            manager_role.permissions.add(p_request, p_view_own, p_view_team, p_approve)
            self.stdout.write(self.style.SUCCESS(f"Assigned approval perms to {manager_role.name}"))
            
        self.stdout.write(self.style.SUCCESS("Done."))
