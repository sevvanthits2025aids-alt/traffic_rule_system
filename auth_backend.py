"""
Authentication Backend Module
Comprehensive authentication system for Smart Traffic Management Platform
"""

import os
import re
import bcrypt
import sqlite3
from datetime import datetime, timedelta
from functools import wraps
from flask import jsonify, request
from flask_jwt_extended import get_jwt_identity
import logging

logger = logging.getLogger(__name__)

# ============== PASSWORD UTILITIES ==============

class PasswordUtils:
    """Password hashing and validation utilities"""
    
    BCRYPT_ROUNDS = 10
    
    @staticmethod
    def hash_password(password):
        """Hash password using bcrypt"""
        salt = bcrypt.gensalt(rounds=PasswordUtils.BCRYPT_ROUNDS)
        return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')
    
    @staticmethod
    def verify_password(password, password_hash):
        """Verify password against hash"""
        try:
            return bcrypt.checkpw(password.encode('utf-8'), password_hash.encode('utf-8'))
        except Exception as e:
            logger.error(f"Password verification error: {e}")
            return False
    
    @staticmethod
    def validate_password_strength(password):
        """Validate password strength"""
        errors = []
        strength_score = 0
        
        if len(password) < 8:
            errors.append("Password must be at least 8 characters")
        else:
            strength_score += 1
        
        if len(password) >= 12:
            strength_score += 1
        
        if not re.search(r'[A-Z]', password):
            errors.append("Must contain uppercase letter")
        else:
            strength_score += 1
        
        if not re.search(r'[a-z]', password):
            errors.append("Must contain lowercase letter")
        else:
            strength_score += 1
        
        if not re.search(r'\d', password):
            errors.append("Must contain digit")
        else:
            strength_score += 1
        
        if not re.search(r'[!@#$%^&*()_+\-=\[\]{};:\'",.<>?/\\|`~]', password):
            errors.append("Must contain special character")
        else:
            strength_score += 1
        
        strength_labels = {1: "Weak", 2: "Fair", 3: "Good", 4: "Strong", 5: "Very Strong", 6: "Excellent"}
        
        return {
            'valid': len(errors) == 0,
            'errors': errors,
            'strength_score': min(strength_score, 5),
            'strength_label': strength_labels.get(min(strength_score, 5), "Unknown")
        }


# ============== INPUT VALIDATORS ==============

class InputValidators:
    """Input validation utilities"""
    
    @staticmethod
    def validate_email(email):
        """Validate email format"""
        if not email or not isinstance(email, str):
            return False
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email.strip()) is not None
    
    @staticmethod
    def normalize_email(email):
        """Normalize email to lowercase and trim whitespace"""
        if not email or not isinstance(email, str):
            return None
        return email.strip().lower()
    
    @staticmethod
    def validate_mobile(mobile):
        """Validate Indian mobile number (10 digits)"""
        clean = re.sub(r'\D', '', mobile)
        return len(clean) == 10 and clean.isdigit()
    
    @staticmethod
    def validate_full_name(name):
        """Validate full name"""
        if not name or len(name) < 2 or len(name) > 100:
            return False
        pattern = r"^[a-zA-Z\s\-']{2,}$"
        return re.match(pattern, name) is not None
    
    @staticmethod
    def validate_vehicle_number(vehicle_number):
        """Validate Indian vehicle number"""
        if not vehicle_number:
            return True
        pattern = r'^[A-Z]{2}[-]?[0-9]{2}[-]?[A-Z]{2}[-]?[0-9]{4}$'
        return re.match(pattern, vehicle_number.upper()) is not None
    
    @staticmethod
    def validate_address(address):
        """Validate address"""
        if not address:
            return True
        return 5 <= len(address) <= 500
    
    @staticmethod
    def sanitize_input(data):
        """Sanitize input data - trim whitespace and validate"""
        if not data or not isinstance(data, dict):
            return {}
        
        sanitized = {}
        for key, value in data.items():
            if value is None:
                sanitized[key] = None
            elif isinstance(value, str):
                sanitized[key] = value.strip()
            else:
                sanitized[key] = value
        return sanitized
    
    @staticmethod
    def validate_not_empty(field_value, field_name):
        """Validate that a field is not empty"""
        if field_value is None or (isinstance(field_value, str) and not field_value.strip()):
            return False, f"{field_name} cannot be empty"
        return True, None


