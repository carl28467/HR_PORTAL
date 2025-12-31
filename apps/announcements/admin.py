from django.contrib import admin
from .models import Announcement

@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):
    list_display = ('title', 'audience', 'status', 'published_at', 'created_by')
    list_filter = ('audience', 'status', 'published_at')
    search_fields = ('title', 'message')
    readonly_fields = ('published_at', 'created_by')

    def save_model(self, request, obj, form, change):
        if not obj.pk:
            obj.created_by = request.user
        super().save_model(request, obj, form, change)
