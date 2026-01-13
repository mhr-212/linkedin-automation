from django.contrib import admin
from .models import Post


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    """
    Admin interface for managing LinkedIn posts.
    """
    list_display = [
        'title',
        'status',
        'scheduled_time',
        'posted_at',
        'created_at'
    ]
    list_filter = ['status', 'scheduled_time', 'created_at']
    search_fields = ['title', 'content']
    readonly_fields = ['linkedin_post_id', 'posted_at', 'error_message', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Post Content', {
            'fields': ('title', 'content')
        }),
        ('Scheduling', {
            'fields': ('scheduled_time', 'status')
        }),
        ('LinkedIn Data', {
            'fields': ('linkedin_post_id', 'posted_at', 'error_message'),
            'classes': ('collapse',)
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_readonly_fields(self, request, obj=None):
        """Make certain fields readonly after posting."""
        readonly = list(self.readonly_fields)
        if obj and obj.status == 'posted':
            readonly.extend(['content', 'scheduled_time'])
        return readonly
