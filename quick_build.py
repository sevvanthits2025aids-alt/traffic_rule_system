import os
import pathlib

base = pathlib.Path(r"C:\Users\Sevvanthi\Desktop\RS_FOLDER\backend")
dirs = [base, base/"models", base/"utils", base/"routes", base/"middleware"]
for d in dirs:
    d.mkdir(exist_ok=True)

files = {
    "__init__.py": "",
    "requirements.txt": "Flask==2.3.3\nFlask-JWT-Extended==4.5.2\nFlask-CORS==4.0.0\nFlask-SQLAlchemy==3.0.5\nSQLAlchemy==2.0.21\nbcrypt==4.0.1\npython-dotenv==1.0.0\nWerkzeug==2.3.7\nPyJWT==2.8.0\n",
    ".env": "FLASK_ENV=development\nFLASK_APP=app.py\nSECRET_KEY=dev-secret-key-change-in-production\nDATABASE_URL=sqlite:///traffic_auth.db\nJWT_SECRET_KEY=jwt-secret-key-change-in-production\nJWT_ACCESS_TOKEN_EXPIRES=900\nJWT_REFRESH_TOKEN_EXPIRES=2592000\nCORS_ORIGINS=http://localhost:3000,http://localhost:5173\n",
    "config.py": "import os\nfrom datetime import timedelta\nfrom dotenv import load_dotenv\n\nload_dotenv()\n\nclass Config:\n    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key')\n    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL', 'sqlite:///traffic_auth.db')\n    SQLALCHEMY_TRACK_MODIFICATIONS = False\n    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'jwt-secret-key')\n    JWT_ACCESS_TOKEN_EXPIRES = timedelta(seconds=int(os.getenv('JWT_ACCESS_TOKEN_EXPIRES', 900)))\n    JWT_REFRESH_TOKEN_EXPIRES = timedelta(seconds=int(os.getenv('JWT_REFRESH_TOKEN_EXPIRES', 2592000)))\n    CORS_ORIGINS = os.getenv('CORS_ORIGINS', 'http://localhost:3000,http://localhost:5173').split(',')\n\nclass DevelopmentConfig(Config):\n    DEBUG = True\n\nclass ProductionConfig(Config):\n    DEBUG = False\n\nclass TestingConfig(Config):\n    TESTING = True\n    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'\n\nconfig = {'development': DevelopmentConfig, 'production': ProductionConfig, 'testing': TestingConfig, 'default': DevelopmentConfig}\n",
    "database.py": "from flask_sqlalchemy import SQLAlchemy\nfrom datetime import datetime\n\ndb = SQLAlchemy()\n\nclass BaseModel(db.Model):\n    __abstract__ = True\n    id = db.Column(db.Integer, primary_key=True)\n    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)\n    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)\n    \n    def to_dict(self):\n        return {'id': self.id, 'created_at': self.created_at.isoformat() if self.created_at else None, 'updated_at': self.updated_at.isoformat() if self.updated_at else None}\n",
    "app.py": "import os\nfrom flask import Flask\nfrom flask_cors import CORS\nfrom flask_jwt_extended import JWTManager\nfrom config import config\nfrom database import db\n\ndef create_app(config_name=None):\n    if config_name is None:\n        config_name = os.getenv('FLASK_ENV', 'development')\n    app = Flask(__name__)\n    app.config.from_object(config[config_name])\n    db.init_app(app)\n    JWTManager(app)\n    CORS(app, origins=app.config['CORS_ORIGINS'])\n    with app.app_context():\n        db.create_all()\n    from routes.auth_routes import auth_bp\n    from routes.profile_routes import profile_bp\n    from routes.admin_routes import admin_bp\n    app.register_blueprint(auth_bp, url_prefix='/api/auth')\n    app.register_blueprint(profile_bp, url_prefix='/api/profile')\n    app.register_blueprint(admin_bp, url_prefix='/api/admin')\n    return app\n\nif __name__ == '__main__':\n    app = create_app()\n    app.run(debug=True)\n",
}

for name, content in files.items():
    (base / name).write_text(content)

# Create models files
(base / "models" / "__init__.py").write_text("from .user_model import User\n\n__all__ = ['User']\n")
(base / "models" / "user_model.py").write_text("from database import db, BaseModel\nfrom datetime import datetime\nimport bcrypt\n\nclass User(BaseModel):\n    __tablename__ = 'users'\n    username = db.Column(db.String(80), unique=True, nullable=False, index=True)\n    email = db.Column(db.String(120), unique=True, nullable=False, index=True)\n    password_hash = db.Column(db.String(255), nullable=False)\n    first_name = db.Column(db.String(80))\n    last_name = db.Column(db.String(80))\n    is_active = db.Column(db.Boolean, default=True, nullable=False)\n    is_admin = db.Column(db.Boolean, default=False, nullable=False)\n    last_login = db.Column(db.DateTime)\n    \n    def set_password(self, password):\n        salt = bcrypt.gensalt()\n        self.password_hash = bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')\n    \n    def verify_password(self, password):\n        return bcrypt.checkpw(password.encode('utf-8'), self.password_hash.encode('utf-8'))\n    \n    def to_dict(self):\n        base_dict = super().to_dict()\n        base_dict.update({'id': self.id, 'username': self.username, 'email': self.email, 'first_name': self.first_name, 'last_name': self.last_name, 'is_active': self.is_active, 'is_admin': self.is_admin, 'last_login': self.last_login.isoformat() if self.last_login else None})\n        return base_dict\n    \n    def __repr__(self):\n        return f'<User {self.username}>'\n")

