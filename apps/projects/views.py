from django.views.generic import ListView, DetailView, CreateView, UpdateView, View
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy, reverse
from django.shortcuts import get_object_or_404, redirect
from .services import ProjectService, TaskService
from .models import Task, Project, ProjectProposal
from .models import Task, Project, ProjectProposal
from .forms import TaskForm, ProjectTeamAllocationForm, ProjectProposalForm, TaskCommentForm, ProjectForm
from apps.teams.services import TeamService
from django.contrib import messages
from django.core.exceptions import PermissionDenied, ObjectDoesNotExist

# ... Existing Project Views ...
class ProjectListView(LoginRequiredMixin, ListView):
    template_name = "projects/project_list.html"
    context_object_name = "projects"

    def get_queryset(self):
        service = ProjectService(self.request.user)
        return service.get_visible_projects()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['can_create_project'] = self.request.user.has_perm('project.create')
        return context

class ProjectCreateView(LoginRequiredMixin, CreateView):
    model = Project
    form_class = ProjectForm
    template_name = "projects/project_form.html"
    success_url = reverse_lazy('projects:list')

    def dispatch(self, request, *args, **kwargs):
        if not (request.user.has_perm('projects.add_project') or request.user.is_superuser or request.user.is_staff):
            raise PermissionDenied("You do not have permission to create projects.")
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        messages.success(self.request, f"Project '{form.instance.name}' created successfully.")
        return super().form_valid(form)

class MyTaskListView(LoginRequiredMixin, ListView):
    template_name = "projects/my_task_list.html"
    context_object_name = "tasks"
    paginate_by = 20

    def get_queryset(self):
        return Task.objects.filter(assigned_to=self.request.user).select_related('project', 'assigned_to').order_by('deadline', '-priority')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = "My Tasks"
        return context

class ProjectDetailView(LoginRequiredMixin, DetailView):
    template_name = "projects/project_detail.html"
    context_object_name = "project"

    def get_object(self):
        service = ProjectService(self.request.user)
        try:
             return service.get_project(self.kwargs['pk'])
        except Exception: # ObjectDoesNotExist bubbles up
             from django.core.exceptions import PermissionDenied, ObjectDoesNotExist
             # Service raises ObjectDoesNotExist if not visible.
             # Since it MIGHT represent "Forbidden", raising PermissionDenied is clearer for the user 
             # than 404 if the link exists.
             raise PermissionDenied("You do not have permission to view this project.")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Flags
        context['can_update'] = self.request.user.has_perm('project.update')
        context['can_archive'] = self.request.user.has_perm('project.archive')
        context['can_create_task'] = self.request.user.has_perm('task.create') 
        context['can_assign_member'] = self.request.user.has_perm('project.assign_member')
        
        # Tasks
        # Filter tasks for this project that are visible
        # TaskService.get_visible_tasks returns all tasks visible to user.
        # We categorize by status?
        visible_tasks = TaskService.get_visible_tasks(self.request.user).filter(project=self.object)
        context['tasks'] = visible_tasks
        

        if context['can_assign_member']: # re-using permission or check 'team.manage_members' if explicit
             context['team_allocation_form'] = ProjectTeamAllocationForm()
             context['assigned_teams'] = self.object.assigned_teams.select_related('team').all()
        
        # Proposal Context
        context['proposals'] = self.object.proposals.select_related('created_by').order_by('-created_at')
        
        # Check if user can submit proposal:
        # User in assigned_team AND Project is DRAFT
        context['can_submit_proposal'] = False
        if self.object.status == Project.Status.DRAFT and self.object.assigned_team:
             # Check membership efficiently
             if self.object.assigned_team.members.filter(user=self.request.user).exists():
                  context['can_submit_proposal'] = True
                  context['proposal_form'] = ProjectProposalForm()
                  
        # Check if user can review proposal:
        # Admin or Project Manager (using project.update perm)
        context['can_review_proposal'] = context['can_update']

        return context

