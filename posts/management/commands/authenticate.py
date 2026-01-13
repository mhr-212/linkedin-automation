"""
Management command to authenticate with LinkedIn OAuth.
"""
from django.core.management.base import BaseCommand
from posts.linkedin_client import LinkedInClient
import webbrowser
import logging

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = 'Authenticate with LinkedIn OAuth and save access tokens'

    def add_arguments(self, parser):
        parser.add_argument(
            '--no-browser',
            action='store_true',
            help='Don\'t automatically open browser, just print the URL',
        )

    def handle(self, *args, **options):
        """
        Run the authentication flow.
        """
        self.stdout.write(self.style.SUCCESS('=== LinkedIn OAuth Authentication ===\n'))
        
        client = LinkedInClient()
        
        # Check if credentials are configured
        if not client.client_id or not client.client_secret:
            self.stdout.write(self.style.ERROR(
                'Error: LinkedIn credentials not configured!\n'
                'Please set LINKEDIN_CLIENT_ID and LINKEDIN_CLIENT_SECRET in your .env file.'
            ))
            return
        
        # Generate authorization URL
        auth_url = client.get_authorization_url()
        
        self.stdout.write(self.style.WARNING(
            'Step 1: Authorize the application\n'
            'You will be redirected to LinkedIn to authorize this application.\n'
        ))
        
        self.stdout.write(f'Authorization URL:\n{auth_url}\n')
        
        # Open browser if not disabled
        if not options['no_browser']:
            self.stdout.write('Opening browser...\n')
            webbrowser.open(auth_url)
        
        self.stdout.write(self.style.WARNING(
            '\nStep 2: Complete authorization in your browser\n'
            'After authorizing, you will be redirected to http://localhost:8000/auth/callback\n'
        ))
        
        self.stdout.write(self.style.WARNING(
            '\nStep 3: Start Django development server\n'
            'In another terminal, run: python manage.py runserver\n'
            'This is needed to receive the OAuth callback.\n'
        ))
        
        self.stdout.write(self.style.SUCCESS(
            '\nOnce you see "Authentication Successful" in your browser,\n'
            'your access token will be saved to the .env file.\n'
        ))
        
        self.stdout.write(self.style.SUCCESS(
            '\nAfter authentication, you can test it with:\n'
            'python manage.py test_auth\n'
        ))
