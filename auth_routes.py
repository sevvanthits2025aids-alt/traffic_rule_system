"""
Authentication API Routes
Complete authentication endpoints for the Smart Traffic Management Platform
"""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import (
    create_access_token, 
    create_refresh_token,
    jwt_required, 
    get_jwt_identity
)
from datetime import timedelta
from auth_backend import (
    UserManager, 
    PasswordUtils, 
    InputValidators,
    admin_required,
    officer_required
)
import logging

logger = logging.getLogger(__name__)

# Create blueprint
auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')
user_manager = UserManager()

# ============== AUTHENTICATION ROUTES ==============

@auth_bp.route('/register', methods=['POST'])
def register():
    """
    Register a new user
    Body: {
        "full_name": "string",
        "email": "string",
        "mobile": "string",
        "password": "string",
        "confirm_password": "string",
        "role": "citizen|traffic_officer|admin",
        "address": "string (optional)",
        "vehicle_number": "string (optional)"
    }
    """
    try:
        data = InputValidators.sanitize_input(request.get_json() or {})
        
        # Validate required fields
        required_fields = ['full_name', 'email', 'mobile', 'password', 'confirm_password', 'role']
        missing = [f for f in required_fields if f not in data or not data.get(f)]
        if missing:
            logger.warning(f"Registration attempt with missing fields: {missing}")
            return jsonify({'error': f'Missing required fields: {", ".join(missing)}'}), 400
        
        # Validate email
        normalized_email = InputValidators.normalize_email(data['email'])
        if not normalized_email or not InputValidators.validate_email(normalized_email):
            logger.warning(f"Registration attempt with invalid email: {data['email']}")
            return jsonify({'error': 'Invalid email format'}), 400
        
        # Validate mobile
        if not InputValidators.validate_mobile(data['mobile']):
            logger.warning(f"Registration attempt with invalid mobile: {data['mobile']}")
            return jsonify({'error': 'Invalid mobile number format (must be 10 digits)'}), 400
        
        # Validate full name
        if not InputValidators.validate_full_name(data['full_name']):
            logger.warning(f"Registration attempt with invalid full name: {data['full_name']}")
            return jsonify({'error': 'Full name must be 2-100 characters and contain only letters'}), 400
        
        # Validate passwords match
        if data['password'] != data['confirm_password']:
            logger.warning("Registration attempt with mismatched passwords")
            return jsonify({'error': 'Passwords do not match'}), 400
        
        # Validate password strength
        pwd_validation = PasswordUtils.validate_password_strength(data['password'])
        if not pwd_validation['valid']:
            return jsonify({
                'error': 'Password does not meet strength requirements',
                'requirements': pwd_validation['errors']
            }), 400
        
        # Validate role
        valid_roles = ['citizen', 'traffic_officer', 'admin']
        if data['role'] not in valid_roles:
            logger.warning(f"Registration attempt with invalid role: {data['role']}")
            return jsonify({'error': f'Invalid role. Must be one of: {", ".join(valid_roles)}'}), 400
        
        # Validate optional fields if provided
        if 'address' in data and data['address'] and not InputValidators.validate_address(data['address']):
            logger.warning("Registration attempt with invalid address")
            return jsonify({'error': 'Address must be 5-500 characters'}), 400
        
        if 'vehicle_number' in data and data['vehicle_number'] and not InputValidators.validate_vehicle_number(data['vehicle_number']):
            logger.warning(f"Registration attempt with invalid vehicle number: {data['vehicle_number']}")
            return jsonify({'error': 'Invalid vehicle number format'}), 400
        
        # Create user
        result = user_manager.create_user(
            full_name=data['full_name'],
            email=normalized_email,
            mobile=data['mobile'],
            password=data['password'],
            role=data['role'],
            address=data.get('address'),
            vehicle_number=data.get('vehicle_number')
        )
        
        if 'error' in result:
            status_code = 409 if result.get('code') in ['EMAIL_EXISTS', 'MOBILE_EXISTS'] else 400
            logger.warning(f"Registration failed: {result.get('error')}")
            return jsonify(result), status_code
        
        logger.info(f"User registered successfully: {normalized_email}")
        return jsonify({
            'success': True,
            'message': 'Registration successful. Please log in.',
            'user': result
        }), 201
    
    except Exception as e:
        logger.error(f"Unexpected registration error: {e}", exc_info=True)
        return jsonify({'error': 'Registration failed. Please try again.'}), 500