class ProjectAllocateTeamView(LoginRequiredMixin, UpdateView):
    # Using UpdateView hack or just generic View? 
    # It's not updating Project model directly, it's creating a Link.
    # FormView is better.
    http_method_names = ['post']
    
    def post(self, request, pk):
        # Determine permission - Using 'project.assign_member' as proxy or stricter 'team.manage_members'?
        # Let's say 'project.assign_member' (Admin/Project Manager)
        if not request.user.has_perm('project.assign_member'):
             messages.error(request, "Permission denied.")
             return redirect('projects:detail', pk=pk)

        form = ProjectTeamAllocationForm(request.POST)
        if form.is_valid():
            team = form.cleaned_data['team']
            service = ProjectService(request.user)
            try:
                service.assign_team(pk, team.id)
                messages.success(request, f"Team '{team.name}' allocated to project successfully.")
            except Exception as e:
                messages.error(request, f"Failed to allocate team: {str(e)}")
        else:
             messages.error(request, "Invalid form data.")
             
        return redirect('projects:detail', pk=pk)
        
class ProjectStatusChangeView(LoginRequiredMixin, UpdateView):
    http_method_names = ['post']
    
    def post(self, request, pk, action):
        service = ProjectService(request.user)
        try:
            service.change_status(pk, action)
            messages.success(request, f"Project status changed to {action}.")
        except Exception as e:
            messages.error(request, f"Failed to change status: {str(e)}")
            
        return redirect('projects:detail', pk=pk)

        return redirect('projects:detail', pk=pk)
        
class ProposalCreateView(LoginRequiredMixin, CreateView):
    model = ProjectProposal
    form_class = ProjectProposalForm
    template_name = "projects/proposal_form.html" # Not used if invalid, redirects? 
    # Actually we usually do a redirect/modal flow. 
    # If invalid, showing a separate page is fine.
    
    def form_valid(self, form):
        project_id = self.kwargs['project_id']
        service = ProjectService(self.request.user)
        try:
            # We assume form cleaning is basic, service handles logic
            data = form.cleaned_data
            service.submit_proposal(project_id, data)
            messages.success(self.request, "Proposal submitted successfully.")
            return redirect('projects:detail', pk=project_id)
        except Exception as e:
            form.add_error(None, str(e))
            return self.form_invalid(form)

    def form_invalid(self, form):
         # If invalid, maybe redirect back with errors or rendering separate page?
         # Rendering separate page is safer.
         # But we might need project context.
         # For simplicity, render default template (which we need to create or reuse project detail... reusing detailed is hard for CreateView).
         # Let's assume we render 'projects/proposal_form.html'
         return super().form_invalid(form)
         
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        project_id = self.kwargs['project_id']
        context['project'] = get_object_or_404(Project, pk=project_id)
        return context

class ProposalActionView(LoginRequiredMixin, View):
    def post(self, request, pk, action):
        service = ProjectService(request.user)
        try:
            if action == 'approve':
                service.approve_proposal(pk)
                messages.success(request, "Proposal approved. Project is now ACTIVE.")
            elif action == 'reject':
                service.reject_proposal(pk)
                messages.warning(request, "Proposal rejected.")
            else:
                messages.error(request, "Invalid action.")
        except Exception as e:
            messages.error(request, f"Action failed: {str(e)}")
            
        # Redirect back to project. We don't have project ID easily? 
        # Proposal has project FK.
        proposal = get_object_or_404(ProjectProposal, pk=pk)
        return redirect('projects:detail', pk=proposal.project.id)

