from django.views.generic import ListView, DetailView, CreateView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.urls import reverse_lazy
from .services import HelpArticleService
from .models import HelpCategory, HelpArticle
from .forms import HelpArticleForm

class InternalUserMixin(UserPassesTestMixin):
    def test_func(self):
        user = self.request.user
        # Internal check: Superuser, Staff, or has Employee ID
        return user.is_authenticated and (user.is_superuser or user.is_staff or (getattr(user, 'employee_id', None) is not None))

class HelpHome(InternalUserMixin, ListView):
    template_name = 'help_articles/home.html'
    context_object_name = 'categories'

    def get_queryset(self):
        # We need categories that have accessible articles?
        # Or just show all internal categories.
        return HelpCategory.objects.all().prefetch_related('articles')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # We need to filter articles by context for the user.
        # It's better to pass the usable articles or use a template tag/filter, 
        # but for simplicity passing a list of allowed articles or ID list is common advice if not using a complex query.
        
        allowed_articles = HelpArticleService.get_help_articles(self.request.user)
        context['allowed_article_ids'] = set(allowed_articles.values_list('id', flat=True))
        return context

class HelpArticleDetail(InternalUserMixin, DetailView):
    model = HelpArticle
    template_name = 'help_articles/article_detail.html'
    context_object_name = 'article'

    def get_queryset(self):
        return HelpArticleService.get_help_articles(self.request.user)

class HelpArticleCreate(UserPassesTestMixin, CreateView):
    model = HelpArticle
    form_class = HelpArticleForm
    template_name = 'help_articles/article_form.html'
    success_url = reverse_lazy('help_articles:home')

    def test_func(self):
        return self.request.user.is_superuser or self.request.user.is_staff