# ============== USER MODEL ==============

class UserManager:
    """Manage user operations"""
    
    def __init__(self, db_path="drivelegal.db"):
        self.db_path = db_path
        self.setup_table()
    
    def setup_table(self):
        """Create users table if it doesn't exist"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    full_name TEXT NOT NULL,
                    email TEXT UNIQUE NOT NULL,
                    mobile TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    role TEXT DEFAULT 'citizen' NOT NULL,
                    address TEXT,
                    vehicle_number TEXT,
                    is_active BOOLEAN DEFAULT 1,
                    last_login TIMESTAMP,
                    login_attempts INTEGER DEFAULT 0,
                    locked_until TIMESTAMP,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    CHECK (role IN ('citizen', 'traffic_officer', 'admin'))
                )
            ''')
            
            # Create index for faster queries
            cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_email ON users(email)
            ''')
            cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_mobile ON users(mobile)
            ''')
            
            conn.commit()
            conn.close()
            logger.info("Users table initialized successfully")
        except Exception as e:
            logger.error(f"Error setting up users table: {e}")
            raise
    
    def create_user(self, full_name, email, mobile, password, role='citizen', address=None, vehicle_number=None):
        """Create a new user"""
        try:
            # Normalize and validate inputs
            normalized_email = InputValidators.normalize_email(email)
            if not normalized_email:
                return {'error': 'Invalid email format', 'code': 'INVALID_EMAIL'}
            
            if not email or not isinstance(email, str) or not email.strip():
                return {'error': 'Email cannot be empty', 'code': 'EMPTY_EMAIL'}
            
            if not password or not isinstance(password, str) or not password.strip():
                return {'error': 'Password cannot be empty', 'code': 'EMPTY_PASSWORD'}
            
            password_hash = PasswordUtils.hash_password(password)
            
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO users (full_name, email, mobile, password_hash, role, address, vehicle_number)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (full_name, normalized_email, mobile, password_hash, role, address, vehicle_number))
            
            conn.commit()
            user_id = cursor.lastrowid
            conn.close()
            
            logger.info(f"User created: {normalized_email}")
            return {'id': user_id, 'email': normalized_email, 'role': role}
        
        except sqlite3.IntegrityError as e:
            if 'email' in str(e):
                return {'error': 'Email already registered', 'code': 'EMAIL_EXISTS'}
            elif 'mobile' in str(e):
                return {'error': 'Mobile number already registered', 'code': 'MOBILE_EXISTS'}
            else:
                return {'error': 'User registration failed', 'code': 'REGISTRATION_ERROR'}
        except Exception as e:
            logger.error(f"Error creating user: {e}")
            return {'error': 'Database error', 'code': 'DB_ERROR'}
    
    def get_user_by_email(self, email):
        """Get user by email (case-insensitive)"""
        try:
            if not email or not isinstance(email, str):
                logger.warning("Invalid email format in get_user_by_email")
                return None
            
            normalized_email = InputValidators.normalize_email(email)
            if not normalized_email:
                return None
            
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute('SELECT * FROM users WHERE LOWER(email) = ?', (normalized_email,))
            user = cursor.fetchone()
            conn.close()
            
            return dict(user) if user else None
        except Exception as e:
            logger.error(f"Error getting user by email: {e}")
            return None
    
    def get_user_by_id(self, user_id):
        """Get user by ID"""
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute('SELECT * FROM users WHERE id = ?', (user_id,))
            user = cursor.fetchone()
            conn.close()
            
            return dict(user) if user else None
        except Exception as e:
            logger.error(f"Error getting user by ID: {e}")
            return None
    
    def update_last_login(self, user_id):
        """Update last login timestamp"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                UPDATE users SET last_login = CURRENT_TIMESTAMP, login_attempts = 0 WHERE id = ?
            ''', (user_id,))
            
            conn.commit()
            conn.close()
        except Exception as e:
            logger.error(f"Error updating last login: {e}")
    
    def update_profile(self, user_id, data):
        """Update user profile"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            update_fields = []
            values = []
            
            if 'full_name' in data:
                update_fields.append('full_name = ?')
                values.append(data['full_name'])
            
            if 'address' in data:
                update_fields.append('address = ?')
                values.append(data['address'])
            
            if 'vehicle_number' in data:
                update_fields.append('vehicle_number = ?')
                values.append(data['vehicle_number'])
            
            if not update_fields:
                return {'success': True, 'message': 'No updates provided'}
            
            update_fields.append('updated_at = CURRENT_TIMESTAMP')
            values.append(user_id)
            
            query = f"UPDATE users SET {', '.join(update_fields)} WHERE id = ?"
            cursor.execute(query, values)
            
            conn.commit()
            conn.close()
            
            return {'success': True, 'message': 'Profile updated'}
        except Exception as e:
            logger.error(f"Error updating profile: {e}")
            return {'error': 'Profile update failed', 'code': 'UPDATE_ERROR'}
    
    def change_password(self, user_id, old_password, new_password):
        """Change user password"""
        try:
            user = self.get_user_by_id(user_id)
            if not user:
                return {'error': 'User not found', 'code': 'USER_NOT_FOUND'}
            
            if not PasswordUtils.verify_password(old_password, user['password_hash']):
                return {'error': 'Current password is incorrect', 'code': 'INVALID_PASSWORD'}
            
            new_hash = PasswordUtils.hash_password(new_password)
            
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                UPDATE users SET password_hash = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?
            ''', (new_hash, user_id))
            
            conn.commit()
            conn.close()
            
            return {'success': True, 'message': 'Password changed successfully'}
        except Exception as e:
            logger.error(f"Error changing password: {e}")
            return {'error': 'Password change failed', 'code': 'CHANGE_ERROR'}
    
    def toggle_user_status(self, user_id, is_active):
        """Toggle user active status (admin only)"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                UPDATE users SET is_active = ? WHERE id = ?
            ''', (is_active, user_id))
            
            conn.commit()
            conn.close()
            
            return {'success': True, 'message': f"User {'activated' if is_active else 'deactivated'}"}
        except Exception as e:
            logger.error(f"Error toggling user status: {e}")
            return {'error': 'Status update failed', 'code': 'UPDATE_ERROR'}
    
    def get_all_users(self, role=None, limit=None, offset=None):
        """Get all users with optional filtering"""
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            query = 'SELECT id, full_name, email, mobile, role, is_active, last_login, created_at FROM users WHERE 1=1'
            params = []
            
            if role:
                query += ' AND role = ?'
                params.append(role)
            
            if limit:
                query += ' LIMIT ?'
                params.append(limit)
            
            if offset:
                query += ' OFFSET ?'
                params.append(offset)
            
            cursor.execute(query, params)
            users = [dict(row) for row in cursor.fetchall()]
            conn.close()
            
            return users
        except Exception as e:
            logger.error(f"Error getting users: {e}")
            return []


# ============== DECORATORS ==============

def role_required(required_role):
    """Decorator to check user role"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            try:
                user_id = get_jwt_identity()
                manager = UserManager()
                user = manager.get_user_by_id(user_id)
                
                if not user:
                    return jsonify({'error': 'User not found'}), 404
                
                if user['role'] != required_role and user['role'] != 'admin':
                    return jsonify({'error': f'{required_role.replace("_", " ").title()} privileges required'}), 403
                
                return f(*args, **kwargs)
            except Exception as e:
                logger.error(f"Role check error: {e}")
                return jsonify({'error': 'Authorization failed'}), 401
        
        return decorated_function
    return decorator

def admin_required(f):
    """Decorator to check admin role"""
    return role_required('admin')(f)

def officer_required(f):
    """Decorator to check traffic officer role"""
    return role_required('traffic_officer')(f)
