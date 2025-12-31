from django import forms
from .models import PersonalNote

class PersonalNoteForm(forms.ModelForm):
    class Meta:
        model = PersonalNote
        fields = ['title', 'content']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Note Title'}),
            'content': forms.Textarea(attrs={'class': 'form-control', 'rows': 10, 'placeholder': 'Write your note here (Markdown supported)...'}),
        }
