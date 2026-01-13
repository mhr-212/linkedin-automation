"""
LinkedIn API client for OAuth authentication and posting.
"""
import requests
import logging
from urllib.parse import urlencode
from django.conf import settings
import os
from pathlib import Path

logger = logging.getLogger(__name__)


class LinkedInClient:
    """
    Client for interacting with LinkedIn API.
    Handles OAuth flow and posting content.
    """
    
    def __init__(self):
        self.client_id = settings.LINKEDIN_CLIENT_ID
        self.client_secret = settings.LINKEDIN_CLIENT_SECRET
        self.redirect_uri = settings.LINKEDIN_REDIRECT_URI
        self.access_token = settings.LINKEDIN_ACCESS_TOKEN
        self.refresh_token = settings.LINKEDIN_REFRESH_TOKEN
        
    def get_authorization_url(self, state='random_state_string'):
        """
        Generate LinkedIn OAuth authorization URL.
        
        Args:
            state: Random string for CSRF protection
            
        Returns:
            Authorization URL to redirect user to
        """
        params = {
            'response_type': 'code',
            'client_id': self.client_id,
            'redirect_uri': self.redirect_uri,
            'state': state,
            'scope': 'openid profile email w_member_social',
        }
        
        url = f"{settings.LINKEDIN_AUTHORIZATION_URL}?{urlencode(params)}"
        return url
    
    def exchange_code_for_token(self, code):
        """
        Exchange authorization code for access token.
        
        Args:
            code: Authorization code from OAuth callback
            
        Returns:
            dict with access_token, expires_in, refresh_token
        """
        try:
            data = {
                'grant_type': 'authorization_code',
                'code': code,
                'redirect_uri': self.redirect_uri,
                'client_id': self.client_id,
                'client_secret': self.client_secret,
            }
            
            response = requests.post(
                settings.LINKEDIN_ACCESS_TOKEN_URL,
                data=data,
                headers={'Content-Type': 'application/x-www-form-urlencoded'}
            )
            response.raise_for_status()
            
            token_data = response.json()
            logger.info("Successfully exchanged code for access token")
            
            # Save tokens to .env file
            self._save_tokens_to_env(
                token_data.get('access_token'),
                token_data.get('refresh_token')
            )
            
            return token_data
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error exchanging code for token: {e}")
            raise
    
    def refresh_access_token(self):
        """
        Refresh the access token using refresh token.
        
        Returns:
            dict with new access_token
        """
        try:
            data = {
                'grant_type': 'refresh_token',
                'refresh_token': self.refresh_token,
                'client_id': self.client_id,
                'client_secret': self.client_secret,
            }
            
            response = requests.post(
                settings.LINKEDIN_ACCESS_TOKEN_URL,
                data=data,
                headers={'Content-Type': 'application/x-www-form-urlencoded'}
            )
            response.raise_for_status()
            
            token_data = response.json()
            logger.info("Successfully refreshed access token")
            
            # Save new tokens
            self._save_tokens_to_env(
                token_data.get('access_token'),
                token_data.get('refresh_token', self.refresh_token)
            )
            
            self.access_token = token_data.get('access_token')
            return token_data
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error refreshing token: {e}")
            raise
    
    def get_user_profile(self):
        """
        Get the authenticated user's LinkedIn profile.
        
        Returns:
            dict with user profile data including 'sub' (user ID)
        """
        try:
            headers = {
                'Authorization': f'Bearer {self.access_token}',
                'Content-Type': 'application/json',
            }
            
            response = requests.get(
                'https://api.linkedin.com/v2/userinfo',
                headers=headers
            )
            response.raise_for_status()
            
            profile = response.json()
            logger.info(f"Successfully retrieved profile for user: {profile.get('sub')}")
            return profile
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error getting user profile: {e}")
            if e.response and e.response.status_code == 401:
                # Token might be expired, try refreshing
                logger.info("Access token might be expired, attempting refresh...")
                self.refresh_access_token()
                # Retry the request
                return self.get_user_profile()
            raise
    
    def create_post(self, text, visibility='PUBLIC'):
        """
        Create a post on LinkedIn.
        
        Args:
            text: Post content (text)
            visibility: Post visibility (PUBLIC, CONNECTIONS, LOGGED_IN)
            
        Returns:
            dict with post data including post ID
        """
        try:
            # First get the user's profile to get their URN
            profile = self.get_user_profile()
            author_urn = f"urn:li:person:{profile['sub']}"
            
            # Prepare post data using UGC Post API
            post_data = {
                "author": author_urn,
                "lifecycleState": "PUBLISHED",
                "specificContent": {
                    "com.linkedin.ugc.ShareContent": {
                        "shareCommentary": {
                            "text": text
                        },
                        "shareMediaCategory": "NONE"
                    }
                },
                "visibility": {
                    "com.linkedin.ugc.MemberNetworkVisibility": visibility
                }
            }
            
            headers = {
                'Authorization': f'Bearer {self.access_token}',
                'Content-Type': 'application/json',
                'X-Restli-Protocol-Version': '2.0.0',
            }
            
            response = requests.post(
                f"{settings.LINKEDIN_API_BASE_URL}/ugcPosts",
                json=post_data,
                headers=headers
            )
            response.raise_for_status()
            
            post_result = response.json()
            post_id = post_result.get('id', '')
            logger.info(f"Successfully created post with ID: {post_id}")
            
            return post_result
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error creating post: {e}")
            if hasattr(e, 'response') and e.response is not None:
                logger.error(f"Response content: {e.response.text}")
            
            if e.response and e.response.status_code == 401:
                # Token might be expired
                logger.info("Access token might be expired, attempting refresh...")
                self.refresh_access_token()
                # Retry once
                return self.create_post(text, visibility)
            raise
    
    def _save_tokens_to_env(self, access_token, refresh_token=None):
        """
        Save tokens to .env file.
        
        Args:
            access_token: LinkedIn access token
            refresh_token: LinkedIn refresh token (optional)
        """
        try:
            env_path = Path(settings.BASE_DIR) / '.env'
            
            # Read existing .env content
            if env_path.exists():
                with open(env_path, 'r') as f:
                    lines = f.readlines()
            else:
                lines = []
            
            # Update or add token lines
            new_lines = []
            access_token_updated = False
            refresh_token_updated = False
            
            for line in lines:
                if line.startswith('LINKEDIN_ACCESS_TOKEN='):
                    new_lines.append(f'LINKEDIN_ACCESS_TOKEN={access_token}\n')
                    access_token_updated = True
                elif line.startswith('LINKEDIN_REFRESH_TOKEN=') and refresh_token:
                    new_lines.append(f'LINKEDIN_REFRESH_TOKEN={refresh_token}\n')
                    refresh_token_updated = True
                else:
                    new_lines.append(line)
            
            # Add if not found
            if not access_token_updated:
                new_lines.append(f'LINKEDIN_ACCESS_TOKEN={access_token}\n')
            if refresh_token and not refresh_token_updated:
                new_lines.append(f'LINKEDIN_REFRESH_TOKEN={refresh_token}\n')
            
            # Write back to .env
            with open(env_path, 'w') as f:
                f.writelines(new_lines)
            
            logger.info("Successfully saved tokens to .env file")
            
            # Update current instance
            self.access_token = access_token
            if refresh_token:
                self.refresh_token = refresh_token
                
        except Exception as e:
            logger.error(f"Error saving tokens to .env: {e}")
            raise
