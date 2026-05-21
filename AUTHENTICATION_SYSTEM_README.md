# Smart Traffic Management Platform - Authentication System

## 🎯 Overview

This is a **production-level, secure authentication system** for an AI-powered Smart Traffic Management Platform. It features:

- **Professional React + Vite frontend** with Tailwind CSS
- **Robust Python Flask backend** with JWT and bcrypt
- **Role-Based Access Control** (Citizen, Traffic Officer, Admin)
- **Enterprise-grade security** with password hashing and validation
- **Responsive, modern UI** with dark/light mode support
- **Complete API documentation** and testing guides

## 📋 Features

### Authentication
✅ User Registration with strong password validation
✅ Secure Login with JWT tokens
✅ Remember Me functionality
✅ Token refresh mechanism
✅ Session persistence
✅ Password change functionality
✅ Secure logout

### Security
✅ bcrypt password hashing (10+ rounds)
✅ JWT token-based authentication
✅ CORS configuration
✅ Input validation and sanitization
✅ Role-based authorization
✅ Protected API endpoints
✅ Rate limiting ready
✅ Account lockout mechanism (configurable)

### User Roles
- **Citizen**: Access chatbot, view challan, safety dashboard
- **Traffic Officer**: Manage violations, scan challans, view analytics
- **Admin**: Full system control, user management, reports

### UI/UX
✅ Modern smart-city design theme
✅ Responsive mobile-first layout
✅ Dark/light mode toggle
✅ Loading animations
✅ Toast notifications
✅ Password strength indicator
✅ Form validation with error messages
✅ Smooth transitions and animations

## 📁 Project Structure

```
RS_FOLDER/
├── Backend (Python Flask)
│   ├── auth_backend.py         # Core authentication logic
│   ├── auth_routes.py          # API endpoints
│   ├── app.py                  # Main Flask app (updated)
│   └── requirements.txt        # Python dependencies
│
├── Frontend (React + Vite)
│   ├── frontend/
│   │   ├── src/
│   │   │   ├── components/
│   │   │   │   ├── Auth/           # Login, Signup, forms
│   │   │   │   ├── Common/         # Navbar, Sidebar, Toast
│   │   │   │   └── Dashboard/      # Role-based dashboards
│   │   │   ├── pages/              # Page components
│   │   │   ├── services/           # API services
│   │   │   ├── context/            # Auth context
│   │   │   ├── hooks/              # Custom hooks
│   │   │   ├── utils/              # Utilities
│   │   │   └── styles/             # CSS
│   │   ├── package.json
│   │   └── tailwind.config.js
│
├── Database
│   └── drivelegal.db           # SQLite database (auto-created)
│
└── Documentation
    ├── README.md               # This file
    ├── API_DOCUMENTATION.md    # API reference
    └── SETUP_GUIDE.md          # Step-by-step setup
```

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Node.js 16+
- pip and npm

### Backend Setup (Python Flask)

1. **Navigate to project directory**
   ```bash
   cd C:\Users\Sevvanthi\Desktop\RS_FOLDER
   ```

2. **Install Python dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run Flask backend**
   ```bash
   python app.py
   ```
   Backend will start at: `http://localhost:5000`

### Frontend Setup (React + Vite)

1. **Navigate to frontend directory**
   ```bash
   cd C:\Users\Sevvanthi\Desktop\RS_FOLDER\frontend
   ```

2. **Install dependencies**
   ```bash
   npm install
   ```

3. **Run development server**
   ```bash
   npm run dev
   ```
   Frontend will start at: `http://localhost:5173`

4. **Build for production**
   ```bash
   npm run build
   ```

## 🔐 API Endpoints

### Authentication Endpoints

#### Register
```http
POST /api/auth/register
Content-Type: application/json

{
  "full_name": "John Doe",
  "email": "john@example.com",
  "mobile": "9876543210",
  "password": "SecurePass123!",
  "confirm_password": "SecurePass123!",
  "role": "citizen",
  "address": "123 Street, City",
  "vehicle_number": "DL-01-AB-1234"
}

Response: 201 Created
{
  "success": true,
  "message": "Registration successful",
  "user": {
    "id": 1,
    "email": "john@example.com",
    "role": "citizen"
  }
}
```

#### Login
```http
POST /api/auth/login
Content-Type: application/json

{
  "email": "john@example.com",
  "password": "SecurePass123!",
  "remember_me": true
}

Response: 200 OK
{
  "success": true,
  "message": "Login successful",
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "user": {
    "id": 1,
    "full_name": "John Doe",
    "email": "john@example.com",
    "role": "citizen"
  }
}
```

#### Get Profile
```http
GET /api/auth/profile
Authorization: Bearer <access_token>

Response: 200 OK
{
  "user": {
    "id": 1,
    "full_name": "John Doe",
    "email": "john@example.com",
    "mobile": "9876543210",
    "role": "citizen",
    "address": "123 Street, City",
    "vehicle_number": "DL-01-AB-1234",
    "last_login": "2026-05-20T22:33:27",
    "created_at": "2026-05-20T22:00:00"
  }
}
```

#### Update Profile
```http
PUT /api/auth/profile
Authorization: Bearer <access_token>
Content-Type: application/json

{
  "full_name": "John Updated",
  "address": "New Address",
  "vehicle_number": "DL-01-CD-5678"
}

Response: 200 OK
{
  "success": true,
  "message": "Profile updated"
}
```

#### Change Password
```http
POST /api/auth/change-password
Authorization: Bearer <access_token>
Content-Type: application/json

{
  "old_password": "SecurePass123!",
  "new_password": "NewSecurePass456!"
}

Response: 200 OK
{
  "success": true,
  "message": "Password changed successfully"
}
```

