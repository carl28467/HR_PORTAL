from django.contrib import admin
from .models import KnowledgeCategory, KnowledgeArticle

@admin.register(KnowledgeCategory)
class KnowledgeCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'is_public', 'updated_at')
    list_filter = ('is_public',)
    search_fields = ('name',)

@admin.register(KnowledgeArticle)
class KnowledgeArticleAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'status', 'visible_to_clients', 'updated_at')
    list_filter = ('status', 'visible_to_clients', 'category')
    search_fields = ('title', 'content')
