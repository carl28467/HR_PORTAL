from django.db import models
from django.conf import settings
from apps.core.models_base import TimeStampedModel
from apps.clients.models import Client
from apps.invoices.models import Invoice

class Payment(TimeStampedModel):
    client = models.ForeignKey(Client, on_delete=models.PROTECT, related_name='payments')
    invoice = models.ForeignKey(Invoice, on_delete=models.PROTECT, related_name='payments')
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    method = models.CharField(max_length=50, help_text="Payment method (e.g. Stripe, Manual, Bank Transfer)")
    received_at = models.DateTimeField()
    recorded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='recorded_payments')

    def __str__(self):
        return f"{self.amount} - {self.invoice.invoice_number}"
