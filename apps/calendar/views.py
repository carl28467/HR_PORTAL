from django.views.generic import TemplateView, View
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import JsonResponse
from django.utils import timezone
from .services import CalendarService

class CalendarView(LoginRequiredMixin, TemplateView):
    template_name = 'calendar/full_calendar.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Pass user's teams for the dropdown
        from apps.teams.models import TeamMember
        context['user_teams'] = [tm.team for tm in TeamMember.objects.filter(user=self.request.user)]
        return context

class CalendarEventsApiView(LoginRequiredMixin, View):
    def get(self, request):
        # Trigger Recurrence Check
        try:
            from apps.projects.services.recurrence_service import RecurrenceService
            RecurrenceService.generate_daily_tasks(request.user)
        except Exception as e:
            print(f"Error generating recurring tasks: {e}")

        service = CalendarService(request.user)
        
        start = request.GET.get('start') # FullCalendar sends start/end ISO strings
        end = request.GET.get('end')
        
        # Convert to datetime if provided, else defaults
        # FullCalendar usually sends like '2023-01-01T00:00:00-05:00'
        # Django filters expect datetime objects or strings.
        # Let's pass strings directly if they are ISO/Date compatible, or parse.
        # Services.get_user_calendar filters by date string if compatible?
        # Service expects datetime objects or None.
        
        from dateutil import parser
        start_dt = parser.parse(start) if start else None
        end_dt = parser.parse(end) if end else None
        
        events = service.get_user_calendar(request.user, start_date=start_dt, end_date=end_dt)
        reminders = service.get_user_reminders(request.user, start_date=start_dt, end_date=end_dt)
        
        event_list = []
        
        # Format Events
        for event in events:
            color = '#3788d8' # Default blue
            if event.visibility == event.Visibility.PRIVATE:
                color = '#6c757d' # Gray
            elif event.visibility == event.Visibility.TEAM:
                color = '#6610f2' # Purple
            elif event.visibility == event.Visibility.CLIENT:
                color = '#20c997' # Teal
                
            event_list.append({
                'id': f'evt_{event.id}',
                'title': event.title,
                'start': event.start_datetime.isoformat(),
                'end': event.end_datetime.isoformat() if event.end_datetime else None,
                'allDay': event.is_all_day,
                'color': color,
                'extendedProps': {
                    'description': event.description,
                    'visibility': event.visibility,
                    'type': 'event',
                    'created_by': event.created_by.get_full_name() if event.created_by else 'Unknown',
                    'created_by_id': event.created_by.id if event.created_by else None,
                    'team': event.related_team.id if event.related_team else None,
                    'related_task_id': event.related_task.id if event.related_task else None
                }
            })
            
        # Format Reminders (Deadlines)
        for reminder in reminders:
            color = '#dc3545' # Red
            title_prefix = "Deadline: "
            if reminder.source_type == reminder.SourceType.TASK:
                title_prefix = "Task: "
            elif reminder.source_type == reminder.SourceType.PROJECT:
                title_prefix = "Project: "
            
            event_list.append({
                'id': f'rem_{reminder.id}',
                'title': f"{title_prefix}#{reminder.source_id}",
                'start': reminder.remind_at.isoformat(),
                'allDay': True, # Deadlines are points in time, but maybe allDay is better visibility?
                # User prompt: "9:00 AM". Let's show as time.
                'color': color,
                'extendedProps': {
                    'type': 'reminder',
                    'source_type': reminder.source_type
                }
            })
            
        return JsonResponse(event_list, safe=False)

    def post(self, request):
        import json
        from .services import CalendarService
        data = json.loads(request.body)
        service = CalendarService(request.user)
        
        try:
            # Map frontend keys to backend keys
            # 'start', 'end', 'title', 'allDay'
            # Backend: 'start_datetime', 'end_datetime', 'title', 'is_all_day'
            
            event_data = {
                'title': data.get('title'),
                'start_datetime': data.get('start'),
                'end_datetime': data.get('end'),
                'is_all_day': data.get('allDay', False),
                'description': data.get('description', ''),
                'visibility': data.get('visibility', 'private'), # 'private', 'team', 'client'
                'related_project': data.get('project_id'), # Map frontend 'project_id' to backend 'related_project'
                'related_team': data.get('team'), # Map frontend 'team' ID to backend 'related_team'
            }
            
            # Simple handling for now - assuming private or simple context
            # Enhance later for project selection
            
            # Check for recurrence
            recurrence = data.get('recurrence') # 'daily', 'weekly', etc or None
            
            if recurrence and recurrence in ['daily', 'weekly', 'monthly', 'yearly']:
                from apps.projects.models import RecurringTaskTemplate, Project
                # Create Recurring Template
                # Need project. For now, if related_project is missing, fail or default?
                # User prompt implies "Recurring Tasks", so likely needs a project.
                # If created from Calendar, might not have project context.
                # Let's check if project_id is passed, else create a personal task if system supports it?
                # System assumes tasks belong to projects.
                # Fallback: Find a default project or error?
                # Let's assume frontend sends a project_id if configured, or we create a "General" project task?
                # Current CalendarService.create_event creates an Event (Calendar Event), not a Task.
                # The user request says "Create recurring TASKS".
                # So we should create a RecurringTaskTemplate object.
                
                project_id = data.get('project_id')
                if not project_id:
                     # Attempt to find a default project or error
                     # For now, let's look for a generic project "General" or first active project
                     project = Project.objects.filter(members__user=request.user, status=Project.Status.ACTIVE).first()
                else:
                    project = Project.objects.get(pk=project_id)
                
                if project:
                    template = RecurringTaskTemplate.objects.create(
                        title=data.get('title'),
                        description=data.get('description', ''),
                        project=project,
                        assigned_to=request.user,
                        created_by=request.user,
                        frequency=recurrence,
                        start_date=data.get('start') or timezone.now().date()
                    )
                    # Trigger immediate generation
                    from apps.projects.services.recurrence_service import RecurrenceService
                    RecurrenceService.generate_daily_tasks()
                    
                    return JsonResponse({'status': 'success', 'id': template.id, 'message': 'Recurring task created'})
            
            event = service.create_event(event_data)
            
            return JsonResponse({'status': 'success', 'id': event.id})
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=400)


class CalendarEventDetailApiView(LoginRequiredMixin, View):
    def put(self, request, event_id):
        import json
        from .services import CalendarService
        data = json.loads(request.body)
        service = CalendarService(request.user)

        try:
            event_data = {
                'title': data.get('title'),
                'start_datetime': data.get('start'),
                'end_datetime': data.get('end'),
                'is_all_day': data.get('allDay', False),
                'description': data.get('description', ''),
                'visibility': data.get('visibility', 'private'),
                'related_team': data.get('team'),
            }
            # Remove keys with None values to avoid overwriting with None if not intended
            # Actually, update_event expects the fields to update.
            # We should probably filter out Keys that are not present if we were doing Partial update (PATCH).
            # But this is PUT (usually full replacement), but here we just pass what we have.
            
            service.update_event(event_id, event_data)
            return JsonResponse({'status': 'success'})
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=400)

    def delete(self, request, event_id):
        from .services import CalendarService
        service = CalendarService(request.user)
        try:
            service.delete_event(event_id)
            return JsonResponse({'status': 'success'})
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=400)
