from django.apps import AppConfig

class AuditConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.audit'

    def ready(self):
        import apps.audit.signals
        from django.db.models.signals import post_save, post_delete
        from django.apps import apps
        from .signals import audit_post_save, audit_post_delete
        
        # Connect to all models
        # In a real system, you might blacklist some apps
        for model in apps.get_models():
            if model._meta.app_label not in ['audit', 'admin', 'sessions', 'contenttypes']:
                post_save.connect(audit_post_save, sender=model)
                post_delete.connect(audit_post_delete, sender=model)
