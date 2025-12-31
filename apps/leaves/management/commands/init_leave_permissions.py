from django.core.management.base import BaseCommand
from apps.core.models import Permission, Role

class Command(BaseCommand):
    help = 'Initialize leave permissions'

    def handle(self, *args, **options):
        permissions = [
            # codename, description
            ('leaves.request_leave', 'Can request leave'),
            ('leaves.view_own_leave', 'Can view own leave requests'),
            ('leaves.view_team_leave', 'Can view team leave requests'),
            ('leaves.approve_leave', 'Can approve/reject leave requests'),
            ('leaves.manage_types', 'Can manage leave types (Admin)'),
        ]

        for codename, description in permissions:
            Permission.objects.get_or_create(
                codename=codename,
                defaults={
                    'module': 'Leaves',
                    'description': description
                }
            )
            self.stdout.write(self.style.SUCCESS(f'Verified permission: {codename}'))

        # Assign permissions to Roles
        hr_executive, _ = Role.objects.get_or_create(name='HR Executive')
        hr_manager, _ = Role.objects.get_or_create(name='HR Manager')
        supervisor, _ = Role.objects.get_or_create(name='Supervisor')
        employee, _ = Role.objects.get_or_create(name='Employee')

        # HR Executive & Manager: Can manage everything usually, or at least approve
        leave_perms = Permission.objects.filter(module='Leaves')
        
        for perm in leave_perms:
            hr_executive.permissions.add(perm)
            hr_manager.permissions.add(perm)
        
        self.stdout.write(self.style.SUCCESS('Assigned all Leave permissions to HR Executive and HR Manager'))

        # Supervisor: Can view team and approve
        try:
            p_view_team = Permission.objects.get(codename='leaves.view_team_leave')
            p_approve = Permission.objects.get(codename='leaves.approve_leave')
            supervisor.permissions.add(p_view_team, p_approve)
            self.stdout.write(self.style.SUCCESS('Assigned view_team and approve to Supervisor'))
        except Permission.DoesNotExist:
            self.stdout.write(self.style.ERROR('Could not assign Supervisor permissions - check codenames'))

        # Employee: Can request and view own
        try:
            p_request = Permission.objects.get(codename='leaves.request_leave')
            p_view_own = Permission.objects.get(codename='leaves.view_own_leave')
            employee.permissions.add(p_request, p_view_own)
            self.stdout.write(self.style.SUCCESS('Assigned request and view_own to Employee'))
        except Permission.DoesNotExist:
            self.stdout.write(self.style.ERROR('Could not assign Employee permissions'))
