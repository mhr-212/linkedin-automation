"""
Management command to publish scheduled posts.
"""
from django.core.management.base import BaseCommand
from posts.managers import PostManager
import logging

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = 'Publish all scheduled posts that are ready'

    def add_arguments(self, parser):
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Show what would be posted without actually posting',
        )

    def handle(self, *args, **options):
        """
        Publish all posts that are ready.
        """
        dry_run = options.get('dry_run', False)
        
        if dry_run:
            self.stdout.write(self.style.WARNING('=== DRY RUN MODE ===\n'))
        else:
            self.stdout.write(self.style.SUCCESS('=== Publishing Scheduled Posts ===\n'))
        
        manager = PostManager()
        
        # Get ready posts
        ready_posts = manager.get_posts_ready_to_publish()
        
        if ready_posts.count() == 0:
            self.stdout.write('No posts are ready to be published.\n')
            return
        
        self.stdout.write(f'Found {ready_posts.count()} post(s) ready to publish:\n')
        for post in ready_posts:
            self.stdout.write(f'  - {post.title} (scheduled for {post.scheduled_time})')
        
        self.stdout.write('\n')
        
        # Publish posts
        result = manager.publish_all_ready_posts(dry_run=dry_run)
        
        if dry_run:
            self.stdout.write(self.style.SUCCESS(
                f'\nDRY RUN: Would have published {ready_posts.count()} post(s)\n'
            ))
        else:
            self.stdout.write(self.style.SUCCESS(
                f'\n[SUCCESS] Published {result["success_count"]} post(s) successfully'
            ))
            
            if result['failure_count'] > 0:
                self.stdout.write(self.style.ERROR(
                    f'[ERROR] Failed to publish {result["failure_count"]} post(s)'
                ))
                self.stdout.write('Check the Django admin panel for error details.\n')
