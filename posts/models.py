from django.db import models
from django.utils import timezone


class Post(models.Model):
    """
    Model to store LinkedIn posts with scheduling and status tracking.
    """
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('scheduled', 'Scheduled'),
        ('posted', 'Posted'),
        ('failed', 'Failed'),
    ]
    
    title = models.CharField(
        max_length=200,
        help_text="Title for internal reference"
    )
    content = models.TextField(
        help_text="The actual text content to post on LinkedIn"
    )
    scheduled_time = models.DateTimeField(
        default=timezone.now,
        help_text="When this post should be published"
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='draft'
    )
    linkedin_post_id = models.CharField(
        max_length=200,
        blank=True,
        null=True,
        help_text="LinkedIn's post ID after successful posting"
    )
    posted_at = models.DateTimeField(
        blank=True,
        null=True,
        help_text="Actual time the post was published"
    )
    error_message = models.TextField(
        blank=True,
        null=True,
        help_text="Error details if posting failed"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-scheduled_time']
        verbose_name = 'LinkedIn Post'
        verbose_name_plural = 'LinkedIn Posts'
    
    def __str__(self):
        return f"{self.title} ({self.get_status_display()})"
    
    def is_ready_to_post(self):
        """Check if this post is ready to be published."""
        return (
            self.status == 'scheduled' and
            self.scheduled_time <= timezone.now()
        )
