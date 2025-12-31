from django.conf import settings
from apps.core.services.pdf_service import generate_pdf
import os

def get_estimate_pdf_path(estimate):
    filename = f"{estimate.estimate_number}.pdf"
    return os.path.join(settings.MEDIA_ROOT, 'estimates', filename)

def generate_estimate_pdf(estimate):
    output_path = get_estimate_pdf_path(estimate)
    
    # Estimates might change until approved? 
    # If Approved, treat as immutable?
    if estimate.status == 'APPROVED' and os.path.exists(output_path):
        return output_path
        
    context = {'estimate': estimate}
    generate_pdf('pdfs/estimate.html', context, output_path)
    
    return output_path
