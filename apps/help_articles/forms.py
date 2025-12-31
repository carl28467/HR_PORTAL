from django import forms
from .models import HelpArticle

class HelpArticleForm(forms.ModelForm):
    class Meta:
        model = HelpArticle
        fields = ['category', 'title', 'content', 'image', 'audience', 'status']
        widgets = {
            'content': forms.Textarea(attrs={'rows': 10}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['title'].widget.attrs.update({'class': 'form-control'})
        self.fields['category'].widget.attrs.update({'class': 'form-select'})
        self.fields['audience'].widget.attrs.update({'class': 'form-select'})
        self.fields['status'].widget.attrs.update({'class': 'form-select'})
        self.fields['content'].widget.attrs.update({'class': 'form-control'})
