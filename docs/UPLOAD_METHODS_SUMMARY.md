# LifeOS - Data Upload Methods Summary

## Three Ways to Add Information

LifeOS provides three flexible methods to upload and process your data:

### 1. 📝 **Web Interface - Paste Text**

**Best for**: Quick, one-off additions

**How**:
1. Go to `http://localhost:5173`
2. Click "📥 Ingest Text"
3. Select "📝 Paste Text" tab
4. Paste your text
5. Click "Ingest Text"

**Features**:
- Instant results
- No file management needed
- Perfect for emails, chat messages, quick notes
- Real-time entity extraction feedback

**Example Use Cases**:
- Just had a meeting? Paste your notes immediately
- Received an email? Copy and paste the content
- Quick mention? Add it on the spot

---

### 2. 📁 **Web Interface - File Upload**

**Best for**: Small to medium batches (1-50 files)

**How**:
1. Go to `http://localhost:5173`
2. Click "📥 Ingest Text"
3. Select "📁 Upload Files" tab
4. Drag & drop or select files
5. Click "Upload"

**Features**:
- Drag and drop interface
- Multiple file support
- Progress tracking
- Batch processing
- Supports `.txt`, `.md`, `.markdown` files

**Example Use Cases**:
- Uploading a week's worth of meeting notes
- Processing exported chat transcripts
- Importing a small collection of documents
- Testing with a few sample files

---

### 3. ⚙️ **Command Line - Batch Script**

**Best for**: Large batches and automation

**Location**: `repo_src/backend/scripts/batch_process.py`

**How**:
```bash
cd repo_src/backend
python scripts/batch_process.py /path/to/your/files
```

**Options**:
```bash
# With source type
python scripts/batch_process.py /path/to/files --source-type transcript

# With AI enrichment (requires API key)
python scripts/batch_process.py /path/to/files --enrich

# Both
python scripts/batch_process.py /path/to/files --source-type meeting --enrich
```

**Features**:
- Recursive directory processing
- Handles hundreds/thousands of files
- Progress reporting
- Error handling and resilience
- Can be automated (cron jobs)
- Optional AI enrichment

**Example Use Cases**:
- Initial data import (years of notes)
- Processing archived transcripts
- Automated daily/weekly ingestion
- Bulk imports from other systems

---

## Comparison Table

| Feature | Paste Text | Upload Files | Batch Script |
|---------|------------|--------------|--------------|
| **Files at once** | 1 (text) | 1-50 | Unlimited |
| **Interface** | Web | Web | Command line |
| **Drag & Drop** | ❌ | ✅ | ❌ |
| **Automation** | ❌ | ❌ | ✅ |
| **Progress** | Instant | Real-time | Detailed |
| **Best for** | Quick notes | Small batches | Large imports |
| **Setup time** | None | None | 1 minute |
| **Technical skill** | None | None | Basic CLI |

---

## Workflow Recommendations

### 🆕 **First Time Setup** (Large Historical Import)
1. **Collect** all your historical files in one folder
2. **Organize** by type (meetings/, transcripts/, etc.)
3. **Run** batch script on each folder:
   ```bash
   python scripts/batch_process.py ~/Documents/meeting-notes --source-type meeting
   ```
4. **Enrich** profiles after import (if you have API key):
   ```bash
   python scripts/batch_process.py ~/Documents/meeting-notes --enrich
   ```

### 📆 **Daily Use** (Ongoing Maintenance)
1. **Morning**: Paste quick notes from yesterday via web
2. **End of day**: Upload today's files via web interface
3. **Weekly**: Run batch script on new files folder

### 🔄 **Mixed Approach** (Recommended)
- **Quick mentions**: Web paste
- **Daily files**: Web upload (drag & drop)
- **Weekly folders**: Batch script
- **Monthly**: Batch script with enrichment

---

## File Format Tips

