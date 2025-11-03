# Sample Obsidian Notes for LifeOS

This directory contains sample meeting notes from an Obsidian vault for testing the LifeOS text ingestion feature.

## Structure

```
sample_data/obsidian_notes/
├── .gitignore              # Privacy protection
├── README.md               # This file
├── 1on1 - SAMPLE.md       # ✅ Committed (sample/demo)
└── 1on1 - *.md            # ❌ Not committed (real data, private)
```

## Privacy Configuration

The `.gitignore` file in this directory is configured to:
- **Exclude** all real 1-on-1 meeting notes (for privacy)
- **Include** only the sample file (`1on1 - SAMPLE.md`)
- **Include** documentation files (`.gitignore`, `README.md`)

## Purpose

These files demonstrate the format of meeting notes that can be ingested into LifeOS:
- Meeting context and participants
- Discussion topics and key points
- Action items
- Personal notes and relationship context
- Technical discussions

## Usage

### Manual Ingestion via Frontend

1. Start LifeOS: `pnpm dev`
2. Navigate to http://localhost:5173/ingest
3. Copy content from any file here
4. Paste into the text ingestion form
5. Submit to extract entities and create people/interactions

### Batch Ingestion via Script

```bash
# See repo_src/backend/scripts/ for batch ingestion scripts
python repo_src/backend/scripts/ingest_obsidian_notes.py sample_data/obsidian_notes/
```

### API Ingestion

```bash
curl -X POST http://localhost:8000/api/social-graph/ingest \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Meeting notes content here...",
    "source_type": "meeting",
    "source_id": "1on1-jane-smith-2024-10-15"
  }'
```

## File Format

Each file follows this general structure:

```markdown
#1on1 #conversation #tags

# Meeting Title

**Date:** YYYY-MM-DD
**Context:** Description

## Section 1
- Point A
- Point B

## Section 2
More discussion...

### Action Items
- [ ] Task 1
- [ ] Task 2

---

**Relationship:** Type
**Company:** Name
```

## Real Data

**Note:** This directory may contain real meeting notes on your local machine, but they are **not committed to git** for privacy reasons. Only the sample file is included in version control.

If you want to test with your own Obsidian vault:

1. Copy notes here: `cp ~/Documents/YourVault/*.md sample_data/obsidian_notes/`
2. They will be automatically ignored by git
3. Safe to test locally without exposing private information

## Next Steps

See `/docs/INTEGRATION_GUIDE.md` for more information on:
- Text ingestion workflows
- Entity extraction
- Profile enrichment with AI
- Wiki generation from your social graph
