"""
Post manager for handling scheduled posts.
"""
from django.utils import timezone
from .models import Post
from .linkedin_client import LinkedInClient
import logging

logger = logging.getLogger(__name__)


class PostManager:
    """
    Manager for handling post scheduling and publishing.
    """
    
    def __init__(self):
        self.client = LinkedInClient()
    
    def get_posts_ready_to_publish(self):
        """
        Get all posts that are scheduled and ready to be published.
        
        Returns:
            QuerySet of Post objects
        """
        now = timezone.now()
        return Post.objects.filter(
            status='scheduled',
            scheduled_time__lte=now
        ).order_by('scheduled_time')
    
    def publish_post(self, post):
        """
        Publish a single post to LinkedIn.
        
        Args:
            post: Post model instance
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            logger.info(f"Publishing post: {post.title}")
            
            # Create post on LinkedIn
            result = self.client.create_post(post.content)
            
            # Update post status
            post.status = 'posted'
            post.linkedin_post_id = result.get('id', '')
            post.posted_at = timezone.now()
            post.error_message = None
            post.save()
            
            logger.info(f"Successfully published post: {post.title}")
            return True
            
        except Exception as e:
            logger.error(f"Error publishing post {post.title}: {e}")
            
            # Update post with error
            post.status = 'failed'
            post.error_message = str(e)
            post.save()
            
            return False
    
    def publish_all_ready_posts(self, dry_run=False):
        """
        Publish all posts that are ready.
        
        Args:
            dry_run: If True, don't actually post, just show what would be posted
            
        Returns:
            dict with success_count and failure_count
        """
        ready_posts = self.get_posts_ready_to_publish()
        
        if dry_run:
            logger.info(f"DRY RUN: Would publish {ready_posts.count()} posts")
            for post in ready_posts:
                logger.info(f"  - {post.title} (scheduled for {post.scheduled_time})")
            return {'success_count': 0, 'failure_count': 0, 'dry_run': True}
        
        success_count = 0
        failure_count = 0
        
        for post in ready_posts:
            if self.publish_post(post):
                success_count += 1
            else:
                failure_count += 1
        
        logger.info(f"Publishing complete: {success_count} successful, {failure_count} failed")
        
        return {
            'success_count': success_count,
            'failure_count': failure_count,
            'total': ready_posts.count()
        }