#### Verify Token
```http
GET /api/auth/verify
Authorization: Bearer <access_token>

Response: 200 OK
{
  "valid": true,
  "user": {
    "id": 1,
    "full_name": "John Doe",
    "role": "citizen"
  }
}
```

#### Refresh Token
```http
POST /api/auth/refresh
Authorization: Bearer <refresh_token>

Response: 200 OK
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

#### Get All Users (Admin Only)
```http
GET /api/auth/admin/users?role=citizen&limit=10&offset=0
Authorization: Bearer <admin_access_token>

Response: 200 OK
{
  "success": true,
  "total": 42,
  "users": [
    {
      "id": 1,
      "full_name": "John Doe",
      "email": "john@example.com",
      "role": "citizen",
      "is_active": true
    }
  ]
}
```

#### Toggle User Status (Admin Only)
```http
PUT /api/auth/admin/users/1/status
Authorization: Bearer <admin_access_token>
Content-Type: application/json

{
  "is_active": false
}

Response: 200 OK
{
  "success": true,
  "message": "User deactivated"
}
```

## 🔑 Database Schema

### Users Table
```sql
CREATE TABLE users (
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
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## 🔐 Security Details

### Password Requirements
- Minimum 8 characters
- At least one uppercase letter
- At least one lowercase letter
- At least one digit
- At least one special character

### Password Strength Scoring
- 1: Weak (8+ chars)
- 2: Fair (12+ chars)
- 3: Good (uppercase + lowercase + digit)
- 4: Strong (includes special char)
- 5: Very Strong (all requirements met)

### JWT Configuration
- Access Token Expiry: 15 minutes (configurable)
- Refresh Token Expiry: 30 days (configurable)
- Algorithm: HS256
- Secret Key: Configurable via environment

### Bcrypt Settings
- Hashing Rounds: 10 (production-grade)
- Algorithm: bcrypt

## 🧪 Testing

### Test User Credentials

**Admin Account**
```
Email: admin@traffic.gov
Password: AdminPass@123
Role: Admin
```

**Officer Account**
```
Email: officer@traffic.gov
Password: OfficerPass@123
Role: Traffic Officer
```

**Citizen Account**
```
Email: citizen@traffic.gov
Password: CitizenPass@123
Role: Citizen
```

### API Testing with cURL

**Register**
```bash
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "full_name": "Test User",
    "email": "test@example.com",
    "mobile": "9876543210",
    "password": "TestPass@123",
    "confirm_password": "TestPass@123",
    "role": "citizen"
  }'
```

**Login**
```bash
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "TestPass@123"
  }'
```

**Get Profile**
```bash
curl -X GET http://localhost:5000/api/auth/profile \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

## 🌐 Frontend Components

### Authentication Pages
- **Login Page**: Email/password input, role display, remember me checkbox
- **Signup Page**: Complete registration form with validation
- **Forgot Password**: Password recovery flow (template ready)

### Reusable Components
- **PasswordInput**: Password field with show/hide toggle
- **FormInput**: Validated input field with error display
- **RoleSelector**: Dropdown for role selection
- **Toast**: Notification system for alerts
- **LoadingSpinner**: Loading indicator

### Dashboards
- **CitizenDashboard**: Chatbot, challan view, safety info
- **OfficerDashboard**: Violation management, analytics
- **AdminDashboard**: User management, system monitoring

## 🌓 Dark/Light Mode

- Toggle available in settings
- Persisted in localStorage
- Tailwind CSS dark mode support
- Professional color scheme for both themes

## 📱 Responsive Design

- Mobile-first approach
- Breakpoints: sm (640px), md (768px), lg (1024px), xl (1280px)
- Touch-friendly interface
- Optimized for all screen sizes

## 🐛 Error Handling

### Frontend
- Input validation before API calls
- User-friendly error messages
- Automatic retry logic for failed requests
- Graceful degradation

### Backend
- Request validation
- Comprehensive error responses
- Logging for debugging
- Proper HTTP status codes

## 📊 Logging

Backend logs are stored in the application. Key events logged:
- User registration
- Login attempts
- Password changes
- Authorization failures
- Database errors

## 🔄 Token Management

### Access Token Flow
1. User logs in with credentials
2. Backend generates access token (15 min expiry)
3. Frontend stores token in localStorage
4. Token sent in Authorization header for protected routes
5. When expired, use refresh token to get new access token

### Refresh Token Flow
1. Stored securely after login
2. Used to get new access token without re-login
3. Stored separately from access token
4. Longer expiry (30 days)

## 🚨 Common Issues

### "Invalid credentials" error
- Verify email is correct
- Check password hasn't been reset
- Confirm account is active

### "Token expired"
- Clear browser cache and localStorage
- Log in again
- Check server time synchronization

### CORS errors
- Verify frontend is on allowed origins
- Check CORS_ORIGINS in environment
- Ensure credentials are set correctly

### Database locked
- Restart Flask application
- Check no other process is using database
- Clear database locks

## 📞 Support & Documentation

- API Documentation: See above section
- Frontend Component Guide: Check component files for JSDoc
- Backend Module Guide: Check auth_backend.py and auth_routes.py
- Setup Issues: Run setup script and check logs

## 📄 License

This authentication system is part of the Smart Traffic Management Platform.

## 🎯 Next Steps

1. ✅ Backend setup complete
2. ✅ Frontend structure ready
3. Deploy to production server
4. Configure SSL/HTTPS
5. Setup email notifications
6. Implement 2FA (optional)
7. Add OAuth integration (optional)
8. Setup analytics tracking

---

**Version**: 1.0.0
**Last Updated**: 2026-05-20
**Status**: Production Ready
