# LifeOS Backend Setup Guide

## Quick Start

### 1. Install Dependencies

From the project root:

```bash
# Create virtual environment (if not exists)
python -m venv .venv

# Activate virtual environment
source .venv/bin/activate  # On macOS/Linux
# or
.venv\Scripts\activate  # On Windows

# Install Python dependencies
pip install -r repo_src/backend/requirements.txt
```

### 2. Set Environment Variables

Create a `.env` file in the project root:

```bash
# .env
OPENROUTER_API_KEY=your_api_key_here
OPENROUTER_MODEL=anthropic/claude-3.5-sonnet  # optional, this is the default
DATABASE_URL=sqlite:///app_default.db
PORT=8000
LOG_LEVEL=info
```

Or create `.env` in `repo_src/backend/`:

```bash
cd repo_src/backend
cp .env.example .env
# Edit .env and add your OPENROUTER_API_KEY
```

**Note:** The backend uses OpenRouter to access Claude API. Get your API key from https://openrouter.ai/

### 3. Start the Backend

#### Option A: Using pnpm (recommended)
```bash
# From project root
pnpm dev:backend
```

#### Option B: Using Python directly
```bash
# From project root (NOT from backend directory)
source .venv/bin/activate
uvicorn repo_src.backend.main:app --reload --port 8000
```

### 4. Verify It's Running

Open your browser to:
- API: http://localhost:8000
- Interactive Docs: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

You should see:
```json
{
  "message": "Welcome to the Backend API. Database is initialized."
}
```

## Troubleshooting

### ModuleNotFoundError: No module named 'anthropic'

**Problem:** Dependencies not installed.

**Solution:**
```bash
source .venv/bin/activate
pip install -r repo_src/backend/requirements.txt
```

### ModuleNotFoundError: No module named 'repo_src'

**Problem:** Running from wrong directory.

**Solution:** Always run from the project root, not from `repo_src/backend/`.

```bash
# Wrong ❌
cd repo_src/backend
python main.py

# Correct ✅
# From project root:
uvicorn repo_src.backend.main:app --reload
```

### ImportError: attempted relative import with no known parent package

**Problem:** Python path not set correctly.

**Solution:** Use the full module path when running:
```bash
uvicorn repo_src.backend.main:app --reload
```

### Database errors

**Problem:** Database not initialized.

**Solution:** The database is automatically initialized on first startup. If you see errors:
```bash
# Delete the old database
rm app_default.db

# Restart the backend
pnpm dev:backend
```

### OPENROUTER_API_KEY not set

**Problem:** Environment variable missing.

**Solution:**
1. Get an API key from https://openrouter.ai/
2. Add it to your `.env` file:
   ```
   OPENROUTER_API_KEY=sk-or-...
   ```
3. Restart the backend

**Note:** The backend will start without the API key, but AI-powered features (profile enrichment) won't work.

## Development Workflow

### Making Changes

1. **Edit code** in `repo_src/backend/`
2. **Changes auto-reload** when using `--reload` flag
3. **Check logs** in terminal for errors
4. **Test in browser** at http://localhost:8000/docs

### Adding New Dependencies

```bash
# Add to requirements.txt
echo "new-package==1.0.0" >> repo_src/backend/requirements.txt

# Install
pip install -r repo_src/backend/requirements.txt
```

### Running Tests

```bash
cd repo_src/backend
pytest tests/
```

### Database Migrations

The current setup uses automatic table creation. For production, you should use Alembic:

```bash
# Install Alembic
pip install alembic

# Initialize
cd repo_src/backend
alembic init alembic

# Create migration
alembic revision --autogenerate -m "Initial tables"

# Apply migration
alembic upgrade head
```

## Project Structure

```
life-os/
├── .venv/                    # Virtual environment
├── .env                      # Environment variables (gitignored)
├── app_default.db            # SQLite database (auto-created)
├── wiki_output/              # Generated wiki files (auto-created)
└── repo_src/
    └── backend/
        ├── main.py           # FastAPI app entry point
        ├── requirements.txt  # Python dependencies
        ├── database/         # SQLAlchemy models
        ├── data/             # Pydantic schemas
        ├── functions/        # API endpoints
        ├── adapters/         # External service wrappers
        ├── pipelines/        # Business logic orchestration
        ├── services/         # Additional services
        └── tests/            # Test files
```

## Running in Production

### 1. Use Production Server

Don't use `--reload` in production:

```bash
uvicorn repo_src.backend.main:app --host 0.0.0.0 --port 8000 --workers 4
```

Or use Gunicorn with Uvicorn workers:

```bash
pip install gunicorn
gunicorn repo_src.backend.main:app -w 4 -k uvicorn.workers.UvicornWorker
```

### 2. Use PostgreSQL

Update `.env`:
```bash
DATABASE_URL=postgresql://user:password@localhost/lifeos
```

Install PostgreSQL driver:
```bash
pip install psycopg2-binary
```

### 3. Set Up Proper Secrets Management

Use AWS Secrets Manager, HashiCorp Vault, or similar instead of `.env` files.

### 4. Enable HTTPS

Use a reverse proxy like Nginx or Caddy:

```nginx
server {
    listen 443 ssl;
    server_name api.lifeos.com;

    ssl_certificate /path/to/cert.pem;
    ssl_certificate_key /path/to/key.pem;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### 5. Set Up Monitoring

- Use Sentry for error tracking
- Set up health check endpoints
- Monitor API response times
- Track Claude API usage

## Common Commands

```bash
# Start backend
pnpm dev:backend

# Start with specific port
PORT=8080 pnpm dev:backend

# Run tests
cd repo_src/backend && pytest

# Check code style
cd repo_src/backend && black . --check

# Format code
cd repo_src/backend && black .

# Type checking
cd repo_src/backend && mypy .

# Generate requirements.txt from installed packages
pip freeze > repo_src/backend/requirements.txt

# Clean Python cache
find . -type d -name __pycache__ -exec rm -r {} +
find . -type f -name "*.pyc" -delete
```

## API Testing with curl

```bash
# Health check
curl http://localhost:8000/

# List people
curl http://localhost:8000/api/social-graph/people

# Create person
curl -X POST http://localhost:8000/api/social-graph/people \
  -H "Content-Type: application/json" \
  -d '{"name": "John Doe", "relationship_to_user": "friend"}'

# Get person
curl http://localhost:8000/api/social-graph/people/1

# Add interaction
curl -X POST http://localhost:8000/api/social-graph/interactions \
  -H "Content-Type: application/json" \
  -d '{
    "person_id": 1,
    "content": "Had coffee and discussed ML",
    "interaction_date": "2024-01-15T10:00:00Z"
  }'

# Enrich profile
curl -X POST http://localhost:8000/api/social-graph/people/1/enrich

# Generate wiki
curl -X POST http://localhost:8000/api/social-graph/wiki/generate \
  -H "Content-Type: application/json" \
  -d '{"person_id": 1}'

# Get stats
curl http://localhost:8000/api/social-graph/stats
```

## Next Steps

1. ✅ Set up environment and install dependencies
2. ✅ Start the backend server
3. ✅ Test endpoints using Swagger UI
4. 📝 Set up the frontend to consume the API
5. 📝 Add authentication/authorization
6. 📝 Set up production database
7. 📝 Deploy to production

For frontend integration, see: `/docs/BACKEND_SUMMARY.md`

For API reference, see: `/docs/API_REFERENCE.md`
