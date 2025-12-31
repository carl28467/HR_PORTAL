from django.contrib.auth.signals import user_logged_in, user_logged_out
from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from django.apps import apps
from .models import AuditLog
import json
from django.core.serializers.json import DjangoJSONEncoder

from .middleware import get_current_user

def audit_post_save(sender, instance, created, **kwargs):
    if sender._meta.app_label == 'audit': return
    
    actor = get_current_user()
    action = 'CREATE' if created else 'UPDATE'
    
    AuditLog.objects.create(
        actor=actor,
        action=action,
        target_model=sender.__name__,
        target_id=str(instance.pk),
        changes=serializers_dump(instance)
    )

def audit_post_delete(sender, instance, **kwargs):
    if sender._meta.app_label == 'audit': return
    
    actor = get_current_user()
    
    AuditLog.objects.create(
        actor=actor,
        action='DELETE',
        target_model=sender.__name__,
        target_id=str(instance.pk),
        changes=serializers_dump(instance)
    )

@receiver(user_logged_in)
def log_user_login(sender, request, user, **kwargs):
    ip = request.META.get('REMOTE_ADDR')
    AuditLog.objects.create(
        actor=user,
        action='LOGIN',
        ip_address=ip
    )

@receiver(user_logged_out)
def log_user_logout(sender, request, user, **kwargs):
    ip = request.META.get('REMOTE_ADDR')
    AuditLog.objects.create(
        actor=user,
        action='LOGOUT',
        ip_address=ip
    )

def audit_post_save(sender, instance, created, **kwargs):
    if sender._meta.app_label == 'audit': return
    
    action = 'CREATE' if created else 'UPDATE'
    # We need a way to get the actor.
    # Since signals are decoupled from Request, robust auditing usually requires a Middleware approach
    # or overriding save() in a Service Layer where the user is known.
    # However, strict requirement says "Audit logs cannot be skipped".
    # We will log the event even if actor is System/Unknown to ensure DATA integrity is tracked.
    
    changes = {}
    if not created:
        # TODO: Calculate field diffs
        pass

    AuditLog.objects.create(
        actor=None, # System or unknown
        action=action,
        target_model=sender.__name__,
        target_id=str(instance.pk),
        changes=serializers_dump(instance)
    )

def audit_post_delete(sender, instance, **kwargs):
    if sender._meta.app_label == 'audit': return
    
    AuditLog.objects.create(
        actor=None, 
        action='DELETE',
        target_model=sender.__name__,
        target_id=str(instance.pk),
        changes=serializers_dump(instance)
    )

def serializers_dump(instance):
    try:
        data = {}
        for field in instance._meta.fields:
            if field.name == 'password': continue
            try:
                val = getattr(instance, field.name)
                data[field.name] = str(val)
            except:
                pass
        return data
    except:
        return {}
