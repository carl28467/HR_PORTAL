from django import forms
from .models import Team, TeamMember
from django.contrib.auth import get_user_model

User = get_user_model()

class EmployeeChoiceField(forms.ModelChoiceField):
    def label_from_instance(self, obj):
        name = obj.get_full_name() or obj.email
        roles = ", ".join([r.name for r in obj.roles.all()]) if obj.roles.exists() else "No Role"
        return f"{name} - {roles}"

class EmployeeMultipleChoiceField(forms.ModelMultipleChoiceField):
    def label_from_instance(self, obj):
        name = obj.get_full_name() or obj.email
        roles = ", ".join([r.name for r in obj.roles.all()]) if obj.roles.exists() else "No Role"
        return f"{name} - {roles}"

class TeamForm(forms.ModelForm):
    lead = EmployeeChoiceField(
        queryset=User.objects.filter(is_active=True).prefetch_related('roles'), 
        required=False, 
        label="Team Lead",
        widget=forms.Select(attrs={'class': 'form-select'}),
        help_text="Select a user to be the initial Team Lead."
    )
    members = EmployeeMultipleChoiceField(
        queryset=User.objects.filter(is_active=True).prefetch_related('roles'), 
        required=False, 
        label="Initial Members",
        widget=forms.SelectMultiple(attrs={'class': 'form-control', 'style': 'height: 200px;'}),
        help_text="Hold Ctrl/Cmd to select multiple employees."
    )

    class Meta:
        model = Team
        fields = ['name', 'description', 'is_active']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Filter available users: Only those NOT in any team are eligible to be addded
        # unless they are already in THIS team (update case, though this form is mostly for Create)
        
        assigned_user_ids = TeamMember.objects.values_list('user_id', flat=True)
        
        # Determine available users (Active + Not in any team + Not Client + Not Admin)
        available_users = User.objects.filter(is_active=True).exclude(id__in=assigned_user_ids).exclude(roles__name='Client').exclude(is_superuser=True).prefetch_related('roles')

        # If we ARE editing (instance exists), we might want to include current members?
        # But this form handles 'Initial' members. 
        # For simplicity in 'Create', show only free users.
        # For 'Update', this form is used for team details. The members field might be confusing in UpdateView.
        # Usually UpdateView doesn't re-save 'members' field if not handled in view. 
        # But let's set the queryset to available users to prevent error if someone tries to use it.
        
        self.fields['lead'].queryset = available_users
        self.fields['members'].queryset = available_users

class TeamMemberForm(forms.Form):
    user = EmployeeChoiceField(
        queryset=User.objects.filter(is_active=True).exclude(roles__name='Client').exclude(is_superuser=True).prefetch_related('roles'), 
        label="Select Employee"
    )
    role = forms.ChoiceField(choices=TeamMember.Role.choices, label="Role")

class TeamProjectForm(forms.Form):
    # Field populated dynamically in view usually
    project = forms.ModelChoiceField(queryset=None)
