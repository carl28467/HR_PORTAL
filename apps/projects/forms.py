from django import forms
from .models import Task, Project, Label, TaskComment
from apps.teams.models import Team
from apps.projects.services import TaskService, ProjectService
from django.utils.translation import gettext_lazy as _

class TaskForm(forms.ModelForm):
    # Custom project field to filter by user visibility
    project = forms.ModelChoiceField(queryset=Project.objects.none())
    deadline = forms.DateTimeField(
        widget=forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        required=False
    )
    
    class Meta:
        model = Task
        fields = ['project', 'title', 'description', 'priority', 'deadline', 'assigned_to', 'labels']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
            'labels': forms.CheckboxSelectMultiple()
        }

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        self.initial_project = kwargs.pop('project', None)
        super().__init__(*args, **kwargs)
        
        from django.contrib.auth import get_user_model
        User = get_user_model()

        if self.user:
            # Filter projects: Must be visible to user
            # Admin/Team Lead rule: "Admin may create tasks for any visible project", "Team Lead... only projects they are ProjectMembers of"
            # But wait, ProjectService.get_visible_projects() returns projects visible via Client Access.
            # But Team Lead creating task logic is stricter: "Only projects they are ProjectMembers of".
            # The Form should ideally just show valid options.
            # 
            # Let's use ProjectService to get base visibility, then filter if strictly needed?
            # Or reliance on Service validation is enough?
            # Form should be user friendly.
            
            project_service = ProjectService(self.user)
            visible_projects = project_service.get_visible_projects()
            
            # If Team Lead restriction applies in UI, we should filter? 
            # "Team Leads may Create tasks ONLY for projects they are ProjectMembers of"
            # If I am just a contributor, can I create tasks? 
            # "Authority to Create Tasks: Admin... Team Lead". 
            # Implicitly Contributors CANNOT create tasks.
            # So if I am neither Admin nor Team Lead for a project, I shouldn't see it in Key.
            
            valid_project_ids = []
            if self.user.is_superuser or self.user.is_staff:
                valid_project_ids = visible_projects.values_list('id', flat=True)
            else:
                # Filter for projects where I am a LEAD
                from apps.projects.models import ProjectMember
                lead_projects = ProjectMember.objects.filter(
                    user=self.user, 
                    role=ProjectMember.Role.LEAD,
                    project__in=visible_projects
                ).values_list('project_id', flat=True)
                
                # Check for Team Lead projects
                from apps.teams.models import TeamMember, TeamProject
                lead_team_ids = TeamMember.objects.filter(
                    user=self.user, 
                    role=TeamMember.Role.LEAD
                ).values_list('team_id', flat=True)
                
                team_projects = TeamProject.objects.filter(
                    team_id__in=lead_team_ids,
                    project__in=visible_projects
                ).values_list('project_id', flat=True)

                valid_project_ids = list(set(lead_projects) | set(team_projects))
            
            self.fields['project'].queryset = Project.objects.filter(id__in=valid_project_ids)
            
            # If initial project provided (e.g. from context), set it
            # If initial project provided (e.g. from context), set it
            # If initial project provided (e.g. from context), set it
            if self.initial_project:
                self.fields['project'].initial = self.initial_project
            
            # If project is set, we can filter 'assigned_to' to only valid members (Client Members)
            # But 'assigned_to' is effectively global users? Or Client Members?
            # "Visibility check: user \u2208 ClientMember"
            # So we should filter assigned_to to Client Members of the selected project?
            # This is dynamic in JS usually, but for initial render:
            if 'project' in self.data:
                try:
                    project_id = int(self.data.get('project'))
                    project = Project.objects.get(id=project_id)
                    from apps.clients.models import ClientMember
                    client_members = ClientMember.objects.filter(client=project.client).values_list('user_id', flat=True)
                    
                    from apps.teams.models import TeamMember, TeamProject
                    project_team_ids = TeamProject.objects.filter(project=project).values_list('team_id', flat=True)
                    
                    valid_ids = set(client_members)
                    if project_team_ids:
                            team_member_ids = TeamMember.objects.filter(team_id__in=project_team_ids).values_list('user_id', flat=True)
                            valid_ids = valid_ids.union(set(team_member_ids))
                    
                    self.fields['assigned_to'].queryset = User.objects.filter(id__in=valid_ids)
                except:
                    pass
            elif self.initial_project or (self.instance and self.instance.pk):
                # Logic for Assignee Filtering
                # Use initial project OR instance project
                project = self.initial_project
                if not project and self.instance and self.instance.pk:
                    project = self.instance.project

                # Base set: Client Members (Always required for visibility)
                from apps.clients.models import ClientMember
                base_members = ClientMember.objects.filter(client=project.client).values_list('user_id', flat=True)
                
                if self.user.is_superuser or self.user.is_staff:
                    # Admins see all Client Members
                    self.fields['assigned_to'].queryset = User.objects.filter(id__in=base_members)
                else:
                    # Team Lead / Standard User
                    # "Team Lead... assign to team member"
                    # We intersect ClientMembers with TeamMembers of Project's teams
                    
                    from apps.teams.models import TeamProject, TeamMember
                    # 1. Get Teams linked to this Project
                    project_team_ids = TeamProject.objects.filter(project=project).values_list('team_id', flat=True)
                    
                    if project_team_ids:
                            # 2. Get Members of those teams
                            team_member_ids = TeamMember.objects.filter(team_id__in=project_team_ids).values_list('user_id', flat=True)
                            # 3. Use Team Members directly (Project Assignment implies access)
                            valid_ids = set(team_member_ids)
                            self.fields['assigned_to'].queryset = User.objects.filter(id__in=valid_ids)
                    else:
                            # Project has no teams? Fallback to Client Members? 
                            # Or Prevent assignment?
                            # Without a team, the concept of "team member" is moot.
                            # Let's fallback to Client Members but maybe warn?
                            # Or logic: If user is Lead of Project, they should be able to assign to Project Members?
                            # Let's stick to Team restriction if teams exist.
                            self.fields['assigned_to'].queryset = User.objects.filter(id__in=base_members)
            
            else:
                # No project selected/initial -> Default to None to prevent leaking all users
                self.fields['assigned_to'].queryset = User.objects.none()

        else:
             self.fields['project'].queryset = Project.objects.none()
             self.fields['assigned_to'].queryset = User.objects.none()

