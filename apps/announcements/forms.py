from django import forms
from .models import Announcement

class AnnouncementForm(forms.ModelForm):
    class Meta:
        model = Announcement
        fields = ['title', 'message', 'audience']
        widgets = {
            'message': forms.Textarea(attrs={'rows': 5}),
        }
