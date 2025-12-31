from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.utils import timezone
from apps.payments.models import Payment
from apps.invoices.models import Invoice
from apps.clients.models import ClientMember
from apps.audit.models import AuditLog

class PaymentService:
    @staticmethod
    def _check_permission(user, permission_codename):
         if not user.has_perm(permission_codename):
            raise PermissionDenied(f"User missing permission: {permission_codename}")

    @staticmethod
    def _check_client_access(user, client):
         if not ClientMember.objects.filter(client=client, user=user).exists():
             if not user.is_superuser:
                 raise PermissionDenied("User does not have access to this client.")

    @classmethod
    def record_payment(cls, user, invoice_id, amount, method='manual'):
        cls._check_permission(user, 'payment.record')
        invoice = Invoice.objects.get(pk=invoice_id)
        cls._check_client_access(user, invoice.client)
        
        if invoice.status == Invoice.Status.DRAFT:
             raise ValidationError("Cannot record payment for Draft invoice.")
        if invoice.status == Invoice.Status.VOID:
             raise ValidationError("Cannot record payment for Void invoice.")

        # STRICT: Payments are append-only.
        
        with transaction.atomic():
            payment = Payment.objects.create(
                client=invoice.client,
                invoice=invoice,
                amount=amount,
                method=method,
                received_at=timezone.now(),
                recorded_by=user
            )
            
            # Update Invoice Balance
            invoice.balance_due -= amount
            
            # Determine Status
            if invoice.balance_due <= 0:
                invoice.status = Invoice.Status.PAID
                # If negative, it's overpayment. "Overpayment must be allowed and tracked"
                # balance_due will be negative, which tracks it.
            else:
                 invoice.status = Invoice.Status.PARTIALLY_PAID
            
            invoice.save()
            
            AuditLog.objects.create(
                actor=user, action='RECORD_PAYMENT', target_model='Payment', target_id=str(payment.pk), changes=f"Recorded payment of {amount} for Invoice {invoice.invoice_number}"
            )
            return payment

    @classmethod
    def get_invoice_payments(cls, user, invoice_id):
        cls._check_permission(user, 'payment.view')
        invoice = Invoice.objects.get(pk=invoice_id)
        cls._check_client_access(user, invoice.client)
        return invoice.payments.all()
