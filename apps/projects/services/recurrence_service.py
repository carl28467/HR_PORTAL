
from django.utils import timezone
from dateutil.relativedelta import relativedelta
from apps.projects.models import RecurringTaskTemplate, Task, Project

class RecurrenceService:
    @staticmethod
    def generate_daily_tasks(user=None):
        """
        Generates tasks from templates based on their frequency and last_generated date.
        If user is provided, potentially only generate for that user's projects?
        For now, let's keep it simple: generate ALL due tasks whenever triggered.
        Optimization: Only trigger if not run today?
        """
        today = timezone.now().date()
        
        # Find active templates where last_generated is None or next occurrence is due
        # Logic:
        # If last_generated is None, we check start_date. If start_date <= today, generate.
        # If last_generated is set, we calculate next_date. If next_date <= today, generate.
        
        templates = RecurringTaskTemplate.objects.all()
        generated_count = 0
        
        for template in templates:
            should_generate = False
            next_date = None
            
            if not template.last_generated:
                if template.start_date <= today:
                    should_generate = True
                    next_date = template.start_date
            else:
                next_date = RecurrenceService.calculate_next_date(template.last_generated, template.frequency)
                if next_date <= today:
                    should_generate = True

            if should_generate:
                # Create Task
                Task.objects.create(
                    project=template.project,
                    title=template.title,
                    description=template.description,
                    priority=template.priority,
                    assigned_to=template.assigned_to,
                    created_by=template.created_by,
                    task_source=Task.TaskSource.ADMIN, # System generated
                    deadline=None, # Or set deadline based on frequency? Let's leave blank for now.
                    status=Task.Status.TODO
                )
                
                # Update Template
                template.last_generated = today # Or next_date? If we missed a week, do we generate backlog?
                # Simple logic: Mark as generated today. 
                # If we want to catch up, we 'd need a loop. 
                # For MVP: Just generate one per day max if due.
                template.save(update_fields=['last_generated'])
                generated_count += 1
                
        return generated_count

    @staticmethod
    def calculate_next_date(last_date, frequency):
        if frequency == RecurringTaskTemplate.Frequency.DAILY:
            return last_date + relativedelta(days=1)
        elif frequency == RecurringTaskTemplate.Frequency.WEEKLY:
            return last_date + relativedelta(weeks=1)
        elif frequency == RecurringTaskTemplate.Frequency.MONTHLY:
            return last_date + relativedelta(months=1)
        elif frequency == RecurringTaskTemplate.Frequency.YEARLY:
            return last_date + relativedelta(years=1)
        return last_date