class ProjectTeamAllocationForm(forms.Form):
     team = forms.ModelChoiceField(
        queryset=Team.objects.filter(is_active=True),
        label="Select Team",
        widget=forms.Select(attrs={'class': 'form-select'}),
        empty_label="Choose a team..."
    )

class ProjectProposalForm(forms.ModelForm):
    class Meta:
        from .models import ProjectProposal
        model = ProjectProposal
        fields = ['title', 'description', 'document']

class MultipleFileInput(forms.ClearableFileInput):
    allow_multiple_selected = True

    def value_from_datadict(self, data, files, name):
        if hasattr(files, 'getlist'):
             return files.getlist(name)
        return files.get(name)

class MultipleFileField(forms.FileField):
    def to_python(self, data):
        if not data:
            return None
        if isinstance(data, list):
            return [super(MultipleFileField, self).to_python(f) for f in data]
        return [super(MultipleFileField, self).to_python(data)]

    def clean(self, data, initial=None):
        # We process list
        if not data and self.required:
             raise forms.ValidationError(self.error_messages['required'], code='required')
        if not data:
             return []
        return data

class TaskCommentForm(forms.ModelForm):
    attachments = MultipleFileField(
        widget=MultipleFileInput(attrs={'multiple': True}),
        required=False,
        label=_("Attachments")
    )


    class Meta:
        model = TaskComment
        fields = ['body']
        widgets = {
            'body': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Add a comment...', 'class': 'form-control mentionable'}),
        }
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['body'].required = False

    def clean(self):
        cleaned_data = super().clean()
        body = cleaned_data.get('body')
        attachments = cleaned_data.get('attachments')
        
        if not body and not attachments:
            raise forms.ValidationError(_("Please enter a comment or attach a file."))
        return cleaned_data

class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = ['name', 'client', 'description', 'start_date', 'end_date', 'assigned_team']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
            'start_date': forms.DateInput(attrs={'type': 'date'}),
            'end_date': forms.DateInput(attrs={'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Filter clients to only show active ones
        from apps.clients.models import Client
        self.fields['client'].queryset = Client.objects.filter(status=Client.Status.ACTIVE)
        self.fields['assigned_team'].required = False

