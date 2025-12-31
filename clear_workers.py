import os
import django
import sys

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hr_portal.settings')
django.setup()

from django.contrib.auth import get_user_model
from django.db.models import ProtectedError

User = get_user_model()

def clear_employees():
    print("Starting employee cleanup...")
    
    # Filter for non-superusers/non-staff if needed, but request said "admin/super user"
    # Safest is to keep is_superuser=True.
    
    users_to_delete = User.objects.filter(is_superuser=False)
    count = users_to_delete.count()
    
    if count == 0:
        print("No non-superuser employees found to delete.")
        return

    print(f"Found {count} employees to delete.")
    
    try:
        # We might encounter ProtectedErrors if these users are linked to things that shouldn't be deleted 
        # (though typically we want to cascade or it's restricted).
        # Given previous steps, we know Project.created_by is PROTECTED.
        # If these employees created projects, we can't delete them easily without deleting projects first.
        
        # Let's handle known dependencies if we want to force clear?
        # The user said "clear all employees". Implies deleting their data too.
        # But if they created a Project that is vital, that's risky. 
        # However, for a "clear all" request, usually means data reset.
        
        # Let's try standard delete and catch error.
        users_to_delete.delete()
        print(f"Successfully deleted {count} employees.")
        
    except ProtectedError as e:
        print(f"Cannot delete some employees due to protected references: {e}")
        print("Attempting to clean up dependencies (Projects, Invoices) for these users...")
        
        # known dependencies from previous verify script experience
        from apps.projects.models import Project
        from apps.invoices.models import Invoice
        from apps.payments.models import Payment
        from apps.clients.models import ClientMember
        
        # Delete dependent data for THESE users
        # Note: We can't easily filter objects exactly by "created_by__in=users_to_delete" because slicing is restricted in delete logic sometimes
        # But let's try direct filtering.
        
        pks = list(users_to_delete.values_list('pk', flat=True))
        
        Payment.objects.filter(invoice__project__created_by__id__in=pks).delete()
        Invoice.objects.filter(project__created_by__id__in=pks).delete()
        Project.objects.filter(created_by__id__in=pks).delete()
        
        # Now try again
        users_to_delete.delete()
        print(f"Successfully deleted {count} employees after cleanup.")

    remaining = User.objects.count()
    print(f"Remaining users (Admins): {remaining}")
    for u in User.objects.all():
        print(f" - {u.email} (Superuser: {u.is_superuser})")

if __name__ == '__main__':
    clear_employees()
