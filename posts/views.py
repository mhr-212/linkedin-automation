from django.shortcuts import render
from django.http import HttpResponse
from .linkedin_client import LinkedInClient
import logging

logger = logging.getLogger(__name__)


def oauth_callback(request):
    """
    Handle OAuth callback from LinkedIn.
    This view receives the authorization code and exchanges it for tokens.
    """
    code = request.GET.get('code')
    state = request.GET.get('state')
    error = request.GET.get('error')
    
    if error:
        logger.error(f"OAuth error: {error}")
        return HttpResponse(f"OAuth Error: {error}", status=400)
    
    if not code:
        return HttpResponse("No authorization code provided", status=400)
    
    try:
        client = LinkedInClient()
        token_data = client.exchange_code_for_token(code)
        
        return HttpResponse("""
            <html>
                <head><title>LinkedIn Authentication Successful</title></head>
                <body style="font-family: Arial, sans-serif; text-align: center; padding: 50px;">
                    <h1 style="color: #0077B5;">✅ Authentication Successful!</h1>
                    <p>Your LinkedIn account has been successfully connected.</p>
                    <p>You can close this window and return to your terminal.</p>
                    <p style="color: #666; margin-top: 30px;">Access token has been saved to your .env file.</p>
                </body>
            </html>
        """)
        
    except Exception as e:
        logger.error(f"Error in OAuth callback: {e}")
        error_details = str(e)
        
        # Try to get more details from the response if available
        if hasattr(e, 'response') and e.response is not None:
            try:
                error_json = e.response.json()
                error_details = f"{e}\n\nLinkedIn Response: {error_json}"
            except:
                error_details = f"{e}\n\nResponse Text: {e.response.text}"
        
        return HttpResponse(f"""
            <html>
                <head><title>Authentication Error</title></head>
                <body style="font-family: Arial, sans-serif; padding: 50px;">
                    <h1 style="color: red;">❌ Authentication Failed</h1>
                    <p><strong>Error:</strong> {error_details}</p>
                    <hr>
                    <h3>Common Solutions:</h3>
                    <ul style="text-align: left; max-width: 600px; margin: 0 auto;">
                        <li>The authorization code expired (try again immediately)</li>
                        <li>Code was already used (can only use once - try authenticating again)</li>
                        <li>Redirect URI mismatch (check .env file has correct port)</li>
                    </ul>
                    <p style="margin-top: 30px;"><a href="javascript:history.back()">Go Back</a></p>
                </body>
            </html>
        """, status=500)
