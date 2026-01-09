from django.contrib import admin
from .models import (
    Issue,
    Label,
    IssueLabel,
    Comment,
    IssueHistory
)


@admin.register(Label)
class LabelAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')
    search_fields = ('name',)


class IssueLabelInline(admin.TabularInline):
    model = IssueLabel
    extra = 1


@admin.register(Issue)
class IssueAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'title',
        'status',
        'assignee',
        'version',
        'created_at',
        'closed_at'
    )
    list_filter = ('status', 'assignee')
    search_fields = ('title', 'description')
    ordering = ('-created_at',)
    inlines = [IssueLabelInline]


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ('id', 'issue', 'author', 'created_at')
    search_fields = ('body',)
    list_filter = ('created_at',)


@admin.register(IssueHistory)
class IssueHistoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'issue', 'action', 'created_at')
    ordering = ('-created_at',)
