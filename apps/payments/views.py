from django.views.generic import TemplateView, ListView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect, get_object_or_404
from django.contrib import messages
from apps.payments.services import PaymentService
from apps.invoices.services import InvoiceService
from apps.invoices.models import Invoice
from apps.payments.models import Payment

class PaymentListView(LoginRequiredMixin, ListView):
    template_name = "payments/payment_list.html"
    context_object_name = "payments"

    def get_queryset(self):
        # Admin/Staff view of all payments
        # Check permission? 'payment.view' or similar.
        # For MVP, assume staff can view all, or use service
        # Service doesn't have 'get_all_payments' yet, only check explicit PaymentService or model.
        # Let's filter by visible invoices?
        # A simpler approach: PaymentService.get_visible_payments(user) - not implemented yet.
        # Fallback to model filtering based on Invoice visibility
        visible_invoices = InvoiceService.get_visible_invoices(self.request.user)
        return Payment.objects.filter(invoice__in=visible_invoices).order_by('-received_at')

class PaymentCreateView(LoginRequiredMixin, TemplateView):
    template_name = "payments/payment_form.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        invoice_id = self.kwargs['invoice_id']
        try:
             invoice = InvoiceService.get_visible_invoices(self.request.user).get(pk=invoice_id)
        except Invoice.DoesNotExist:
             invoice = None
        
        context['invoice'] = invoice
        return context

    def post(self, request, invoice_id):
        from decimal import Decimal
        try:
             amount = Decimal(request.POST.get('amount'))
        except:
             messages.error(request, "Invalid amount.")
             return self.get(request, invoice_id=invoice_id)
             
        method = request.POST.get('method')
        
        try:
            PaymentService.record_payment(request.user, invoice_id, amount, method)
            messages.success(request, "Payment recorded successfully.")
            return redirect('invoices:detail', pk=invoice_id)
        except Exception as e:
            messages.error(request, str(e))
            return self.get(request, invoice_id=invoice_id)