# Create utils files
(base / "utils" / "__init__.py").write_text("from .password_utils import hash_password, verify_password\nfrom .validators import validate_email, validate_username, validate_password\n\n__all__ = ['hash_password', 'verify_password', 'validate_email', 'validate_username', 'validate_password']\n")
(base / "utils" / "password_utils.py").write_text("import bcrypt\n\ndef hash_password(password):\n    salt = bcrypt.gensalt()\n    return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')\n\ndef verify_password(password, password_hash):\n    return bcrypt.checkpw(password.encode('utf-8'), password_hash.encode('utf-8'))\n")
(base / "utils" / "validators.py").write_text("import re\nfrom functools import wraps\nfrom flask import request, jsonify\n\ndef validate_email(email):\n    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\\.[a-zA-Z]{2,}$'\n    return re.match(pattern, email) is not None\n\ndef validate_username(username):\n    if not username or len(username) < 3 or len(username) > 20:\n        return False\n    pattern = r'^[a-zA-Z0-9_]+$'\n    return re.match(pattern, username) is not None\n\ndef validate_password(password):\n    if not password or len(password) < 8:\n        return False\n    has_uppercase = re.search(r'[A-Z]', password) is not None\n    has_lowercase = re.search(r'[a-z]', password) is not None\n    has_digit = re.search(r'\\d', password) is not None\n    return has_uppercase and has_lowercase and has_digit\n\ndef require_json(f):\n    @wraps(f)\n    def decorated_function(*args, **kwargs):\n        if not request.is_json:\n            return jsonify({'error': 'Content-Type must be application/json'}), 400\n        return f(*args, **kwargs)\n    return decorated_function\n")

# Create routes files
(base / "routes" / "__init__.py").write_text("from .auth_routes import auth_bp\nfrom .profile_routes import profile_bp\nfrom .admin_routes import admin_bp\n\n__all__ = ['auth_bp', 'profile_bp', 'admin_bp']\n")

auth_routes_content = """from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, create_refresh_token, jwt_required, get_jwt_identity
from database import db
from models.user_model import User
from utils.validators import validate_email, validate_username, validate_password, require_json
from datetime import datetime

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['POST'])
@require_json
def register():
    try:
        data = request.get_json()
        username = data.get('username', '').strip()
        email = data.get('email', '').strip()
        password = data.get('password', '')
        
        if not validate_username(username):
            return jsonify({'error': 'Invalid username format'}), 400
        if not validate_email(email):
            return jsonify({'error': 'Invalid email format'}), 400
        if not validate_password(password):
            return jsonify({'error': 'Password must be at least 8 characters with uppercase, lowercase, and digit'}), 400
        
        if User.query.filter_by(username=username).first():
            return jsonify({'error': 'Username already exists'}), 409
        if User.query.filter_by(email=email).first():
            return jsonify({'error': 'Email already exists'}), 409
        
        user = User(username=username, email=email)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        
        return jsonify({'message': 'User registered successfully', 'user': user.to_dict()}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/login', methods=['POST'])
@require_json
def login():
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
        
        user.last_login = datetime.utcnow()
        db.session.commit()
        
        access_token = create_access_token(identity=user.id)
        refresh_token = create_refresh_token(identity=user.id)
        
        return jsonify({'message': 'Login successful', 'access_token': access_token, 'refresh_token': refresh_token, 'user': user.to_dict()}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/refresh', methods=['POST'])
@jwt_required(refresh=True)
def refresh():
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user or not user.is_active:
            return jsonify({'error': 'User not found or inactive'}), 401
        
        access_token = create_access_token(identity=user.id)
        return jsonify({'access_token': access_token}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/verify', methods=['GET'])
@jwt_required()
def verify():
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        return jsonify({'message': 'Token valid', 'user': user.to_dict()}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 401
"""
(base / "routes" / "auth_routes.py").write_text(auth_routes_content)

profile_routes_content = """from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from database import db
from models.user_model import User
from utils.validators import validate_email, require_json

profile_bp = Blueprint('profile', __name__)

@profile_bp.route('/', methods=['GET'])
@jwt_required()
def get_profile():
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
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        data = request.get_json()
        
        if 'first_name' in data:
            user.first_name = data['first_name']
        if 'last_name' in data:
            user.last_name = data['last_name']
        if 'email' in data:
            email = data['email'].strip()
            if not validate_email(email):
                return jsonify({'error': 'Invalid email format'}), 400
            
            existing_user = User.query.filter_by(email=email).first()
            if existing_user and existing_user.id != user.id:
                return jsonify({'error': 'Email already in use'}), 409
            
            user.email = email
        
        db.session.commit()
        return jsonify({'message': 'Profile updated successfully', 'user': user.to_dict()}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@profile_bp.route('/change-password', methods=['POST'])
@jwt_required()
@require_json
def change_password():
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
        
        if not user.verify_password(old_password):
            return jsonify({'error': 'Invalid old password'}), 401
        
        user.set_password(new_password)
        db.session.commit()
        
        return jsonify({'message': 'Password changed successfully'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
"""
(base / "routes" / "profile_routes.py").write_text(profile_routes_content)

admin_routes_content = """from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from database import db
from models.user_model import User
from middleware.jwt_middleware import admin_required

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/users', methods=['GET'])
@jwt_required()
@admin_required
def get_all_users():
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
"""
(base / "routes" / "admin_routes.py").write_text(admin_routes_content)

# Create middleware files
(base / "middleware" / "__init__.py").write_text("from .jwt_middleware import admin_required\n\n__all__ = ['admin_required']\n")

middleware_content = """from functools import wraps
from flask import jsonify
from flask_jwt_extended import get_jwt_identity
from models.user_model import User

def admin_required(f):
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
"""
(base / "middleware" / "jwt_middleware.py").write_text(middleware_content)

print("✓ All files created successfully!")
print(f"Location: {base}")
