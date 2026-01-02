from django import forms
from .models import LeaveRequest, LeavePolicy
from django.core.exceptions import ValidationError
from django.utils import timezone

class LeaveRequestForm(forms.ModelForm):
    class Meta:
        model = LeaveRequest
        fields = ['leave_type', 'start_date', 'end_date', 'reason']
        widgets = {
            'start_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'end_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'reason': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
            'leave_type': forms.Select(attrs={'class': 'form-select'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        start_date = cleaned_data.get('start_date')
        end_date = cleaned_data.get('end_date')

        if start_date and end_date:
            if start_date > end_date:
                raise ValidationError("Start date cannot be after end date.")
            if start_date < timezone.now().date():
                # Optional: Prevent past leave requests? 
                # Prompt doesn't specify, but usually past leave is allowed for record keeping.
                # I'll allow it.
                pass
        return cleaned_data

class LeaveActionForm(forms.Form):
    note = forms.CharField(required=False, widget=forms.Textarea(attrs={'rows': 2, 'class': 'form-control', 'placeholder': 'Optional review note'}))

class LeavePolicyForm(forms.ModelForm):
    class Meta:
        model = LeavePolicy
        fields = ['role', 'leave_type', 'annual_quota', 'carry_forward_allowed', 'max_carry_forward']
        widgets = {
            'role': forms.Select(attrs={'class': 'form-select'}),
            'leave_type': forms.Select(attrs={'class': 'form-select'}),
            'annual_quota': forms.NumberInput(attrs={'class': 'form-control', 'min': '0'}),
            'max_carry_forward': forms.NumberInput(attrs={'class': 'form-control', 'min': '0', 'placeholder': 'Optional (Leave blank for unlimited)'}),
            'carry_forward_allowed': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
        help_texts = {
             'max_carry_forward': 'Max days to carry forward. Leave blank for no limit.',
        }