### Supported Formats
- `.txt` - Plain text (best compatibility)
- `.md` - Markdown (preserves formatting)
- `.markdown` - Markdown (alternate extension)
- `.text` - Plain text (alternate extension)
- `.log` - Log files

### Unsupported Formats
- `.pdf` - Not yet supported (convert to text first)
- `.docx` - Not yet supported (convert to text first)
- `.html` - Not yet supported (convert to text first)

### Converting Files

**PDF to text** (Mac/Linux):
```bash
pdftotext document.pdf document.txt
```

**DOCX to text** (with pandoc):
```bash
pandoc document.docx -o document.txt
```

**Multiple conversions**:
```bash
for file in *.pdf; do pdftotext "$file"; done
```

---

## API Endpoints (For Developers)

### Paste Text
```http
POST /api/social-graph/ingest
Content-Type: application/json

{
  "text": "Meeting with Alice Johnson...",
  "source_type": "note"
}
```

### Upload Single File
```http
POST /api/social-graph/ingest/file
Content-Type: multipart/form-data

file: <binary>
source_type: transcript
```

### Upload Multiple Files
```http
POST /api/social-graph/ingest/batch
Content-Type: multipart/form-data

files: <binary>
files: <binary>
source_type: meeting
```

---

## What Happens During Upload

Regardless of method, the same process occurs:

1. **Text Analysis**: Content is analyzed for people's names
2. **Entity Extraction**: Names are extracted using NLP (spaCy/Claude)
3. **Database Update**:
   - New people → Created
   - Existing people → Updated
   - Interactions → Recorded
4. **Optional Enrichment**: AI analyzes content for insights (if enabled)
5. **Results**: Summary of what was found

---

## Cost Considerations

### Free Operations
- ✅ Paste text
- ✅ Upload files
- ✅ Batch processing
- ✅ Basic entity extraction
- ✅ Viewing/browsing data

### Paid Operations (Requires OpenRouter)
- 💰 AI profile enrichment (~$0.01 per person)
- 💰 Claude-powered extraction (~$0.001 per 1000 words)

**Tip**: Process everything first (free), then selectively enrich important profiles.

---

## Quick Reference Commands

```bash
# Single folder
python scripts/batch_process.py ~/Documents/notes

# Multiple folders (run separately)
python scripts/batch_process.py ~/Documents/meetings --source-type meeting
python scripts/batch_process.py ~/Documents/calls --source-type transcript
python scripts/batch_process.py ~/Documents/emails --source-type email

# With enrichment
python scripts/batch_process.py ~/Documents/notes --enrich

# Test with small batch
python scripts/batch_process.py ~/Documents/test-folder
```

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| Files not uploading | Check file format (.txt, .md only) |
| No entities found | Ensure names are mentioned clearly |
| Script not found | Check you're in `repo_src/backend` directory |
| Enrichment fails | Verify `OPENROUTER_API_KEY` in `.env` |
| Memory issues | Process in smaller batches |

---

## Next Steps

After uploading your data:

1. **📊 View Stats**: Dashboard shows totals
2. **👥 Browse People**: Click through profiles
3. **✨ Enrich**: Use "Enrich Profile" for AI analysis
4. **📜 Generate Wiki**: Create Markdown pages
5. **🔍 Explore**: View interactions and relationships

---

## Static Script Location

The batch processing script is permanently located at:
```
/Users/starsong/Central/Projects/interactives/life-os/repo_src/backend/scripts/batch_process.py
```

You can always reference this location for:
- Automated scripts
- Cron jobs
- CI/CD pipelines
- Documentation

---

## Support & Documentation

- **📖 Full Guide**: `FILE_UPLOAD_GUIDE.md`
- **📜 Script README**: `repo_src/backend/scripts/README.md`
- **🌐 API Docs**: http://localhost:8000/docs
- **💻 Web App**: http://localhost:5173
- **⚙️ Setup Guide**: `OPENROUTER_SETUP.md`