@auth_bp.route('/login', methods=['POST'])
def login():
    """
    Login user
    Body: {
        "email": "string",
        "password": "string",
        "remember_me": "boolean (optional)"
    }
    """
    try:
        data = InputValidators.sanitize_input(request.get_json() or {})
        
        # Validate required fields are present
        if 'email' not in data or 'password' not in data:
            logger.warning("Login attempt with missing email or password")
            return jsonify({'error': 'Email and password are required'}), 400
        
        # Validate fields are not empty
        email_valid, email_err = InputValidators.validate_not_empty(data.get('email'), 'Email')
        if not email_valid:
            logger.warning(f"Login attempt with empty email: {email_err}")
            return jsonify({'error': email_err}), 400
        
        password_valid, password_err = InputValidators.validate_not_empty(data.get('password'), 'Password')
        if not password_valid:
            logger.warning(f"Login attempt with empty password: {password_err}")
            return jsonify({'error': password_err}), 400
        
        # Normalize email
        normalized_email = InputValidators.normalize_email(data['email'])
        if not normalized_email or not InputValidators.validate_email(normalized_email):
            logger.warning(f"Login attempt with invalid email format: {data['email']}")
            return jsonify({'error': 'Invalid email format'}), 400
        
        # Get user by normalized email
        user = user_manager.get_user_by_email(normalized_email)
        if not user:
            logger.warning(f"Login attempt with non-existent email: {normalized_email}")
            return jsonify({'error': 'Invalid email or password'}), 401
        
        # Check if user is active
        if not user['is_active']:
            logger.warning(f"Login attempt with inactive account: {normalized_email}")
            return jsonify({'error': 'Account is inactive. Please contact support.'}), 403
        
        # Verify password (case-sensitive)
        if not PasswordUtils.verify_password(data['password'], user['password_hash']):
            logger.warning(f"Login attempt with wrong password: {normalized_email}")
            return jsonify({'error': 'Invalid email or password'}), 401
        
        # Update last login
        user_manager.update_last_login(user['id'])
        logger.info(f"User logged in successfully: {normalized_email}")
        
        # Create tokens
        remember_me = data.get('remember_me', False)
        expires_delta = timedelta(days=30) if remember_me else timedelta(hours=24)
        
        access_token = create_access_token(
            identity=user['id'],
            expires_delta=expires_delta
        )
        refresh_token = create_refresh_token(identity=user['id'])
        
        return jsonify({
            'success': True,
            'message': 'Login successful',
            'access_token': access_token,
            'refresh_token': refresh_token,
            'user': {
                'id': user['id'],
                'full_name': user['full_name'],
                'email': user['email'],
                'role': user['role'],
                'is_active': user['is_active']
            }
        }), 200
    
    except Exception as e:
        logger.error(f"Unexpected login error: {e}", exc_info=True)
        return jsonify({'error': 'Authentication failed. Please try again.'}), 500


@auth_bp.route('/refresh', methods=['POST'])
@jwt_required(refresh=True)
def refresh():
    """Refresh access token"""
    try:
        user_id = get_jwt_identity()
        user = user_manager.get_user_by_id(user_id)
        
        if not user or not user['is_active']:
            return jsonify({'error': 'User not found or inactive'}), 404
        
        new_access_token = create_access_token(identity=user_id)
        
        return jsonify({
            'access_token': new_access_token,
            'user': {
                'id': user['id'],
                'role': user['role']
            }
        }), 200
    
    except Exception as e:
        logger.error(f"Token refresh error: {e}")
        return jsonify({'error': 'Token refresh failed'}), 500


