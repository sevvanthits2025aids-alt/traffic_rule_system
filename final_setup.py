#!/usr/bin/env python3
"""
Flask Backend Structure Generator
Run this script to create the complete Flask authentication backend structure.
"""

import os
import sys
from pathlib import Path

def create_directory_structure():
    """Create all necessary directories and files"""
    
    base_path = Path(r"C:\Users\Sevvanthi\Desktop\RS_FOLDER\backend")
    
    # Create directories
    directories = [
        base_path,
        base_path / "models",
        base_path / "utils",
        base_path / "routes",
        base_path / "middleware",
    ]
    
    print("=" * 70)
    print("Flask Authentication Backend Setup")
    print("=" * 70)
    print()
    
    # Create directories
    for directory in directories:
        directory.mkdir(parents=True, exist_ok=True)
        print(f"✓ Directory created: {directory}")
    
    print()
    print("=" * 70)
    print(f"✓ All directories created at: {base_path}")
    print("=" * 70)
    print()
    
    # File contents dictionary
    files = {
        "__init__.py": "",
        
        "requirements.txt": """Flask==2.3.3
Flask-JWT-Extended==4.5.2
Flask-CORS==4.0.0
Flask-SQLAlchemy==3.0.5
SQLAlchemy==2.0.21
bcrypt==4.0.1
python-dotenv==1.0.0
Werkzeug==2.3.7
PyJWT==2.8.0
""",
        
        ".env": """FLASK_ENV=development
FLASK_APP=app.py
SECRET_KEY=dev-secret-key-change-in-production
DATABASE_URL=sqlite:///traffic_auth.db
JWT_SECRET_KEY=jwt-secret-key-change-in-production
JWT_ACCESS_TOKEN_EXPIRES=900
JWT_REFRESH_TOKEN_EXPIRES=2592000
CORS_ORIGINS=http://localhost:3000,http://localhost:5173
""",
        
        "config.py": """import os
from datetime import timedelta
from dotenv import load_dotenv

load_dotenv()

class Config:
    \"\"\"Base configuration\"\"\"
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key')
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL', 'sqlite:///traffic_auth.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # JWT Configuration
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'jwt-secret-key')
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(seconds=int(os.getenv('JWT_ACCESS_TOKEN_EXPIRES', 900)))
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(seconds=int(os.getenv('JWT_REFRESH_TOKEN_EXPIRES', 2592000)))
    
    # CORS Configuration
    CORS_ORIGINS = os.getenv('CORS_ORIGINS', 'http://localhost:3000,http://localhost:5173').split(',')

class DevelopmentConfig(Config):
    \"\"\"Development configuration\"\"\"
    DEBUG = True

class ProductionConfig(Config):
    \"\"\"Production configuration\"\"\"
    DEBUG = False

class TestingConfig(Config):
    \"\"\"Testing configuration\"\"\"
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'

config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}
""",
        
        "database.py": """from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class BaseModel(db.Model):
    \"\"\"Base model with common fields\"\"\"
    __abstract__ = True
    
    id = db.Column(db.Integer, primary_key=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    def to_dict(self):
        \"\"\"Convert model to dictionary\"\"\"
        return {
            'id': self.id,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
""",
        
        "app.py": """import os
from flask import Flask
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from config import config
from database import db

def create_app(config_name=None):
    \"\"\"Application factory function\"\"\"
    if config_name is None:
        config_name = os.getenv('FLASK_ENV', 'development')
    
    app = Flask(__name__)
    
    # Load configuration
    app.config.from_object(config[config_name])
    
    # Initialize extensions
    db.init_app(app)
    JWTManager(app)
    CORS(app, origins=app.config['CORS_ORIGINS'])
    
    # Create database tables
    with app.app_context():
        db.create_all()
    
    # Register blueprints
    from routes.auth_routes import auth_bp
    from routes.profile_routes import profile_bp
    from routes.admin_routes import admin_bp
    
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(profile_bp, url_prefix='/api/profile')
    app.register_blueprint(admin_bp, url_prefix='/api/admin')
    
    # Error handlers
    @app.errorhandler(404)
    def not_found(error):
        return {'error': 'Not found'}, 404
    
    @app.errorhandler(500)
    def server_error(error):
        return {'error': 'Server error'}, 500
    
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)
""",
        
        "models/__init__.py": """from .user_model import User

__all__ = ['User']
""",
        
        "models/user_model.py": """from database import db, BaseModel
from datetime import datetime
import bcrypt

class User(BaseModel):
    \"\"\"User model\"\"\"
    __tablename__ = 'users'
    
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    first_name = db.Column(db.String(80))
    last_name = db.Column(db.String(80))
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    is_admin = db.Column(db.Boolean, default=False, nullable=False)
    last_login = db.Column(db.DateTime)
    
    def set_password(self, password):
        \"\"\"Hash and set password\"\"\"
        salt = bcrypt.gensalt()
        self.password_hash = bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')
    
    def verify_password(self, password):
        \"\"\"Verify password against hash\"\"\"
        return bcrypt.checkpw(password.encode('utf-8'), self.password_hash.encode('utf-8'))
    
    def to_dict(self):
        \"\"\"Convert model to dictionary\"\"\"
        base_dict = super().to_dict()
        base_dict.update({
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'is_active': self.is_active,
            'is_admin': self.is_admin,
            'last_login': self.last_login.isoformat() if self.last_login else None
        })
        return base_dict
    
    def __repr__(self):
        return f'<User {self.username}>'
""",
        
        "utils/__init__.py": """from .password_utils import hash_password, verify_password
from .validators import validate_email, validate_username, validate_password

__all__ = ['hash_password', 'verify_password', 'validate_email', 'validate_username', 'validate_password']
""",
        
        "utils/password_utils.py": """import bcrypt

def hash_password(password):
    \"\"\"Hash a password using bcrypt\"\"\"
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')

def verify_password(password, password_hash):
    \"\"\"Verify password against hash\"\"\"
    return bcrypt.checkpw(password.encode('utf-8'), password_hash.encode('utf-8'))
""",
        
        "utils/validators.py": """import re
from functools import wraps
from flask import request, jsonify

def validate_email(email):
    \"\"\"Validate email format\"\"\"
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_username(username):
    \"\"\"Validate username format (alphanumeric and underscore, 3-20 chars)\"\"\"
    if not username or len(username) < 3 or len(username) > 20:
        return False
    pattern = r'^[a-zA-Z0-9_]+$'
    return re.match(pattern, username) is not None

def validate_password(password):
    \"\"\"Validate password strength (min 8 chars, at least 1 uppercase, 1 lowercase, 1 digit)\"\"\"
    if not password or len(password) < 8:
        return False
    
    has_uppercase = re.search(r'[A-Z]', password) is not None
    has_lowercase = re.search(r'[a-z]', password) is not None
    has_digit = re.search(r'\\d', password) is not None
    
    return has_uppercase and has_lowercase and has_digit

def require_json(f):
    \"\"\"Decorator to require JSON content type\"\"\"
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not request.is_json:
            return jsonify({'error': 'Content-Type must be application/json'}), 400
        return f(*args, **kwargs)
    return decorated_function
""",
        
        "routes/__init__.py": """from .auth_routes import auth_bp
from .profile_routes import profile_bp
from .admin_routes import admin_bp

__all__ = ['auth_bp', 'profile_bp', 'admin_bp']
""",
        
        "routes/auth_routes.py": open("../build_backend.py").read() if Path("../build_backend.py").exists() else "# Auth routes placeholder",
        
        "middleware/__init__.py": """from .jwt_middleware import admin_required

__all__ = ['admin_required']
""",
        
        "middleware/jwt_middleware.py": """from functools import wraps
from flask import jsonify
from flask_jwt_extended import get_jwt_identity
from models.user_model import User

def admin_required(f):
    \"\"\"Decorator to check if user is admin\"\"\"
    @wraps(f)
    def decorated_function(*args, **kwargs):
        try:
            user_id = get_jwt_identity()
            user = User.query.get(user_id)
            
            if not user:
                return jsonify({'error': 'User not found'}), 404
            
            if not user.is_admin:
                return jsonify({'error': 'Admin privileges required'}), 403
            
            return f(*args, **kwargs)
        
        except Exception as e:
            return jsonify({'error': str(e)}), 401
    
    return decorated_function
""",
    }
    
    # Create files
    files_created = 0
    for filepath_str, content in files.items():
        filepath = base_path / filepath_str
        try:
            filepath.parent.mkdir(parents=True, exist_ok=True)
            filepath.write_text(content, encoding='utf-8')
            files_created += 1
            print(f"✓ Created: {filepath_str}")
        except Exception as e:
            print(f"✗ Error creating {filepath_str}: {e}")
    
    print()
    print("=" * 70)
    print(f"✓ Successfully created {files_created} files")
    print("=" * 70)
    print()
    print("Next steps:")
    print(f"  1. cd {base_path}")
    print(f"  2. python -m venv venv")
    print(f"  3. venv\\Scripts\\activate")
    print(f"  4. pip install -r requirements.txt")
    print(f"  5. python app.py")
    print()

if __name__ == "__main__":
    try:
        create_directory_structure()
        print("✓ Flask backend structure created successfully!")
        sys.exit(0)
    except Exception as e:
        print(f"✗ Error: {e}")
        sys.exit(1)
