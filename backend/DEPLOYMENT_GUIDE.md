# MyVault AI Backend - Railway Deployment Guide

## ✅ Deployment Status: READY

Your backend is now ready for deployment on Railway!

## What Was Fixed

### 1. **Environment Variables** ✓
- Added `load_dotenv()` to main.py
- Flask `SECRET_KEY` now loads from `$SECRET_KEY` environment variable
- Database path configurable via `$DATABASE_PATH`
- Port automatically detected from `$PORT` (Railway sets this)

### 2. **Database Initialization** ✓
- Added `db.create_all()` on startup
- Database tables auto-create on first run
- Uses SQLite which works on Railway

### 3. **Python Version** ✓
- Updated to Python 3.12.4 (supports all dependencies)
- Compatible with torch==2.2.2

### 4. **Docker Support** ✓
- Added Dockerfile for containerized deployment
- Includes tesseract-ocr system dependency for pytesseract
- Proper build and run configuration

### 5. **Configuration Files** ✓
- `.env.example` - Shows required environment variables
- `.gitignore` - Prevents committing secrets
- `railway.json` - Railway-specific configuration
- `Procfile` - Already configured for gunicorn

### 6. **Production Ready** ✓
- `debug=False` in production
- Rate limiting enabled
- Gunicorn as WSGI server
- Proper host binding (0.0.0.0)

## Railway Deployment Steps

### 1. **Prepare Your Repository**
```bash
# Push your code to GitHub
git init
git add .
git commit -m "Ready for Railway deployment"
git push origin main
```

### 2. **Set Environment Variables on Railway**
Go to Railway dashboard → Variables → Add:
```
FILE_SECRET_KEY=jWks6RDqZxN4tWOTrPAb7Ua01TQV2z25za5LCVj-N0g=
SECRET_KEY=your_strong_secret_key_here_change_in_production
```

### 3. **Deploy on Railway**
```bash
# Install Railway CLI
npm install -g @railway/cli

# Login to Railway
railway login

# Link project
railway link

# Deploy
railway up
```

Or connect GitHub repo directly in Railway dashboard.

### 4. **Verify Deployment**
- Visit `https://your-app.railway.app/`
- Should see: "MyVault AI backend is running."

## Available Endpoints

- `GET /` - Health check
- `POST /register` - Create new account
- `POST /login` - Get JWT token
- `POST /upload` - Upload encrypted file
- `POST /ask` - Query AI with memory search

## Important Notes

⚠️ **Security**: The `SECRET_KEY` in `.env` is for development only. Set a strong random key in Railway dashboard.

⚠️ **Database**: SQLite works for Railway but is limited. For production scale, consider PostgreSQL.

⚠️ **OpenAI Integration**: `ai_engine.py` requires OpenAI API key (currently unused in routes).

## Troubleshooting

### Port Issues
Railway automatically assigns a PORT. The app handles this correctly.

### Database Issues
If you get database errors:
```bash
railway run python -c "from main import db, app; app.app_context().push(); db.create_all()"
```

### Memory Issues
Torch and transformers are heavy. Railway supports this but ensure sufficient memory allocation.

## Next Steps

1. Add PostgreSQL for production-grade database
2. Add Redis for rate limiting backend
3. Implement OpenAI integration in routes
4. Add request validation schemas
5. Set up monitoring and logging

---
**Status**: Ready to deploy! All critical issues resolved. ✅
