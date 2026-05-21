#!/usr/bin/env python3
"""Create Flask backend directory structure and files"""

import os
import sys

def create_directory_structure():
    base_path = r"C:\Users\Sevvanthi\Desktop\RS_FOLDER\backend"
    
    # Define all directories
    directories = [
        base_path,
        os.path.join(base_path, "models"),
        os.path.join(base_path, "utils"),
        os.path.join(base_path, "routes"),
        os.path.join(base_path, "middleware"),
    ]
    
    # Create directories
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"✓ Created directory: {directory}")
    
    # Define file contents
    files_content = {
        os.path.join(base_path, "__init__.py"): "",
        
        os.path.join(base_path, "requirements.txt"): """Flask==2.3.3
Flask-JWT-Extended==4.5.2
Flask-CORS==4.0.0
Flask-SQLAlchemy==3.0.5
SQLAlchemy==2.0.21
bcrypt==4.0.1
python-dotenv==1.0.0
Werkzeug==2.3.7
PyJWT==2.8.0
""",
        
        os.path.join(base_path, ".env"): """FLASK_ENV=development
FLASK_APP=app.py
SECRET_KEY=dev-secret-key-change-in-production
DATABASE_URL=sqlite:///traffic_auth.db
JWT_SECRET_KEY=jwt-secret-key-change-in-production
JWT_ACCESS_TOKEN_EXPIRES=900
JWT_REFRESH_TOKEN_EXPIRES=2592000
CORS_ORIGINS=http://localhost:3000,http://localhost:5173
""",
        
        os.path.join(base_path, "config.py"): """import os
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
        
        os.path.join(base_path, "database.py"): """from flask_sqlalchemy import SQLAlchemy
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
        
        os.path.join(base_path, "app.py"): """import os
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
        
        os.path.join(base_path, "models", "__init__.py"): """from .user_model import User

__all__ = ['User']
""",
        
        os.path.join(base_path, "models", "user_model.py"): """from database import db, BaseModel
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
        
        os.path.join(base_path, "utils", "__init__.py"): """from .password_utils import hash_password, verify_password
from .validators import validate_email, validate_username, validate_password

__all__ = ['hash_password', 'verify_password', 'validate_email', 'validate_username', 'validate_password']
""",
        
        os.path.join(base_path, "utils", "password_utils.py"): """import bcrypt

def hash_password(password):
    \"\"\"Hash a password using bcrypt\"\"\"
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')

def verify_password(password, password_hash):
    \"\"\"Verify password against hash\"\"\"
    return bcrypt.checkpw(password.encode('utf-8'), password_hash.encode('utf-8'))
""",
        
        os.path.join(base_path, "utils", "validators.py"): """import re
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
        
        os.path.join(base_path, "routes", "__init__.py"): """from .auth_routes import auth_bp
from .profile_routes import profile_bp
from .admin_routes import admin_bp

__all__ = ['auth_bp', 'profile_bp', 'admin_bp']
""",
        
        os.path.join(base_path, "routes", "auth_routes.py"): """from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, create_refresh_token, jwt_required, get_jwt_identity
from database import db
from models.user_model import User
from utils.validators import validate_email, validate_username, validate_password, require_json
from datetime import datetime

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['POST'])
@require_json
def register():
    \"\"\"Register a new user\"\"\"
    try:
        data = request.get_json()
        
        # Validate input
        username = data.get('username', '').strip()
        email = data.get('email', '').strip()
        password = data.get('password', '')
        
        if not validate_username(username):
            return jsonify({'error': 'Invalid username format'}), 400
        
        if not validate_email(email):
            return jsonify({'error': 'Invalid email format'}), 400
        
        if not validate_password(password):
            return jsonify({'error': 'Password must be at least 8 characters with uppercase, lowercase, and digit'}), 400
        
        # Check if user exists
        if User.query.filter_by(username=username).first():
            return jsonify({'error': 'Username already exists'}), 409
        
        if User.query.filter_by(email=email).first():
            return jsonify({'error': 'Email already exists'}), 409
        
        # Create new user
        user = User(username=username, email=email)
        user.set_password(password)
        
        db.session.add(user)
        db.session.commit()
        
        return jsonify({
            'message': 'User registered successfully',
            'user': user.to_dict()
        }), 201
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/login', methods=['POST'])
@require_json
def login():
    \"\"\"Login user\"\"\"
    try:
        data = request.get_json()
        
        username = data.get('username', '').strip()
        password = data.get('password', '')
        
        if not username or not password:
            return jsonify({'error': 'Username and password required'}), 400
        
        user = User.query.filter_by(username=username).first()
        
        if not user or not user.verify_password(password):
            return jsonify({'error': 'Invalid credentials'}), 401
        
        if not user.is_active:
            return jsonify({'error': 'User account is inactive'}), 403
        
        # Update last login
        user.last_login = datetime.utcnow()
        db.session.commit()
        
        # Create tokens
        access_token = create_access_token(identity=user.id)
        refresh_token = create_refresh_token(identity=user.id)
        
        return jsonify({
            'message': 'Login successful',
            'access_token': access_token,
            'refresh_token': refresh_token,
            'user': user.to_dict()
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/refresh', methods=['POST'])
@jwt_required(refresh=True)
def refresh():
    \"\"\"Refresh access token\"\"\"
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user or not user.is_active:
            return jsonify({'error': 'User not found or inactive'}), 401
        
        access_token = create_access_token(identity=user.id)
        
        return jsonify({
            'access_token': access_token
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/verify', methods=['GET'])
@jwt_required()
def verify():
    \"\"\"Verify JWT token\"\"\"
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        return jsonify({
            'message': 'Token valid',
            'user': user.to_dict()
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 401
""",
        
        os.path.join(base_path, "routes", "profile_routes.py"): """from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from database import db
from models.user_model import User
from utils.validators import validate_email, require_json

profile_bp = Blueprint('profile', __name__)

@profile_bp.route('/', methods=['GET'])
@jwt_required()
def get_profile():
    \"\"\"Get current user profile\"\"\"
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        return jsonify(user.to_dict()), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@profile_bp.route('/', methods=['PUT'])
@jwt_required()
@require_json
def update_profile():
    \"\"\"Update user profile\"\"\"
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        data = request.get_json()
        
        # Update allowed fields
        if 'first_name' in data:
            user.first_name = data['first_name']
        
        if 'last_name' in data:
            user.last_name = data['last_name']
        
        if 'email' in data:
            email = data['email'].strip()
            if not validate_email(email):
                return jsonify({'error': 'Invalid email format'}), 400
            
            # Check if email is already in use
            existing_user = User.query.filter_by(email=email).first()
            if existing_user and existing_user.id != user.id:
                return jsonify({'error': 'Email already in use'}), 409
            
            user.email = email
        
        db.session.commit()
        
        return jsonify({
            'message': 'Profile updated successfully',
            'user': user.to_dict()
        }), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@profile_bp.route('/change-password', methods=['POST'])
@jwt_required()
@require_json
def change_password():
    \"\"\"Change user password\"\"\"
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        data = request.get_json()
        old_password = data.get('old_password', '')
        new_password = data.get('new_password', '')
        
        if not old_password or not new_password:
            return jsonify({'error': 'Old and new password required'}), 400
        
        # Verify old password
        if not user.verify_password(old_password):
            return jsonify({'error': 'Invalid old password'}), 401
        
        # Set new password
        user.set_password(new_password)
        db.session.commit()
        
        return jsonify({'message': 'Password changed successfully'}), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
""",
        
        os.path.join(base_path, "routes", "admin_routes.py"): """from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from database import db
from models.user_model import User
from middleware.jwt_middleware import admin_required

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/users', methods=['GET'])
@jwt_required()
@admin_required
def get_all_users():
    \"\"\"Get all users (admin only)\"\"\"
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        
        pagination = User.query.paginate(page=page, per_page=per_page)
        
        return jsonify({
            'total': pagination.total,
            'pages': pagination.pages,
            'current_page': page,
            'users': [user.to_dict() for user in pagination.items]
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/users/<int:user_id>', methods=['GET'])
@jwt_required()
@admin_required
def get_user(user_id):
    \"\"\"Get specific user (admin only)\"\"\"
    try:
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        return jsonify(user.to_dict()), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/users/<int:user_id>/toggle-active', methods=['PUT'])
@jwt_required()
@admin_required
def toggle_user_active(user_id):
    \"\"\"Toggle user active status (admin only)\"\"\"
    try:
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        user.is_active = not user.is_active
        db.session.commit()
        
        return jsonify({
            'message': f'User is now {"active" if user.is_active else "inactive"}',
            'user': user.to_dict()
        }), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/users/<int:user_id>/toggle-admin', methods=['PUT'])
@jwt_required()
@admin_required
def toggle_user_admin(user_id):
    \"\"\"Toggle user admin status (admin only)\"\"\"
    try:
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        user.is_admin = not user.is_admin
        db.session.commit()
        
        return jsonify({
            'message': f'User is now {"admin" if user.is_admin else "not admin"}',
            'user': user.to_dict()
        }), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/users/<int:user_id>', methods=['DELETE'])
@jwt_required()
@admin_required
def delete_user(user_id):
    \"\"\"Delete user (admin only)\"\"\"
    try:
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        db.session.delete(user)
        db.session.commit()
        
        return jsonify({'message': 'User deleted successfully'}), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
""",
        
        os.path.join(base_path, "middleware", "__init__.py"): """from .jwt_middleware import admin_required

__all__ = ['admin_required']
""",
        
        os.path.join(base_path, "middleware", "jwt_middleware.py"): """from functools import wraps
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
    
    # Create all files
    file_count = 0
    for filepath, content in files_content.items():
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            file_count += 1
            print(f"✓ Created file: {filepath}")
        except Exception as e:
            print(f"✗ Failed to create {filepath}: {e}")
    
    print(f"\n{'='*60}")
    print(f"✓ Successfully created {file_count} files and {len(directories)} directories")
    print(f"{'='*60}")
    print(f"\nFlask backend structure created at:")
    print(f"  {base_path}")
    print(f"\nNext steps:")
    print(f"  1. cd {base_path}")
    print(f"  2. python -m venv venv")
    print(f"  3. venv\\Scripts\\activate")
    print(f"  4. pip install -r requirements.txt")
    print(f"  5. python app.py")

if __name__ == "__main__":
    create_directory_structure()
