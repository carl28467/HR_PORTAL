from django.views.generic import ListView, DetailView, View
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect, get_object_or_404
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from apps.invoices.services import InvoiceService
from apps.payments.services import PaymentService # For history

class InvoiceListView(LoginRequiredMixin, ListView):
    template_name = "invoices/invoice_list.html"
    context_object_name = "invoices"

    def get_queryset(self):
        return InvoiceService.get_visible_invoices(self.request.user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['can_create'] = self.request.user.has_perm('invoice.create') 
        # Creation is via converting Estimate usually? 
        # Prompt said "Convert to invoice (action button)".
        # Also "Record payment form".
        # Creating Invoice directly? Prompt: "Estimates... Convert to invoice".
        # Doesn't explicitly say "Create Invoice manually". But usually needed.
        # I'll leave 'can_create' flag but main flow is convert.
        return context

class InvoiceDetailView(LoginRequiredMixin, DetailView):
    template_name = "invoices/invoice_detail.html"
    context_object_name = "invoice"

    def get_object(self):
        qs = InvoiceService.get_visible_invoices(self.request.user)
        try:
             return qs.get(pk=self.kwargs['pk'])
        except Exception:
             raise PermissionDenied("Invoice not found or access denied.")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Flags
        context['can_issue'] = self.request.user.has_perm('invoice.issue')
        context['can_void'] = self.request.user.has_perm('invoice.void')
        context['can_record_payment'] = self.request.user.has_perm('payment.record')
        
        # Payment History
        try:
            context['payments'] = PaymentService.get_invoice_payments(self.request.user, self.object.pk)
        except:
            context['payments'] = []
            
        return context

class InvoiceIssueView(LoginRequiredMixin, View):
    def post(self, request, pk):
        try:
            invoice = InvoiceService.issue_invoice(request.user, pk)
            messages.success(request, f"Invoice {invoice.invoice_number} issued.")
        except Exception as e:
            messages.error(request, str(e))
        return redirect('invoices:detail', pk=pk)

class InvoiceVoidView(LoginRequiredMixin, View):
    def post(self, request, pk):
        try:
            invoice = InvoiceService.void_invoice(request.user, pk)
            messages.warning(request, f"Invoice {invoice.invoice_number} voided.")
        except Exception as e:
            messages.error(request, str(e))
        return redirect('invoices:detail', pk=pk)

class InvoicePDFView(LoginRequiredMixin, View):
    def get(self, request, pk):
        qs = InvoiceService.get_visible_invoices(request.user)
        try:
             invoice = qs.get(pk=pk)
             from apps.invoices.pdf import generate_invoice_pdf
             pdf_path = generate_invoice_pdf(invoice)
             
             from django.http import FileResponse
             return FileResponse(open(pdf_path, 'rb'), content_type='application/pdf')
        except Exception as e:
             raise PermissionDenied("Invoice not found or access denied.")
