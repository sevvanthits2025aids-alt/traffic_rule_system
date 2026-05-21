# Flask Authentication Backend - Complete Setup Guide

## 🚀 Quick Start (30 seconds)

### Step 1: Run Setup Script
Open Command Prompt and execute:

```cmd
cd C:\Users\Sevvanthi\Desktop\RS_FOLDER
python final_setup.py
```

OR if you prefer the simpler version:

```cmd
python ultrafast_setup.py
```

### Step 2: Install Dependencies
```cmd
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### Step 3: Start Flask App
```cmd
python app.py
```

✓ Server running at: `http://127.0.0.1:5000`

---

## 📁 Directory Structure Created

```
backend/
├── __init__.py                 # Package init
├── app.py                      # Flask app factory
├── config.py                   # Configuration
├── database.py                 # SQLAlchemy setup
├── requirements.txt            # Dependencies
├── .env                        # Environment variables
│
├── models/
│   ├── __init__.py
│   └── user_model.py          # User model with bcrypt
│
├── utils/
│   ├── __init__.py
│   ├── password_utils.py       # Password hashing
│   └── validators.py           # Input validation
│
├── routes/
│   ├── __init__.py
│   ├── auth_routes.py          # Auth endpoints
│   ├── profile_routes.py        # Profile endpoints
│   └── admin_routes.py          # Admin endpoints
│
└── middleware/
    ├── __init__.py
    └── jwt_middleware.py       # JWT authorization
```

---

## 📋 Setup Scripts Available

| Script | Purpose | Command |
|--------|---------|---------|
| `final_setup.py` ⭐ | Complete setup with all features | `python final_setup.py` |
| `ultrafast_setup.py` | Minimal setup (core files only) | `python ultrafast_setup.py` |
| `quick_build.py` | Standard setup | `python quick_build.py` |
| `build_backend.py` | Detailed setup with descriptions | `python build_backend.py` |
| `setup_backend_dirs.bat` | Create directories only | `setup_backend_dirs.bat` |

**Recommended**: Use `final_setup.py` for the complete setup.

---

## 🔌 API Endpoints

### Authentication `/api/auth`
```
POST   /register           - Create new user
POST   /login              - Get JWT tokens
POST   /refresh            - Refresh access token
GET    /verify             - Verify token valid
```

### User Profile `/api/profile`
```
GET    /                   - Get profile
PUT    /                   - Update profile
POST   /change-password    - Change password
```

### Admin `/api/admin` (admin only)
```
GET    /users              - List all users (paginated)
GET    /users/<id>         - Get specific user
PUT    /users/<id>/toggle-active    - Toggle user active
PUT    /users/<id>/toggle-admin     - Toggle admin rights
DELETE /users/<id>         - Delete user
```

---

## 📝 Example Requests

### Register User
```bash
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "username":"john_doe",
    "email":"john@example.com",
    "password":"SecurePass123"
  }'
```

### Login
```bash
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username":"john_doe",
    "password":"SecurePass123"
  }'
```

Response:
```json
{
  "message": "Login successful",
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "user": {
    "id": 1,
    "username": "john_doe",
    "email": "john@example.com",
    "is_admin": false,
    "is_active": true
  }
}
```

### Get Profile (with JWT)
```bash
curl -X GET http://localhost:5000/api/profile/ \
  -H "Authorization: Bearer <access_token>"
```

---

## 🔑 Environment Variables (.env)

The `.env` file controls the app configuration:

```
FLASK_ENV=development              # development, production, testing
FLASK_APP=app.py
SECRET_KEY=dev-secret-key-change-in-production
DATABASE_URL=sqlite:///traffic_auth.db
JWT_SECRET_KEY=jwt-secret-key-change-in-production
JWT_ACCESS_TOKEN_EXPIRES=900       # 15 minutes (seconds)
JWT_REFRESH_TOKEN_EXPIRES=2592000  # 30 days (seconds)
CORS_ORIGINS=http://localhost:3000,http://localhost:5173
```

### ⚠️ Security Recommendations:

