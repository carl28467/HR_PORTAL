from django.template.loader import render_to_string
from django.conf import settings
import os
from xhtml2pdf import pisa
from io import BytesIO

class PDFService:
    @staticmethod
    def generate_pdf(template_name, context, output_path=None):
        """
        Generate PDF from template using xhtml2pdf.
        If output_path is provided, save to file.
        Returns bytes.
        """
        html_string = render_to_string(template_name, context)
        
        result = BytesIO()
        pdf = pisa.pisaDocument(BytesIO(html_string.encode("utf-8")), result)
        
        if pdf.err:
            raise Exception("PDF Generation Error")
            
        pdf_bytes = result.getvalue()
        
        if output_path:
            # Ensure directory exists
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            with open(output_path, 'wb') as f:
                f.write(pdf_bytes)
                
        return pdf_bytes

def generate_pdf(template_name, context, output_path=None):
    return PDFService.generate_pdf(template_name, context, output_path)
