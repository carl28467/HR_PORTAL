from django.contrib import admin
from .models import Team, TeamMember, TeamProject

class TeamMemberInline(admin.TabularInline):
    model = TeamMember
    extra = 1

class TeamProjectInline(admin.TabularInline):
    model = TeamProject
    extra = 1

@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
    list_display = ('name', 'created_by', 'is_active')
    search_fields = ('name',)
    inlines = [TeamMemberInline, TeamProjectInline]

@admin.register(TeamMember)
class TeamMemberAdmin(admin.ModelAdmin):
    list_display = ('user', 'team', 'role', 'joined_at')
    list_filter = ('team', 'role')

@admin.register(TeamProject)
class TeamProjectAdmin(admin.ModelAdmin):
    list_display = ('team', 'project')
