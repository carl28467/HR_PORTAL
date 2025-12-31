from django import forms
from .models import PersonalTodo

class PersonalTodoForm(forms.ModelForm):
    class Meta:
        model = PersonalTodo
        fields = ['title', 'description', 'due_date', 'is_completed']
        widgets = {
            'due_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'New To-Do'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Optional details'}),
            'is_completed': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
