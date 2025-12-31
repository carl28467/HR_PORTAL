from django.contrib import admin
from .models import HelpCategory, HelpArticle

@admin.register(HelpCategory)
class HelpCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'updated_at')
    search_fields = ('name',)

@admin.register(HelpArticle)
class HelpArticleAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'status', 'audience', 'updated_at')
    list_filter = ('status', 'audience', 'category')
    search_fields = ('title', 'content')
