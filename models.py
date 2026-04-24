from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    email = db.Column(db.String(120))
    display_name = db.Column(db.String(100))
    role = db.Column(db.String(20), default='user')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    
    # Relationships
    detections = db.relationship('DetectionHistory', backref='user', lazy=True, cascade='all, delete-orphan')
    reports = db.relationship('ReportedMessage', backref='user', lazy=True, cascade='all, delete-orphan')
    social_profiles = db.relationship('SocialProfile', backref='user', lazy=True, cascade='all, delete-orphan')
    social_comments = db.relationship('SocialComment', backref='user', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'display_name': self.display_name,
            'role': self.role,
            'created_at': self.created_at.strftime("%Y-%m-%d %H:%M:%S"),
            'connected_platforms': [p.platform for p in self.social_profiles]
        }

class SocialProfile(db.Model):
    __tablename__ = 'social_profiles'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    platform = db.Column(db.String(50), nullable=False) # 'youtube', 'instagram', 'twitter'
    platform_user_id = db.Column(db.String(100))
    handle = db.Column(db.String(100))
    access_token = db.Column(db.String(500))
    refresh_token = db.Column(db.String(500))
    token_expiry = db.Column(db.DateTime)
    is_active = db.Column(db.Boolean, default=True)
    last_sync = db.Column(db.DateTime)

class SocialComment(db.Model):
    __tablename__ = 'social_comments'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    platform = db.Column(db.String(50), nullable=False)
    external_id = db.Column(db.String(100)) # ID from the platform
    author = db.Column(db.String(100))
    text = db.Column(db.Text, nullable=False)
    classification = db.Column(db.String(50)) # Safe, Offensive, etc.
    threat_level = db.Column(db.String(20)) # Low, Medium, High
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    is_reported = db.Column(db.Boolean, default=False)

    def to_dict(self):
        return {
            'id': self.id,
            'platform': self.platform,
            'author': self.author,
            'text': self.text,
            'classification': self.classification,
            'timestamp': self.timestamp.strftime("%Y-%m-%d %H:%M:%S")
        }

class DetectionHistory(db.Model):
    __tablename__ = 'detection_history'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    text = db.Column(db.Text, nullable=False)
    result = db.Column(db.String(50), nullable=False)
    confidence = db.Column(db.Float)
    sentiment = db.Column(db.String(50))
    language = db.Column(db.String(50))
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'text': self.text,
            'result': self.result,
            'confidence': self.confidence,
            'sentiment': self.sentiment,
            'language': self.language,
            'timestamp': self.timestamp.strftime("%Y-%m-%d %H:%M:%S"),
            'user': self.user.username if self.user else 'anonymous'
        }

class ReportedMessage(db.Model):
    __tablename__ = 'reported_messages'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    text = db.Column(db.Text, nullable=False)
    result = db.Column(db.String(50))
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'text': self.text,
            'result': self.result,
            'timestamp': self.timestamp.strftime("%H:%M:%S")
        }

class OffensiveWord(db.Model):
    __tablename__ = 'offensive_words'
    
    id = db.Column(db.Integer, primary_key=True)
    word = db.Column(db.String(100), unique=True, nullable=False)
    count = db.Column(db.Integer, default=0)
    
    def to_dict(self):
        return {
            'word': self.word,
            'count': self.count
        }
