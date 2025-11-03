# LifeOS Quick Start Guide

## 🎯 Quick Start (Choose One)

### Option 1: Start Everything (macOS only)
```bash
./start_all.sh
```

### Option 2: Start Manually

**Terminal 1 - Backend:**
```bash
./start_backend.sh
```

**Terminal 2 - Frontend:**
```bash
./start_frontend.sh
```

## 🌐 Access the Application

Once both servers are running:

- **Frontend UI:** http://localhost:5173
- **Backend API:** http://localhost:8000
- **API Documentation:** http://localhost:8000/docs

## ✨ Features

### Frontend Actions

1. **💾 Save State** - Export current database to JSON
   - Creates: `repo_src/backend/data_state/lifeos_state.json`
   - Prevents need to re-index files

2. **📖 Generate Wiki** - Creates markdown wiki pages
   - Output: `wiki_output/` directory
   - Individual pages for each person
   - Index page with all people

3. **📥 Ingest Text** - Process new text/files
   - Add notes, transcripts, messages
   - Automatically extracts people and relationships

4. **🎲 Load Sample Data** - Quick demo with sample files

## 🔧 Technical Details

### Backend
- **Framework:** FastAPI + SQLAlchemy
- **Database:** SQLite (`app_default.db`)
- **AI:** OpenAI API (via OpenRouter)
- **NLP:** spaCy for entity extraction
- **Port:** 8000

### Frontend
- **Framework:** React + TypeScript
- **Build Tool:** Vite
- **Router:** React Router
- **Port:** 5173

### State Persistence

The backend automatically:
1. **On Startup:** Loads `data_state/lifeos_state.json` if database is empty
2. **Manual Export:** Click "Save State" to create/update the JSON file
3. **Prevents Re-indexing:** Stored state avoids re-processing files

## 📝 Common Tasks

### Export Current State
```bash
curl -X POST http://localhost:8000/api/social-graph/state/export
```

### Generate Wiki Pages
```bash
curl -X POST http://localhost:8000/api/social-graph/wiki/generate \
  -H "Content-Type: application/json" \
  -d '{}'
```

### Check Statistics
```bash
curl http://localhost:8000/api/social-graph/stats
```

## 🛠️ Development Setup

The backend uses a virtual environment:

```bash
cd repo_src/backend
source venv/bin/activate  # Activate venv
pip list                  # Check installed packages
```

## 📂 Key Files

- `repo_src/backend/main.py` - Backend entry point
- `repo_src/frontend/src/pages/HomePage.tsx` - Main UI
- `repo_src/backend/services/state_manager.py` - State persistence
- `repo_src/backend/services/wiki_generation.py` - Wiki generation
- `data_state/lifeos_state.json` - Persistent state file
- `wiki_output/` - Generated wiki pages

## 🚨 Troubleshooting

### Backend won't start
```bash
cd repo_src/backend
source venv/bin/activate
pip install -r requirements.txt
```

### Frontend won't start
```bash
cd repo_src/frontend
pnpm install
```

### Port already in use
The frontend will automatically try the next available port (e.g., 5174).
Backend uses port 8000 by default.

## 🎓 Next Steps

1. Click **Load Sample Data** to populate with examples
2. Click **Save State** to preserve the data
3. Click **Generate Wiki** to create markdown files
4. Navigate to **Ingest Text** to add your own data

Enjoy using LifeOS!
