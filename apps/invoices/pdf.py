from django.conf import settings
from apps.core.services.pdf_service import generate_pdf
import os

def get_invoice_pdf_path(invoice):
    """
    Returns the absolute path where the PDF is (or will be) stored.
    Deterministic based on invoice attributes to ensure stability.
    """
    # Create a deterministic filename
    filename = f"{invoice.invoice_number}.pdf"
    # Setup path: media/invoices/
    return os.path.join(settings.MEDIA_ROOT, 'invoices', filename)

def generate_invoice_pdf(invoice):
    """
    Generates PDF for the invoice.
    If already exists and invoice is issued (immutable), returns existing.
    Otherwise regenerates.
    """
    output_path = get_invoice_pdf_path(invoice)
    
    # If invoice is ISSUED, and file exists, return it (Verification of immutability)
    # Check if we should regenerate: Only if NOT issued or file missing
    if invoice.status == 'ISSUED' and os.path.exists(output_path):
        return output_path
        
    # Generate
    context = {'invoice': invoice}
    generate_pdf('pdfs/invoice.html', context, output_path)
    
    return output_path
