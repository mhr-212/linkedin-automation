"""
Management command to test LinkedIn authentication.
"""
from django.core.management.base import BaseCommand
from posts.linkedin_client import LinkedInClient
import logging

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = 'Test LinkedIn authentication by fetching user profile'

    def handle(self, *args, **options):
        """
        Test the authentication by making a simple API call.
        """
        self.stdout.write(self.style.SUCCESS('=== Testing LinkedIn Authentication ===\n'))
        
        client = LinkedInClient()
        
        # Check if access token exists
        if not client.access_token:
            self.stdout.write(self.style.ERROR(
                'Error: No access token found!\n'
                'Please run: python manage.py authenticate\n'
            ))
            return
        
        try:
            # Fetch user profile
            self.stdout.write('Fetching user profile...\n')
            profile = client.get_user_profile()
            
            self.stdout.write(self.style.SUCCESS('✅ Authentication successful!\n'))
            self.stdout.write(f'\nProfile Information:')
            self.stdout.write(f'  Name: {profile.get("name", "N/A")}')
            self.stdout.write(f'  Email: {profile.get("email", "N/A")}')
            self.stdout.write(f'  User ID: {profile.get("sub", "N/A")}\n')
            
            self.stdout.write(self.style.SUCCESS(
                'You can now create and schedule posts!\n'
                'Use the Django admin panel: python manage.py runserver\n'
                'Then visit: http://localhost:8000/admin\n'
            ))
            
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'❌ Authentication failed: {str(e)}\n'))
            self.stdout.write('Please try running: python manage.py authenticate\n')