class TaskDetailView(LoginRequiredMixin, DetailView):
    template_name = "projects/task_detail.html"
    context_object_name = "task"

    def get_object(self):
        # Use TaskService static method logic or just objects get with permission check
        # Reuse get_visible_tasks for specific object
        qs = TaskService.get_visible_tasks(self.request.user)
        return get_object_or_404(qs, pk=self.kwargs['pk'])

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Flags
        # Simplified permission check for update: Admin or Assignee or Creator?
        # Service layer has 'change_status' logic: "Only assigned employee or admin".
        # But for 'update' (editing fields), usually Admin/Creator.
        # Let's say Admin/Creator/Lead
        context['can_update'] = (self.request.user == self.object.created_by or 
                                 self.request.user.is_superuser or 
                                 self.request.user.is_staff)
        context['can_change_status'] = (self.request.user == self.object.assigned_to or 
                                        self.request.user.is_superuser or 
                                        self.request.user.is_staff)
        
        # Comments
        context['comments'] = self.object.comments.select_related('author').prefetch_related('attachments').order_by('created_at')
        context['comment_form'] = TaskCommentForm()
        
        return context

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        form = TaskCommentForm(request.POST, request.FILES)
        
        if form.is_valid():
            try:
                TaskService.add_comment(
                    task=self.object,
                    user=request.user,
                    body=form.cleaned_data['body'],
                    attachments=request.FILES.getlist('attachments')
                )
                messages.success(request, "Comment added.")
                return redirect('projects:task_detail', pk=self.object.pk)
            except Exception as e:
                messages.error(request, f"Failed to add comment: {str(e)}")
        else:
            messages.error(request, "Invalid comment.")
            
        context = self.get_context_data(object=self.object)
        context['comment_form'] = form # Return form with errors
        return self.render_to_response(context)


class TaskCreateView(LoginRequiredMixin, CreateView):
    model = Task
    form_class = TaskForm
    template_name = 'projects/task_form.html'
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        
        # Pre-fill project if in query params or url kwargs
        project_id = self.request.GET.get('project') or self.kwargs.get('project_id')
        if project_id:
            try:
                project = Project.objects.get(pk=project_id)
                kwargs['project'] = project
            except Project.DoesNotExist:
                pass
        return kwargs

    def form_valid(self, form):
        # We need to use Service to create for validation enforcement?
        # Form cleaning handles basic validation, but Service handles 'TaskSource' logic.
        # Form save() does strictly model save.
        # We should override form_valid to call Service.
        
        try:
            # We construct data dict
            data = form.cleaned_data
            # Service expects dict? yes.
            
            # Need strict creator check. Service.create_task handles it.
            # But we must pass 'creator' and 'project'.
            project = data['project']
            
            # Convert QuerySet to list for M2M? create_task handles it?
            # create_task calls task.labels.set(data['labels'])
            
            task = TaskService.create_task(
                creator=self.request.user,
                project=project,
                data=data
            )
            messages.success(self.request, "Task created successfully.")
            return redirect(reverse('projects:task_detail', kwargs={'pk': task.pk}))
        except Exception as e:
            form.add_error(None, str(e))
            return self.form_invalid(form)

class TaskUpdateView(LoginRequiredMixin, UpdateView):
    model = Task
    form_class = TaskForm
    template_name = 'projects/task_form.html'
    
    def get_queryset(self):
        # Security: Can only edit if... ?
        # Admin or Creator?
        return TaskService.get_visible_tasks(self.request.user)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        # kwargs['project'] = self.object.project # Pre-fill for filtering
        return kwargs

    def form_valid(self, form):
        # We can standard save, but status changes might have rules?
        # UpdateView calls form.save()
        # TaskService.update_task does not exist. 
        # But we assume basic field updates are fine via Form/Model save for now.
        # BUT: Deadline changes trigger signals! (Handled by signals.py)
        # So standard save is OK.
        self.object = form.save()
        messages.success(self.request, "Task updated.")
        return redirect(reverse('projects:task_detail', kwargs={'pk': self.object.pk}))

class TaskStatusChangeView(LoginRequiredMixin, View):
    def post(self, request, pk, action):
        # reuse get_visible_tasks or just use ID?
        # Service change_status handles perm check ("Assigned or Admin").
        # We just need to fetch object first.
        try:
            task = Task.objects.get(pk=pk)
            # Map action to status
            status_map = {
                'todo': Task.Status.TODO,
                'in_progress': Task.Status.IN_PROGRESS,
                'blocked': Task.Status.BLOCKED,
                'done': Task.Status.DONE
            }
            if action not in status_map:
                 messages.error(request, "Invalid status action.")
                 return redirect('projects:task_detail', pk=pk)

            TaskService.change_status(task, request.user, status_map[action])
            messages.success(request, f"Task status updated to {action.replace('_', ' ').title()}.")
        except Task.DoesNotExist:
             messages.error(request, "Task not found.")
        except Exception as e:
             messages.error(request, f"Failed to update status: {str(e)}")
        
        return redirect('projects:task_detail', pk=pk)
