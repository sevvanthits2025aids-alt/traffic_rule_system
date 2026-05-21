# Flask Authentication Backend Setup Instructions

## Quick Setup Using Command Prompt

Since the current environment has limitations, please follow these manual steps:

### Step 1: Create Directories
Open Command Prompt and run these commands:

```cmd
cd C:\Users\Sevvanthi\Desktop\RS_FOLDER
mkdir backend
mkdir backend\models
mkdir backend\utils
mkdir backend\routes
mkdir backend\middleware
```

### Step 2: Run Setup Script
After creating directories, run:
```cmd
setup_backend_dirs.bat
```

Or manually copy the files from this folder structure:
- All Python files from the corresponding locations
- Copy `requirements.txt`, `.env`, `config.py`, `database.py`, and `app.py` to the backend folder

### Step 3: Install Dependencies
Once the structure is created:

```cmd
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### Step 4: Run the Application
```cmd
python app.py
```

## Files to Create in Each Directory

### backend/
- `__init__.py` (empty)
- `requirements.txt` (dependency list)
- `.env` (environment variables)
- `config.py` (Flask configuration)
- `database.py` (SQLAlchemy setup)
- `app.py` (Flask app factory)

### backend/models/
- `__init__.py` (imports User model)
- `user_model.py` (User database model)

### backend/utils/
- `__init__.py` (imports utilities)
- `password_utils.py` (password hashing functions)
- `validators.py` (input validation functions)

### backend/routes/
- `__init__.py` (imports blueprints)
- `auth_routes.py` (authentication endpoints)
- `profile_routes.py` (user profile endpoints)
- `admin_routes.py` (admin endpoints)

### backend/middleware/
- `__init__.py` (imports middleware)
- `jwt_middleware.py` (JWT authorization middleware)

## API Endpoints

### Authentication Routes (/api/auth)
- `POST /register` - Register a new user
- `POST /login` - Login user
- `POST /refresh` - Refresh JWT token
- `GET /verify` - Verify JWT token

### Profile Routes (/api/profile)
- `GET /` - Get user profile
- `PUT /` - Update user profile
- `POST /change-password` - Change password

### Admin Routes (/api/admin)
- `GET /users` - Get all users (paginated)
- `GET /users/<id>` - Get specific user
- `PUT /users/<id>/toggle-active` - Toggle user active status
- `PUT /users/<id>/toggle-admin` - Toggle admin status
- `DELETE /users/<id>` - Delete user

## Environment Variables (.env)
```
FLASK_ENV=development
FLASK_APP=app.py
SECRET_KEY=dev-secret-key-change-in-production
DATABASE_URL=sqlite:///traffic_auth.db
JWT_SECRET_KEY=jwt-secret-key-change-in-production
JWT_ACCESS_TOKEN_EXPIRES=900
JWT_REFRESH_TOKEN_EXPIRES=2592000
CORS_ORIGINS=http://localhost:3000,http://localhost:5173
```

## Features Included

✓ User registration and login with JWT authentication
✓ Password hashing with bcrypt
✓ Email and username validation
✓ Profile management
✓ Password change functionality
✓ Admin user management
✓ SQLAlchemy ORM models
✓ CORS support
✓ Error handling
✓ Pagination for user listing
✓ Last login tracking

## Next Steps

1. Run `setup_backend_dirs.bat` to create directories
2. Copy all files to their respective locations
3. Create virtual environment and install dependencies
4. Run the Flask app with `python app.py`
