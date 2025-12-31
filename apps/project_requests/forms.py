from django import forms
from .models import ProjectRequest

class ProjectRequestForm(forms.ModelForm):
    expected_start_date = forms.DateField(
        widget=forms.DateInput(attrs={'type': 'date'}), 
        required=False
    )
    expected_end_date = forms.DateField(
        widget=forms.DateInput(attrs={'type': 'date'}), 
        required=False
    )
    
    class Meta:
        model = ProjectRequest
        fields = ['title', 'description', 'expected_start_date', 'expected_end_date', 'budget_range']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
        }
