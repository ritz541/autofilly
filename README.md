# Autofilly - Job Application Autofill System

A web application that stores your job profile information and provides API tokens for a browser extension to autofill job applications.

## Features

- **User Authentication**: Secure signup and login with session-based authentication
- **Profile Management**: Store and manage your job profile (education, experience, skills, etc.)
- **API Token System**: Generate tokens for browser extension access
- **Browser Extension**: (Phase 2) Chrome extension to autofill job forms

## Quick Start

1. **Clone and Setup**
   ```bash
   cd autofilly
   cp .env.example .env
   # Edit .env with your database credentials
   ```

2. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Initialize Database**
   - Run the SQL script in `backend/scripts/init_db.sql` on your Supabase/Postgres database

4. **Run the Application**
   ```bash
   cd backend
   uvicorn app.main:app --reload
   ```

5. **Access the App**
   - Open http://localhost:8000
   - Sign up for an account
   - Fill in your profile
   - Generate API tokens for the extension

## Project Structure

```
autofilly/
├── backend/           # FastAPI application
│   ├── app/          # Main application code
│   │   ├── auth/     # Authentication routes
│   │   ├── profile/  # Profile management
│   │   ├── tokens/   # API token management
│   │   ├── templates/ # Jinja2 HTML templates
│   │   └── static/   # CSS/JS assets
│   └── scripts/      # Database initialization
├── extension/        # Chrome extension (Phase 2)
└── requirements.txt
```

## API Endpoints

### Authentication
- `GET /auth/signup` - Signup page
- `POST /auth/signup` - Create account
- `GET /auth/login` - Login page
- `POST /auth/login` - Authenticate
- `GET /auth/logout` - Logout

### Profile
- `GET /dashboard` - View/edit profile
- `POST /dashboard/profile` - Update profile
- `GET /me/profile` - Get profile (JSON)
- `PUT /me/profile` - Update profile (JSON)

### Tokens
- `GET /tokens` - Manage tokens
- `POST /tokens/create` - Generate new token
- `POST /tokens/{token_id}/deactivate` - Deactivate token

### Extension API
- `GET /ext/profile?token=<token>` - Fetch profile data (for extension)

## Environment Variables

See `.env.example` for required configuration.

## License

MIT
