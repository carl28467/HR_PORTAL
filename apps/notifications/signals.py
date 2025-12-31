from django.db.models.signals import post_save
from django.dispatch import receiver
from apps.projects.models import Project, Task
from apps.estimates.models import Estimate
from apps.invoices.models import Invoice
from apps.payments.models import Payment
from apps.notifications.models import Notification
from django.contrib.auth import get_user_model
from apps.core.services.email_service import send_notification_email

User = get_user_model()

# --- Helpers ---


# --- Helpers ---

def create_notification(recipient, title, message, type='INFO', link=None):
    """
    Helper to create a notification safely.
    Does NOT mutate any business state, only appends to Notification log.
    """
    if not recipient:
        return
    
    Notification.objects.create(
        recipient=recipient,
        title=title,
        message=message,
        notification_type=type,
        link=link
    )

def create_broadcast_notification(recipients, title, message, type='INFO', link=None):
    """
    Helper to efficiently create notifications for multiple recipients.
    """
    notifications = [
        Notification(
            recipient=user,
            title=title,
            message=message,
            notification_type=type,
            link=link
        )
        for user in recipients
    ]
    Notification.objects.bulk_create(notifications)

# --- Signals ---

@receiver(post_save, sender=Project)
def notify_project_event(sender, instance, created, **kwargs):
    """
    Notify when a project is created or archived.
    """
    if created:
        if instance.created_by:
            create_notification(
                recipient=instance.created_by,
                title=f"New Project: {instance.name}",
                message=f"Project '{instance.name}' has been created.",
                type='INFO'
            )
            send_notification_email(
                subject=f"New Project: {instance.name}",
                template_name='emails/project_created.html',
                context={'project': instance, 'recipient': instance.created_by},
                recipient_list=[instance.created_by.email]
            )
    else:
        if instance.status == 'ARCHIVED':
             if instance.created_by:
                create_notification(
                    recipient=instance.created_by,
                    title=f"Project Archived: {instance.name}",
                    message=f"Project '{instance.name}' has been archived.",
                    type='INFO'
                )
                # Optional: Send email for archiving? Not strictly required by prompt but good.
                # skipping to keep it minimal as per "Required Emails" list.

@receiver(post_save, sender=Task)
def notify_task_event(sender, instance, created, **kwargs):
    """
    Notify when a task is assigned or status changes.
    """
    if created and instance.assigned_to:
        create_notification(
            recipient=instance.assigned_to,
            title=f"New Task Assigned: {instance.title}",
            message=f"You have been assigned to task '{instance.title}' in project '{instance.project.name}'.",
            type='INFO',
            link=f"/projects/tasks/{instance.id}/" # Assuming URL structure or use reverse in future
        )
        send_notification_email(
            subject=f"New Task Assigned: {instance.title}",
            template_name='emails/task_assigned.html',
            context={'task': instance, 'recipient': instance.assigned_to},
            recipient_list=[instance.assigned_to.email]
        )
    elif not created:
        pass

@receiver(post_save, sender=Estimate)
def notify_estimate_event(sender, instance, created, **kwargs):
    if instance.status == 'APPROVED':
         recipient = instance.project.created_by if instance.project else None
         if recipient:
             create_notification(
                recipient=recipient,
                title=f"Estimate Approved: {instance.estimate_number}",
                message=f"Estimate {instance.estimate_number} for project '{instance.project.name}' has been approved.",
                type='INFO'
             )
         if recipient:
             send_notification_email(
                subject=f"Estimate Approved: {instance.estimate_number}",
                template_name='emails/estimate_approved.html',
                context={'estimate': instance, 'recipient': recipient},
                recipient_list=[recipient.email]
             )

@receiver(post_save, sender=Invoice)
def notify_invoice_event(sender, instance, created, **kwargs):
    if instance.status == 'ISSUED':
         recipient = instance.project.created_by if instance.project else None
         
         # Only notify if we successfully identified a recipient
         if recipient:
             create_notification(
                recipient=recipient,
                title=f"Invoice Issued: {instance.invoice_number}",
                message=f"Invoice {instance.invoice_number} for amount {instance.total} has been issued.",
                type='INFO'
             )
         # Prompt says: "Invoice issued (to client)".
         # My earlier code notified the manager. I should notify both or just client?
         # "Invoice issued (to client)" in requirements.
         # Client usually doesn't have a user account in this system directly linked as "recipient" foreign key for Notification model often.
         # But the email should go to client contact email.
         # Assuming Client model has email.
         
         if instance.project and instance.project.client.contact_email:
             send_notification_email(
                subject=f"Invoice Issued: {instance.invoice_number}",
                template_name='emails/invoice_issued.html',
                context={'invoice': instance, 'recipient': instance.project.client}, # Client object acts as recipient for template
                recipient_list=[instance.project.client.contact_email]
             )