@auth_bp.route('/verify', methods=['GET'])
@jwt_required()
def verify():
    """Verify current token and return user info"""
    try:
        user_id = get_jwt_identity()
        user = user_manager.get_user_by_id(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        return jsonify({
            'valid': True,
            'user': {
                'id': user['id'],
                'full_name': user['full_name'],
                'email': user['email'],
                'role': user['role'],
                'mobile': user['mobile'],
                'is_active': user['is_active']
            }
        }), 200
    
    except Exception as e:
        logger.error(f"Token verification error: {e}")
        return jsonify({'error': 'Verification failed'}), 401


# ============== PROFILE ROUTES ==============

@auth_bp.route('/profile', methods=['GET'])
@jwt_required()
def get_profile():
    """Get current user profile"""
    try:
        user_id = get_jwt_identity()
        user = user_manager.get_user_by_id(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        return jsonify({
            'user': {
                'id': user['id'],
                'full_name': user['full_name'],
                'email': user['email'],
                'mobile': user['mobile'],
                'role': user['role'],
                'address': user['address'],
                'vehicle_number': user['vehicle_number'],
                'is_active': user['is_active'],
                'last_login': user['last_login'],
                'created_at': user['created_at']
            }
        }), 200
    
    except Exception as e:
        logger.error(f"Get profile error: {e}")
        return jsonify({'error': 'Failed to fetch profile'}), 500


@auth_bp.route('/profile', methods=['PUT'])
@jwt_required()
def update_profile():
    """Update user profile"""
    try:
        user_id = get_jwt_identity()
        data = InputValidators.sanitize_input(request.get_json() or {})
        
        # Validate inputs if provided
        if 'full_name' in data and not InputValidators.validate_full_name(data['full_name']):
            return jsonify({'error': 'Invalid full name'}), 400
        
        if 'address' in data and not InputValidators.validate_address(data['address']):
            return jsonify({'error': 'Invalid address'}), 400
        
        if 'vehicle_number' in data and not InputValidators.validate_vehicle_number(data['vehicle_number']):
            return jsonify({'error': 'Invalid vehicle number format'}), 400
        
        result = user_manager.update_profile(user_id, data)
        
        if 'error' in result:
            return jsonify(result), 400
        
        return jsonify(result), 200
    
    except Exception as e:
        logger.error(f"Update profile error: {e}")
        return jsonify({'error': 'Profile update failed'}), 500


@auth_bp.route('/change-password', methods=['POST'])
@jwt_required()
def change_password():
    """Change user password"""
    try:
        user_id = get_jwt_identity()
        data = InputValidators.sanitize_input(request.get_json() or {})
        
        if 'old_password' not in data or 'new_password' not in data:
            return jsonify({'error': 'Old and new passwords are required'}), 400
        
        # Validate new password strength
        pwd_validation = PasswordUtils.validate_password_strength(data['new_password'])
        if not pwd_validation['valid']:
            return jsonify({
                'error': 'New password does not meet requirements',
                'requirements': pwd_validation['errors']
            }), 400
        
        result = user_manager.change_password(
            user_id, 
            data['old_password'], 
            data['new_password']
        )
        
        if 'error' in result:
            status_code = 401 if result.get('code') == 'INVALID_PASSWORD' else 400
            return jsonify(result), status_code
        
        return jsonify(result), 200
    
    except Exception as e:
        logger.error(f"Change password error: {e}")
        return jsonify({'error': 'Password change failed'}), 500


# ============== ADMIN ROUTES ==============

@auth_bp.route('/admin/users', methods=['GET'])
@jwt_required()
@admin_required
def get_all_users():
    """Get all users (admin only)"""
    try:
        role = request.args.get('role')
        limit = request.args.get('limit', type=int, default=50)
        offset = request.args.get('offset', type=int, default=0)
        
        users = user_manager.get_all_users(role=role, limit=limit, offset=offset)
        
        return jsonify({
            'success': True,
            'total': len(users),
            'users': users
        }), 200
    
    except Exception as e:
        logger.error(f"Get users error: {e}")
        return jsonify({'error': 'Failed to fetch users'}), 500


@auth_bp.route('/admin/users/<int:user_id>/status', methods=['PUT'])
@jwt_required()
@admin_required
def toggle_user_status(user_id):
    """Toggle user active status (admin only)"""
    try:
        data = request.get_json() or {}
        is_active = data.get('is_active')
        
        if is_active is None:
            return jsonify({'error': 'is_active field is required'}), 400
        
        result = user_manager.toggle_user_status(user_id, is_active)
        
        if 'error' in result:
            return jsonify(result), 400
        
        return jsonify(result), 200
    
    except Exception as e:
        logger.error(f"Toggle user status error: {e}")
        return jsonify({'error': 'Status update failed'}), 500


# ============== ERROR HANDLERS ==============

@auth_bp.errorhandler(401)
def unauthorized(e):
    """Handle unauthorized access"""
    return jsonify({'error': 'Unauthorized access'}), 401

@auth_bp.errorhandler(403)
def forbidden(e):
    """Handle forbidden access"""
    return jsonify({'error': 'Forbidden'}), 403

@auth_bp.errorhandler(404)
def not_found(e):
    """Handle not found"""
    return jsonify({'error': 'Not found'}), 404