1. **Change SECRET_KEY** - Use a random string (for CSRF protection)
2. **Change JWT_SECRET_KEY** - Use a different random string (for JWT signing)
3. **Update CORS_ORIGINS** - Match your frontend domain
4. **Set FLASK_ENV=production** - When deploying
5. **Use PostgreSQL** - Instead of SQLite in production
6. **Enable HTTPS** - When in production

---

## 🛠️ Installation & Running

### 1. Create Virtual Environment
```cmd
cd backend
python -m venv venv
```

### 2. Activate Virtual Environment
```cmd
# Windows CMD
venv\Scripts\activate

# Windows PowerShell
venv\Scripts\Activate.ps1
```

### 3. Install Dependencies
```cmd
pip install -r requirements.txt
```

### 4. Run Flask Application
```cmd
python app.py
```

Or with Gunicorn (production):
```cmd
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 "app:create_app()"
```

---

## 📚 Features Included

### User Management
- ✓ User registration with validation
- ✓ Secure login with JWT tokens
- ✓ Token refresh mechanism
- ✓ Token verification
- ✓ Profile viewing and editing
- ✓ Password change functionality
- ✓ Last login tracking
- ✓ User active/inactive status

### Security
- ✓ Password hashing with bcrypt
- ✓ Email format validation
- ✓ Username validation (3-20 alphanumeric)
- ✓ Password strength requirements
- ✓ JWT token-based authentication
- ✓ Admin privilege checking
- ✓ CORS support for frontend

### Admin Panel
- ✓ View all users (paginated)
- ✓ View individual user details
- ✓ Deactivate/activate users
- ✓ Grant/revoke admin rights
- ✓ Delete users

### Technical
- ✓ SQLAlchemy ORM
- ✓ SQLite database
- ✓ Blueprint-based routes
- ✓ Environment configuration
- ✓ Comprehensive error handling
- ✓ Pagination support
- ✓ CORS headers

---

## 🗄️ Database

The app uses SQLite with SQLAlchemy ORM. The database is created automatically on first run.

### User Model Fields:
```
id                - Primary key (integer)
username          - Unique username (string, 80 chars)
email             - Unique email (string, 120 chars)
password_hash     - Bcrypt hash (string, 255 chars)
first_name        - User first name (string, 80 chars)
last_name         - User last name (string, 80 chars)
is_active         - Account active status (boolean, default: true)
is_admin          - Admin privileges (boolean, default: false)
last_login        - Last login timestamp (datetime)
created_at        - Account creation timestamp (datetime)
updated_at        - Last update timestamp (datetime)
```

---

## 🧪 Testing the API

### Using Postman:
1. Register a user
2. Copy the `access_token` from login response
3. Add to subsequent requests under: `Authorization: Bearer <token>`

### Using cURL:
```bash
# Register
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"test","email":"test@example.com","password":"Test1234"}'

# Login
TOKEN=$(curl -s -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"test","password":"Test1234"}' | jq -r '.access_token')

# Use token
curl -X GET http://localhost:5000/api/profile/ \
  -H "Authorization: Bearer $TOKEN"
```

---

## 🐛 Troubleshooting

### "ModuleNotFoundError: No module named 'flask'"
```cmd
pip install -r requirements.txt
```

### "Port 5000 already in use"
```cmd
python app.py --port 5001
```

### Database issues
```cmd
rm traffic_auth.db  # Delete database
python app.py       # Recreate on next run
```

### JWT token expired
```bash
curl -X POST http://localhost:5000/api/auth/refresh \
  -H "Authorization: Bearer <refresh_token>"
```

---

## 📞 Support Files

- `SETUP_INSTRUCTIONS.md` - Manual setup guide
- `BACKEND_STRUCTURE_SUMMARY.md` - Architecture overview
- `README.md` - This file

---

## 🎯 Next Steps

1. ✓ Run setup script
2. ✓ Install dependencies
3. ✓ Start Flask app
4. ✓ Test API endpoints
5. ✓ Integrate with frontend
6. ✓ Deploy to production

---

**Created by**: Copilot Assistant  
**Version**: 1.0  
**Created**: 2024  
**Location**: `C:\Users\Sevvanthi\Desktop\RS_FOLDER\backend`

Happy coding! 🚀
