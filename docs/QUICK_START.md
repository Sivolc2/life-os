# LifeOS Quick Start Guide

Get your LifeOS social graph up and running in 5 minutes.

## Prerequisites

- Node.js 18+ and pnpm
- Python 3.8+
- OpenRouter API key (get from https://openrouter.ai/)

## Installation

### 1. Clone and Install Dependencies

```bash
# If you're here, you probably already have the repo
cd life-os

# Install Node dependencies
pnpm install

# Create Python virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install Python dependencies
pip install -r repo_src/backend/requirements.txt
```

### 2. Configure Environment

```bash
# Copy frontend example
cd repo_src/frontend
cp .env.example .env

# Copy backend example (or create .env in project root)
cd ../backend
cp .env.example .env

# Edit .env and add your OpenRouter API key
# OPENROUTER_API_KEY=sk-or-v1-xxxxx
```

**Get your OpenRouter API key:**
1. Visit https://openrouter.ai/
2. Sign up/login
3. Go to Keys section
4. Create new key
5. Copy and paste into `.env`

### 3. Start the Application

```bash
# From project root
pnpm dev
```

This starts:
- ✅ Backend API: http://localhost:8000
- ✅ Frontend App: http://localhost:5173

## Your First Session

### 1. Open the App

Navigate to: **http://localhost:5173**

You should see:
- Empty social graph message
- Text ingestion button/link
- Navigation menu

### 2. Ingest Some Text

Click "Ingest Text" or navigate to `/ingest`

Paste this sample text:

```
Had a productive meeting with Sarah Johnson from TechCorp today.
She's the VP of Engineering and shared some interesting insights
about their ML infrastructure. We discussed potential collaboration
on the data pipeline project.

Later, I grabbed coffee with Mike Chen who recently joined StartupXYZ
as a senior backend engineer. He's working on some cool distributed
systems stuff and mentioned they're hiring. Mike and Sarah actually
worked together at their previous company, so I should introduce them.

Also need to follow up with Emma Rodriguez about the conference
next month. She's organizing a panel on AI ethics and asked if
I'd be interested in participating.
```

Click **"Ingest Text"**

You should see:
- ✅ Found 3 entities
- ✅ Created 3 new people
- ✅ Recorded 3 interactions

### 3. View Your Social Graph

Click "Home" or navigate to `/`

You should see:
- 3 person cards (Sarah, Mike, Emma)
- Their relationships (colleague, etc.)
- Last interaction times

### 4. View Person Details

Click on any person card

You should see:
- Full profile information
- Recent interactions
- Contact information

### 5. Enrich a Profile

On a person's detail page, click **"Enrich Profile"**

This uses Claude AI to analyze interactions and extract:
- Professional background
- Goals and interests
- Key information
- Relationship context

**Note:** Requires valid OpenRouter API key

### 6. Search and Filter

On the home page:
- Use search box to find people by name
- Filter by relationship type
- Results update in real-time

## Verify Everything Works

### ✅ Checklist

- [ ] Backend starts without errors
- [ ] Frontend loads at localhost:5173
- [ ] Can access API docs at localhost:8000/docs
- [ ] Text ingestion creates people
- [ ] People appear on home page
- [ ] Can click person to view details
- [ ] Profile enrichment works (with API key)
- [ ] Search/filter works
- [ ] No console errors

### Common Issues

**Backend won't start:**
```bash
# Check Python dependencies
pip list | grep fastapi

# Re-install if needed
pip install -r repo_src/backend/requirements.txt
```

**Frontend won't start:**
```bash
# Check Node version
node --version  # Should be 18+

# Clear and reinstall
rm -rf node_modules
pnpm install
```

**API calls failing:**
- Check backend is running on port 8000
- Check `VITE_API_URL` in frontend/.env
- Check browser console for CORS errors
- Verify backend CORS allows localhost:5173

**Enrichment not working:**
- Verify `OPENROUTER_API_KEY` is set
- Check key is valid at openrouter.ai
- Look for error messages in backend terminal
- Ensure person has interactions to analyze

## Next Steps

### Explore the API

Visit **http://localhost:8000/docs** for interactive API documentation.

Try these endpoints:
- `GET /api/social-graph/people` - List all people
- `GET /api/social-graph/stats` - View statistics
- `POST /api/social-graph/people/{id}/enrich` - Enrich profile

### Add More Data

Sources to ingest:
- Meeting transcripts
- Email threads (remove sensitive info)
- Chat logs
- Notes from conversations
- LinkedIn profiles (copy-paste)

### Generate Wikis

```bash
# From backend
curl -X POST http://localhost:8000/api/social-graph/wiki/generate

# Wikis saved to ./wiki_output/
```

### Customize

**Change relationship types:**
Edit `repo_src/frontend/src/components/PersonList.tsx`:
```typescript
<option value="mentor">Mentors</option>
<option value="client">Clients</option>
<option value="partner">Partners</option>
```

**Change AI model:**
Edit `.env`:
```bash
OPENROUTER_MODEL=anthropic/claude-3-haiku  # Faster, cheaper
# or
OPENROUTER_MODEL=anthropic/claude-3.5-sonnet  # Better quality
```

## Architecture at a Glance

```
┌─────────────────────────────────────────────────────┐
│  Frontend (React + TypeScript)                      │
│  - PersonList: Browse people                        │
│  - TextIngestion: Add data                          │
│  - PersonDetail: View profiles                      │
└─────────────┬───────────────────────────────────────┘
              │ HTTP/REST
              │
┌─────────────▼───────────────────────────────────────┐
│  Backend (FastAPI + SQLAlchemy)                     │
│  - /api/social-graph/people  (CRUD)                 │
│  - /api/social-graph/ingest  (Entity extraction)    │
│  - /api/social-graph/enrich  (Claude AI)            │
└─────────────┬───────────────────────────────────────┘
              │
              ├─── SQLite Database (people, interactions)
              │
              └─── OpenRouter API (Claude AI)
```

## Project Structure

```
life-os/
├── repo_src/
│   ├── backend/
│   │   ├── main.py              # FastAPI app
│   │   ├── database/            # SQLAlchemy models
│   │   ├── functions/           # API routes
│   │   ├── adapters/            # Claude, external APIs
│   │   ├── pipelines/           # Business logic
│   │   └── requirements.txt     # Python deps
│   │
│   └── frontend/
│       ├── src/
│       │   ├── components/      # React components
│       │   ├── services/api.ts  # API client
│       │   ├── types/           # TypeScript types
│       │   └── App.tsx          # Main app
│       └── package.json         # Node deps
│
├── docs/                        # Documentation
│   ├── INTEGRATION_GUIDE.md    # Full integration details
│   ├── API_REFERENCE.md        # Complete API docs
│   └── SETUP_BACKEND.md        # Backend setup
│
└── package.json                # Monorepo root
```

## Database Location

SQLite database is created automatically at:
```
./app_default.db
```

To reset everything:
```bash
rm app_default.db
pnpm dev:backend  # Creates fresh database
```

## Development Tips

### Hot Reload

Both frontend and backend support hot reload:
- Edit frontend files → browser refreshes automatically
- Edit backend files → server reloads automatically

### View Logs

**Backend logs:**
- Terminal running `pnpm dev:backend`
- Shows incoming requests, errors, database queries

**Frontend logs:**
- Browser console (F12)
- Shows API calls, component renders, errors

### Debug Database

```bash
# Install SQLite viewer
brew install sqlite  # macOS
# or download from sqlite.org

# Open database
sqlite3 app_default.db

# View tables
.tables

# Query people
SELECT * FROM people;

# Count interactions
SELECT COUNT(*) FROM interactions;

# Exit
.exit
```

## Production Deployment

For production setup, see:
- **Backend Deploy**: `/docs/SETUP_BACKEND.md`
- **Frontend Deploy**: Build with `pnpm build`, serve from `dist/`

Key changes for production:
1. Use PostgreSQL instead of SQLite
2. Set proper CORS origins
3. Use environment-specific configs
4. Enable HTTPS
5. Add authentication
6. Set up monitoring

## Getting Help

- **API Docs**: http://localhost:8000/docs (when running)
- **Integration Guide**: `/docs/INTEGRATION_GUIDE.md`
- **Backend Reference**: `/docs/BACKEND_SUMMARY.md`
- **OpenRouter Help**: https://openrouter.ai/docs

## What's Next?

Now that you have LifeOS running:

1. **Add your own data** - Ingest real transcripts and notes
2. **Enrich profiles** - Let Claude analyze your interactions
3. **Build relationships** - Add connections between people
4. **Generate wikis** - Create Markdown files for Obsidian
5. **Customize** - Extend with your own features

Enjoy building your personal social graph! 🎉
