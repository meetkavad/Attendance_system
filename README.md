# Smart Attendance Management System

A modern web-based attendance management portal for schools with separate dashboards for teachers and students.

## 📋 Features

### Teacher Features
- ✅ Login and secure dashboard
- ✅ Select class and mark attendance (Present/Absent)
- ✅ View daily attendance records
- ✅ View monthly attendance summaries
- ✅ Export attendance as CSV
- ✅ Auto-generated attendance percentage per student

### Student Features
- ✅ Login and view personal attendance
- ✅ Daily attendance view
- ✅ Monthly summary with statistics
- ✅ Download attendance report as CSV
- ✅ Attendance percentage calculation

## 🛠️ Tech Stack

### Backend
- **Django** - Web framework
- **Django REST Framework** - API development
- **SimpleJWT** - JWT authentication
- **Django CORS Headers** - CORS support
- **SQLite/PostgreSQL** - Database

### Frontend
- **Next.js 14** - React framework with App Router
- **Tailwind CSS** - Utility-first CSS
- **Axios** - HTTP client
- **TypeScript** - Type safety

## 📁 Project Structure

```
attendance-system/
├── backend/
│   ├── attendance_system/          # Main project settings
│   │   ├── settings.py
│   │   ├── urls.py
│   │   ├── asgi.py
│   │   └── wsgi.py
│   ├── apps/
│   │   ├── auth_app/              # Authentication & user management
│   │   │   ├── models.py
│   │   │   ├── serializers.py
│   │   │   ├── views.py
│   │   │   └── urls.py
│   │   └── attendance_app/         # Attendance management
│   │       ├── models.py
│   │       ├── serializers.py
│   │       ├── views.py
│   │       └── urls.py
│   ├── manage.py
│   └── requirements.txt
│
└── frontend/
    ├── src/
    │   ├── app/
    │   │   ├── login/              # Login page
    │   │   ├── teacher/            # Teacher dashboard
    │   │   │   └── dashboard/
    │   │   ├── student/            # Student dashboard
    │   │   │   └── dashboard/
    │   │   ├── layout.tsx
    │   │   ├── page.tsx
    │   │   └── globals.css
    │   ├── lib/
    │   │   ├── api.ts              # Axios configuration
    │   │   ├── auth.ts             # Auth helpers
    │   │   └── protectedRoute.tsx
    │   └── components/
    ├── package.json
    ├── next.config.js
    ├── tailwind.config.ts
    └── tsconfig.json
```

## 🗄️ Database Schema

### Users Table
```
CustomUser (extends Django User)
- id (PK)
- username (unique)
- email
- password (hashed)
- first_name
- last_name
- role (teacher/student)
- phone
- date_of_birth
- date_joined
```

### Classes Table
```
Class
- id (PK)
- name (unique, e.g., "Class 10-A")
- teacher_id (FK to CustomUser, role=teacher)
- created_at
```

### StudentClass Table (M2M)
```
StudentClass
- id (PK)
- student_id (FK to CustomUser, role=student)
- class_obj_id (FK to Class)
- enrollment_date
- unique_together: (student, class_obj)
```

### Attendance Table
```
Attendance
- id (PK)
- student_id (FK to CustomUser, role=student)
- class_obj_id (FK to Class)
- date
- status (present/absent)
- created_at
- updated_at
- unique_together: (student, class_obj, date)
```

## 🚀 Setup Instructions

### Prerequisites
- Python 3.10+
- Node.js 18+
- Git

### Backend Setup

1. **Navigate to backend directory**
```bash
cd attendance-system/backend
```

2. **Create virtual environment**
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Run migrations**
```bash
python manage.py makemigrations
python manage.py migrate
```

5. **Create superuser (for admin panel)**
```bash
python manage.py createsuperuser
# Username: admin
# Email: admin@example.com
# Password: admin123
```

6. **Run development server**
```bash
python manage.py runserver
```
Backend will be available at `http://localhost:8000`

### Frontend Setup

1. **Navigate to frontend directory**
```bash
cd attendance-system/frontend
```

2. **Install dependencies**
```bash
npm install
```

3. **Set environment variables** (create `.env.local`)
```
NEXT_PUBLIC_API_URL=http://localhost:8000/api
```

4. **Run development server**
```bash
npm run dev
```
Frontend will be available at `http://localhost:3000`

## 📡 API Endpoints

### Authentication
- `POST /api/auth/login/` - User login
- `POST /api/auth/refresh/` - Refresh access token

### User Management
- `POST /api/users/register/` - Register new user
- `GET /api/users/me/` - Get current user info
- `GET /api/users/` - List all users (admin only)

### Classes
- `GET /api/classes/` - List user's classes
- `POST /api/classes/` - Create class (teacher only)
- `GET /api/classes/{id}/` - Get class details

### Attendance
- `POST /api/attendance/mark_bulk/` - Mark attendance for multiple students
- `GET /api/attendance/daily/?date=YYYY-MM-DD&class_id=X` - Get daily attendance
- `GET /api/attendance/monthly/?month=M&year=YYYY` - Get monthly attendance
- `GET /api/attendance/report/` - Get attendance percentage report
- `GET /api/attendance/export_csv/?class_id=X` - Export attendance as CSV

## 🔐 Authentication Flow

1. User logs in with username and password
2. Backend returns `access_token` and `refresh_token`
3. Tokens are stored in localStorage
4. Each API request includes `Authorization: Bearer {access_token}` header
5. If token expires, refresh token is used to get a new access token
6. If refresh fails, user is redirected to login

## 🎯 Default Test Credentials

**Teacher:**
- Username: `teacher`
- Password: `password123`

**Student:**
- Username: `student1`
- Password: `password123`

## 📝 API Response Examples

### Login Response
```json
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "user": {
    "id": 1,
    "username": "teacher",
    "email": "teacher@example.com",
    "role": "teacher"
  }
}
```

### Mark Attendance Response
```json
{
  "message": "Marked 25 attendances",
  "errors": null
}
```

### Attendance Report Response
```json
{
  "student_id": 5,
  "student_name": "Student 1",
  "total_days": 20,
  "present_days": 18,
  "absent_days": 2,
  "percentage": 90.0
}
```

## 🚨 Important Configuration

### Django Settings
Edit `backend/attendance_system/settings.py`:

```python
# CORS Configuration
CORS_ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    # Add production URL here
]

# JWT Configuration
SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(hours=24),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=7),
}

# Database (default: SQLite)
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# For PostgreSQL, use:
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'attendance_db',
        'USER': 'postgres',
        'PASSWORD': 'password',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

## 🔄 Common Workflows

### Mark Attendance (Teacher)
1. Login as teacher
2. Select class from dropdown
3. Select date
4. Mark each student as Present/Absent
5. Click "Save Attendance"
6. Optionally export as CSV

### View Attendance (Student)
1. Login as student
2. View attendance summary (total, present, absent, percentage)
3. Select month to view detailed records
4. Download report as CSV