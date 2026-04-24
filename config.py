import os

class Config:
    # Flask Settings
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'cyberguard-secret-key-2026'
    SQLALCHEMY_DATABASE_URI = 'sqlite:///cyberguard.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # OAuth Placeholders - Replace with real credentials from Dev Portals
    # YouTube (Google Cloud Console)
    GOOGLE_CLIENT_ID = os.environ.get('GOOGLE_CLIENT_ID') or 'YOUR_GOOGLE_CLIENT_ID.apps.googleusercontent.com'
    GOOGLE_CLIENT_SECRET = os.environ.get('GOOGLE_CLIENT_SECRET') or 'YOUR_GOOGLE_CLIENT_SECRET'
    
    # Instagram (Meta for Developers)
    META_APP_ID = os.environ.get('META_APP_ID') or 'YOUR_META_APP_ID'
    META_APP_SECRET = os.environ.get('META_APP_SECRET') or 'YOUR_META_APP_SECRET'
    
    # Redirect URIs (Must match Dev Portal settings)
    YOUTUBE_REDIRECT_URI = 'http://localhost:5000/auth/youtube/callback'
    INSTAGRAM_REDIRECT_URI = 'http://localhost:5000/auth/instagram/callback'
