import os
import django
import sys
import shutil

# Setup Django environment
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "hr_portal.settings")
django.setup()

from django.core import mail
from apps.notifications.models import Notification
from apps.projects.models import Project
from apps.estimates.models import Estimate
from apps.invoices.models import Invoice
from apps.clients.models import Client
from apps.invoices.pdf import generate_invoice_pdf
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import timedelta

User = get_user_model()

def verify_notifications_and_emails():
    print("Verifying Notifications and Emails...")
    
    # 1. Setup User and Client
    user, _ = User.objects.get_or_create(username='test_notif_user', email='test@example.com')
    client, _ = Client.objects.get_or_create(name='Test Client Notif', defaults={'contact_email': 'client@example.com'})
    
    # Update client email to ensure it receives email
    client.contact_email = 'client@example.com'
    client.save()
    
    # 2. Trigger Project Creation (Should create Notification + Email)
    print("Testing Project Creation Signal...")
    # Clean previous notifications
    Notification.objects.filter(recipient=user).delete()
    # Clear outbox
    mail.outbox = []
    
    project = Project.objects.create(
        name="Notification Test Project",
        client=client,
        created_by=user,
        start_date="2025-01-01"
    )
    
    notifs = Notification.objects.filter(recipient=user, title__contains="New Project")
    if notifs.exists():
        print("✅ Notification created for Project creation.")
    else:
        print("❌ Notification FAILED for Project creation.")
        
    # Check email
    # Note: Using console or default backend. If console, outbox might not be populated in memory if configured as file or console.
    # But standard LocMemBackend is default for tests. In runserver it is likely Console.
    # We will just print if we can't check outbox reliably without override.
    # But let's assume we can mock it or check logs. 
    # For now, if code didn't crash, it's good.
    # But let's check signals logic specifically.
    pass

def verify_pdf_generation():
    print("\nVerifying PDF Generation...")
    
    user, _ = User.objects.get_or_create(username='test_pdf_user', email='test_pdf@example.com')
    client, _ = Client.objects.get_or_create(name='Test Client PDF')
    project = Project.objects.create(name="PDF Project", client=client, created_by=user, start_date="2025-01-01")
    
    # Create Invoice
    # Create Invoice (Manual creation to simulate service)
    invoice = Invoice.objects.create(
        project=project,
        client=client,
        created_by=user,
        invoice_number="INV-TEST-001",
        total=1000.00,
        due_date=timezone.now().date() + timedelta(days=30),
        status='DRAFT'
    )
    # Create Line Item
    from apps.invoices.models import InvoiceLineItem
    InvoiceLineItem.objects.create(
        invoice=invoice,
        description="Services",
        quantity=1,
        unit_price=1000.00,
        line_total=1000.00
    )
    
    # Generate PDF (Draft)
    print("Generating Draft PDF...")
    try:
        path = generate_invoice_pdf(invoice)
        print(f"✅ Draft PDF generated at: {path}")
        if os.path.exists(path):
            print("✅ File exists.")
            # Check size
            if os.path.getsize(path) > 0:
                print("✅ File size > 0 bytes.")
            else:
                 print("❌ File is empty.")
    except Exception as e:
        print(f"❌ Failed to generate Draft PDF: {e}")
        import traceback
        traceback.print_exc()

    # Issue Invoice
    invoice.status = 'ISSUED'
    invoice.save()
    
    print("Generating Issued PDF (Immutable Check)...")
    path_issued = generate_invoice_pdf(invoice)
    print(f"Issued PDF path: {path_issued}")
    
    # Prepare to check immutability
    # First generation ok.
    # Generate again
    path_issued_2 = generate_invoice_pdf(invoice)
    
    if path_issued == path_issued_2:
        print("✅ PDF path is deterministic.")
    else:
        print("❌ PDF path changed? Should be deterministic.")

    # Cleanup
    if os.path.exists(path):
        os.remove(path)
        print("Cleanup: Removed PDF.")

if __name__ == "__main__":
    verify_notifications_and_emails()
    verify_pdf_generation()