@receiver(post_save, sender=Payment)
def notify_payment_event(sender, instance, created, **kwargs):
    if created:
        invoice = instance.invoice
        # Fix: Safely access project and its created_by
        recipient = None
        if invoice and invoice.project:
            recipient = invoice.project.created_by
            
        if recipient:
            create_notification(
                recipient=recipient,
                title="Payment Recorded",
                message=f"Payment of {instance.amount} recorded for Invoice {invoice.invoice_number}.",
                type='INFO'
            )
        
        # Email to client: "Payment received (to client)"
        if invoice.project and invoice.project.client.contact_email:
             send_notification_email(
                subject="Payment Received",
                template_name='emails/payment_recorded.html',
                context={'payment': instance, 'recipient': invoice.project.client},
                recipient_list=[invoice.project.client.contact_email]
             )
from apps.leaves.models import LeaveRequest

@receiver(post_save, sender=LeaveRequest)
def notify_leave_event(sender, instance, created, **kwargs):
    """
    Notify approvers for new requests.
    Notify employee for status changes.
    """
    if created:
        # 1. Notify Approver(s)
        # We need to determine approver.
        # Logic mirrors LeaveService.get_pending_leaves_for_approver but inverted.
        # Primary approver is Supervisor.
        try:
            supervisor = instance.employee.reports_to
            if supervisor:
                create_notification(
                    recipient=supervisor,
                    title=f"New Leave Request: {instance.employee.get_full_name()}",
                    message=f"{instance.employee.get_full_name()} requested {instance.leave_type.name} from {instance.start_date} to {instance.end_date}.",
                    type='INFO'
                )
                # TODO: Email if required
        except Exception:
            pass # No supervisor or profile
            
    else:
        # Status change
        if instance.status in ['APPROVED', 'REJECTED']:
            create_notification(
                recipient=instance.employee,
                title=f"Leave Request {instance.get_status_display()}",
                message=f"Your leave request for {instance.start_date} has been {instance.get_status_display().lower()}.",
                type='INFO' if instance.status == 'APPROVED' else 'ALERT'
            )
            # TODO: Email if required

# --- Article Notifications ---
from apps.knowledge_base.models import KnowledgeArticle
from apps.help_articles.models import HelpArticle
from django.db.models.signals import pre_save
from django.urls import reverse

@receiver(pre_save, sender=KnowledgeArticle)
@receiver(pre_save, sender=HelpArticle)
def store_original_status(sender, instance, **kwargs):
    """Store the original status implementation to check for changes"""
    if instance.pk:
        try:
            instance._original_status = sender.objects.get(pk=instance.pk).status
        except sender.DoesNotExist:
            instance._original_status = None
    else:
        instance._original_status = None

@receiver(post_save, sender=KnowledgeArticle)
def notify_knowledge_article_published(sender, instance, created, **kwargs):
    if instance.status == 'PUBLISHED':
        # Check if it was just published (created as published OR changed to published)
        was_published = getattr(instance, '_original_status', None) == 'PUBLISHED'
        
        if not was_published:
            recipients = User.objects.filter(is_active=True)
            link = reverse('knowledge_base:article_detail', args=[instance.pk])
            create_broadcast_notification(
                recipients=recipients,
                title=f"New Knowledge Article: {instance.title}",
                message=f"A new knowledge base article '{instance.title}' has been published.",
                type='INFO',
                link=link
            )

@receiver(post_save, sender=HelpArticle)
def notify_help_article_published(sender, instance, created, **kwargs):
    if instance.status == 'PUBLISHED':
        # Check if it was just published
        was_published = getattr(instance, '_original_status', None) == 'PUBLISHED'
        
        if not was_published and instance.audience == 'ALL_EMPLOYEES':
            recipients = User.objects.filter(is_active=True)
            link = reverse('help_articles:article_detail', args=[instance.pk])
            create_broadcast_notification(
                recipients=recipients,
                title=f"New Help Article: {instance.title}",
                message=f"A new help article '{instance.title}' has been published.",
                type='INFO',
                link=link
            )
