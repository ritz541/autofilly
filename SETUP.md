# Autofilly Setup Guide

## Quick Start

### 1. Set Up Environment

```bash
# Navigate to project
cd /home/ritz/Code/Projects/autofilly

# Copy environment file
cp .env.example .env

# Edit .env with your Supabase credentials
nano .env
```

Update the `.env` file with your actual database credentials:
```env
DATABASE_URL=postgresql://postgres:YOUR_PASSWORD@YOUR_HOST:5432/postgres
SECRET_KEY=generate_a_long_random_string_here
```

### 2. Install Dependencies

```bash
# Create virtual environment (recommended)
python3 -m venv venv
source venv/bin/activate

# Install requirements
pip install -r requirements.txt
```

### 3. Initialize Database

Connect to your Supabase/PostgreSQL database and run:
```bash
psql $DATABASE_URL < backend/scripts/init_db.sql
```

Or use the Supabase SQL editor to paste the contents of `backend/scripts/init_db.sql`.

### 4. Run the Application

```bash
# Option 1: Using the run script
chmod +x run.sh
./run.sh

# Option 2: Direct uvicorn command
cd backend
uvicorn app.main:app --reload
```

The app will be available at: http://localhost:8000

### 5. Test the Application

1. Open http://localhost:8000
2. Click "Sign up" and create an account
3. Fill in your profile information
4. Go to "API Tokens" and generate a token
5. Copy the token for use with the extension

## Browser Extension Setup (Phase 2)

### Load Extension in Chrome

1. Open Chrome and go to `chrome://extensions/`
2. Enable "Developer mode" (top right)
3. Click "Load unpacked"
4. Select the `/home/ritz/Code/Projects/autofilly/extension` folder
5. The extension should now appear in your extensions list

### Configure Extension

1. Click the Autofilly extension icon
2. Click "Open Settings"
3. Enter your API URL (e.g., `http://localhost:8000`)
4. Paste your API token from the dashboard
5. Click "Save Settings"
6. Click "Test Connection" to verify

### Use Extension

1. Navigate to any job application form
2. Click the Autofilly extension icon
3. Click "Autofill Current Page"
4. Your profile data will be filled into matching fields

## Project Structure

```
autofilly/
├── backend/
│   ├── app/
│   │   ├── auth/              # Authentication routes
│   │   ├── profile/           # Profile management
│   │   ├── tokens/            # Token management
│   │   ├── templates/         # Jinja2 HTML templates
│   │   ├── static/            # CSS and JavaScript
│   │   ├── main.py            # FastAPI app entry point
│   │   ├── config.py          # Configuration
│   │   ├── database.py        # Database setup
│   │   ├── models.py          # SQLAlchemy models
│   │   ├── schemas.py         # Pydantic schemas
│   │   ├── security.py        # Password & session handling
│   │   └── dependencies.py    # FastAPI dependencies
│   └── scripts/
│       └── init_db.sql        # Database initialization
├── extension/                 # Chrome extension
│   ├── manifest.json
│   ├── content.js             # Page autofill logic
│   ├── background.js          # Background tasks
│   ├── popup.html/js          # Extension popup
│   └── options.html/js        # Settings page
├── requirements.txt
├── .env.example
└── README.md
```

## API Endpoints

### Web Interface
- `GET /` - Home (redirects to dashboard or login)
- `GET /auth/signup` - Signup page
- `POST /auth/signup` - Create account
- `GET /auth/login` - Login page
- `POST /auth/login` - Authenticate
- `GET /auth/logout` - Logout
- `GET /dashboard` - Profile management
- `POST /dashboard/profile` - Update profile
- `GET /tokens` - Token management
- `POST /tokens/create` - Generate token
- `POST /tokens/{id}/deactivate` - Deactivate token

### JSON API
- `GET /me/profile` - Get profile (JSON)
- `PUT /me/profile` - Update profile (JSON)

### Extension API
- `GET /ext/profile?token=<token>` - Get profile data

## Database Schema

### users
- `id` (UUID, PK)
- `email` (TEXT, UNIQUE)
- `password_hash` (TEXT)
- `created_at` (TIMESTAMP)

### profiles
- `id` (UUID, PK)
- `user_id` (UUID, FK → users)
- `full_name` (TEXT)
- `phone` (TEXT)
- `location` (TEXT)
- `headline` (TEXT)
- `about` (TEXT)
- `skills` (TEXT[])
- `github_url` (TEXT)
- `linkedin_url` (TEXT)
- `portfolio_url` (TEXT)
- `created_at` (TIMESTAMP)
- `updated_at` (TIMESTAMP)

### api_tokens
- `id` (UUID, PK)
- `user_id` (UUID, FK → users)
- `token` (TEXT, UNIQUE)
- `description` (TEXT)
- `is_active` (BOOLEAN)
- `created_at` (TIMESTAMP)

## Security Features

- Password hashing with bcrypt
- Session-based authentication with signed cookies
- HTTP-only cookies to prevent XSS
- Token-based API authentication for extension
- Token deactivation support

## Troubleshooting

### Database Connection Issues
- Verify `DATABASE_URL` in `.env`
- Check Supabase connection pooling settings
- Ensure your IP is whitelisted in Supabase

### Extension Not Filling Forms
- Check API token is valid and active
- Verify API URL in extension settings
- Check browser console for errors
- Ensure CORS is configured if using different domain

### Session Expires Too Quickly
- Adjust `SESSION_EXPIRE_HOURS` in `.env`
- Default is 24 hours

## Next Steps

1. **Add Education & Experience**: Extend the profile model to include education history and work experience
2. **File Uploads**: Add resume upload functionality
3. **Multi-language Support**: Add i18n for templates
4. **Export Profile**: Add PDF/JSON export of profile
5. **Advanced Matching**: Improve form field detection in extension
6. **Analytics**: Track which sites the extension is used on

## Support

For issues or questions, check:
- Database logs in Supabase
- Browser console (F12)
- Extension console (`chrome://extensions/` → Details → Inspect views)
- Backend logs from uvicorn
