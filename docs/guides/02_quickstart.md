# LifeOS Quick Start Guide

This guide will help you get the LifeOS backend up and running in minutes.

## Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- Optional: Anthropic API key for Claude-powered features

## Installation

### 1. Install Dependencies

```bash
cd repo_src/backend
pip install -r requirements.txt
```

### 2. Install NLP Model (Optional but Recommended)

For better entity extraction:

```bash
python -m spacy download en_core_web_sm
```

### 3. Configure Environment

Create a `.env` file in `repo_src/backend/`:

```bash
# Optional: For Claude-powered enrichment
ANTHROPIC_API_KEY=your_api_key_here

# Database
DATABASE_URL=sqlite:///./lifeos.db

# Server
PORT=8000
LOG_LEVEL=INFO
```

**Note:** The system will work without an API key, but profile enrichment features will be limited.

### 4. Start the Server

From the project root:

```bash
cd repo_src/backend
python -m uvicorn repo_src.backend.main:app --reload --app-dir ../..
```

Or use the npm script:

```bash
npm run dev
```

The server will start at `http://localhost:8000`

## First Steps

### 1. Verify the Server is Running

Open your browser and visit:
- API Docs: http://localhost:8000/docs
- API Status: http://localhost:8000/

### 2. Ingest Your First Text

Use curl or any HTTP client:

```bash
curl -X POST http://localhost:8000/api/social-graph/ingest \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Had a productive meeting with Alice Johnson, who is the VP of Engineering at TechCorp. We discussed the new AI project and she introduced me to her colleague Bob Smith, the lead data scientist.",
    "source_type": "meeting_notes",
    "source_id": "meeting-001"
  }'
```

You should see a response like:

```json
{
  "message": "Text ingestion completed successfully",
  "entities_found": 2,
  "people_created": 2,
  "people_updated": 0,
  "interactions_created": 2,
  "extracted_entities": [
    {
      "name": "Alice Johnson",
      "context": "Had a productive meeting with Alice Johnson...",
      "confidence": 0.7
    },
    {
      "name": "Bob Smith",
      "context": "...introduced me to her colleague Bob Smith...",
      "confidence": 0.7
    }
  ]
}
```

### 3. View Your People

```bash
curl http://localhost:8000/api/social-graph/people
```

### 4. Generate Wiki Pages

```bash
curl -X POST http://localhost:8000/api/social-graph/wiki/generate \
  -H "Content-Type: application/json" \
  -d '{}'
```

Check the `wiki_output/` directory for generated Markdown files!

## Using the Example Script

We've included a complete example script that demonstrates all features:

```bash
cd repo_src/backend
python example_usage.py
```

This script will:
1. Ingest sample text with multiple people
2. List all people in the graph
3. Show detailed information for each person
4. Display their interactions
5. (Optional) Enrich profiles with Claude
6. Create relationships between people
7. Generate wiki pages
8. Show statistics

## Common Workflows

### Workflow 1: Process Meeting Transcripts

```bash
# Ingest transcript
curl -X POST http://localhost:8000/api/social-graph/ingest \
  -H "Content-Type: application/json" \
  -d @transcript.json

# Generate wikis
curl -X POST http://localhost:8000/api/social-graph/wiki/generate \
  -H "Content-Type: application/json" \
  -d '{}'
```

### Workflow 2: Enrich All Profiles

```bash
# Enrich all people with at least 2 interactions
curl -X POST "http://localhost:8000/api/social-graph/enrich-all?min_interactions=2"
```

### Workflow 3: Search and Explore

```bash
# Search for people
curl "http://localhost:8000/api/social-graph/people?search=Alice"

# Get person details
curl http://localhost:8000/api/social-graph/people/1

# Get their interactions
curl http://localhost:8000/api/social-graph/people/1/interactions
```

## Next Steps

1. **Read the Full Documentation**: See `repo_src/backend/LIFEOS_README.md` for complete API reference
2. **Explore the API**: Visit http://localhost:8000/docs for interactive API documentation
3. **Integrate with Frontend**: The API is ready for frontend integration
4. **Customize**: Extend the database models and services for your specific needs

## Troubleshooting

### Problem: "spaCy model not found"

**Solution:**
```bash
python -m spacy download en_core_web_sm
```

### Problem: "ANTHROPIC_API_KEY must be set"

**Solution:** Either:
1. Add `ANTHROPIC_API_KEY=your_key` to your `.env` file
2. Or skip Claude-powered features (basic entity extraction will still work)

### Problem: "Database locked"

**Solution:**
```bash
# Stop the server and delete the database
rm lifeos.db
# Restart the server
```

### Problem: Server won't start

**Solution:**
```bash
# Make sure you're in the right directory
cd repo_src/backend

# Check if port 8000 is in use
lsof -i :8000

# Try a different port
PORT=8001 python -m uvicorn repo_src.backend.main:app --reload --app-dir ../..
```

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                        Text Input                            │
│              (Transcripts, Notes, Messages)                  │
└──────────────────────────┬──────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│                  Entity Extraction                           │
│         (spaCy NER + Rule-based + Claude AI)                │
└──────────────────────────┬──────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│               Database (SQLite)                              │
│     ┌──────────┐  ┌──────────────┐  ┌──────────────┐      │
│     │  Person  │  │ Interaction  │  │ Relationship │      │
│     └──────────┘  └──────────────┘  └──────────────┘      │
└──────────────────────────┬──────────────────────────────────┘
                           │
                ┌──────────┴──────────┐
                │                     │
                ▼                     ▼
   ┌────────────────────┐  ┌──────────────────┐
   │ Profile Enrichment │  │ Wiki Generation  │
   │   (Claude AI)      │  │   (Markdown)     │
   └────────────────────┘  └──────────────────┘
```

## Support

- **Documentation**: `repo_src/backend/LIFEOS_README.md`
- **Example Code**: `repo_src/backend/example_usage.py`
- **API Docs**: http://localhost:8000/docs (when server is running)

Happy graphing! 🚀
