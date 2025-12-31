from django import forms
from .models import KnowledgeArticle

class KnowledgeArticleForm(forms.ModelForm):
    class Meta:
        model = KnowledgeArticle
        fields = ['category', 'title', 'content', 'image', 'status', 'visible_to_clients']
        widgets = {
            'content': forms.Textarea(attrs={'rows': 10}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['title'].widget.attrs.update({'class': 'form-control'})
        self.fields['category'].widget.attrs.update({'class': 'form-select'})
        self.fields['status'].widget.attrs.update({'class': 'form-select'})
        self.fields['content'].widget.attrs.update({'class': 'form-control'})
        self.fields['visible_to_clients'].widget.attrs.update({'class': 'form-check-input'})
