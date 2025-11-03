# LifeOS Batch Processing Scripts

## Overview

This directory contains scripts for batch processing and maintenance operations on your LifeOS social graph.

## batch_process.py

Process multiple text files from a directory to build your social graph automatically.

### Quick Start

```bash
# From the repo_src/backend directory
python scripts/batch_process.py /path/to/your/files
```

### Features

- **Recursive file search**: Finds all `.txt`, `.md`, `.markdown` files in subdirectories
- **Automatic entity extraction**: Identifies people mentioned in each file
- **Progress tracking**: Shows real-time processing status
- **Error handling**: Continues even if individual files fail
- **Summary report**: Displays comprehensive results
- **Optional AI enrichment**: Can enrich profiles after ingestion

### Usage Examples

#### Basic Usage
```bash
python scripts/batch_process.py ~/Documents/meeting_notes
```

#### With Source Type
```bash
python scripts/batch_process.py ~/Documents/transcripts --source-type transcript
```

#### With AI Enrichment
```bash
# Requires OPENROUTER_API_KEY in .env
python scripts/batch_process.py ~/Documents/notes --enrich
```

#### Full Options
```bash
python scripts/batch_process.py ~/Documents/emails \
  --source-type email \
  --enrich
```

### Arguments

| Argument | Description | Default | Required |
|----------|-------------|---------|----------|
| `directory` | Path to folder with text files | - | Yes |
| `--source-type` | Source type for all files | `batch_file` | No |
| `--enrich` | Enrich profiles with AI after ingestion | `False` | No |

### Supported File Types

- `.txt` - Plain text files
- `.md` - Markdown files
- `.markdown` - Markdown files
- `.text` - Text files
- `.log` - Log files

### Output Example

```
======================================================================
LifeOS Batch Processing
======================================================================

Directory: /Users/me/Documents/meeting_notes
Source Type: meeting
Enrich Profiles: False

Searching for text files...
Found 10 text files

Processing: team-standup-2024-01-15.txt
  ✓ Found 5 entities
    Created: 3, Updated: 2

Processing: client-call-2024-01-16.txt
  ✓ Found 2 entities
    Created: 0, Updated: 2

...

======================================================================
Batch Processing Complete
======================================================================

Files Processed: 10
  Successful: 9
  Failed: 1

Entities Found: 34
People Created: 12
People Updated: 18
Interactions Recorded: 34
```

### File Metadata

The script preserves file metadata:
- **Filename**: Used as `source_id`
- **Modification date**: Used as `interaction_date`
- **Content**: Processed for entity extraction

### Performance

- **Speed**: ~1-5 seconds per file (depending on size)
- **Memory**: Processes files one at a time (low memory usage)
- **Scalability**: Can handle thousands of files

### Error Handling

The script handles common errors gracefully:

- **Non-text files**: Skipped with warning
- **Empty files**: Skipped with notice
- **Encoding errors**: Skipped with error message
- **Database errors**: Logged and processing continues

### Requirements

- Python 3.8+
- LifeOS backend dependencies installed
- Database configured (SQLite by default)
- Optional: OpenRouter API key for enrichment

### Best Practices

1. **Test First**: Run on a small folder first to verify results
2. **Organize Files**: Use clear directory structure (by type, date, etc.)
3. **Check Encoding**: Ensure files are UTF-8 encoded
4. **Review Results**: Check extracted entities in web interface
5. **Enrich Selectively**: AI enrichment costs money - use sparingly

### Directory Organization Example

```
/my-data/
├── meeting-notes/
│   ├── 2024-01/
│   │   ├── standup-2024-01-15.txt
│   │   └── planning-2024-01-20.txt
│   └── 2024-02/
│       └── ...
├── transcripts/
│   ├── call-alice-2024-01-10.txt
│   └── interview-2024-01-12.txt
└── notes/
    └── ...
```

Process each type separately:
```bash
python scripts/batch_process.py /my-data/meeting-notes --source-type meeting
python scripts/batch_process.py /my-data/transcripts --source-type transcript
python scripts/batch_process.py /my-data/notes --source-type note
```

### Automation

You can automate batch processing:

#### Cron Job (Linux/Mac)
```bash
# Add to crontab (crontab -e)
# Run every day at 2 AM
0 2 * * * cd /path/to/repo_src/backend && python scripts/batch_process.py /path/to/new_files
```

#### Windows Task Scheduler
Create a task to run:
```batch
cd C:\path\to\repo_src\backend
python scripts\batch_process.py C:\path\to\new_files
```

### Troubleshooting

#### Script Not Found
```bash
# Make sure you're in the right directory
cd repo_src/backend
python scripts/batch_process.py /path/to/files
```

#### Import Errors
```bash
# Install dependencies
pip install -r requirements.txt

# Optionally install spaCy model
python -m spacy download en_core_web_sm
```

#### Database Locked
- Ensure backend server is not running during batch processing
- Close any open database connections

#### Memory Issues
- Process files in smaller batches
- Close other applications
- Increase system swap space

### Integration with Web Interface

After batch processing:

1. Visit `http://localhost:5173`
2. View newly added people on homepage
3. Click on individuals to see their interactions
4. Use "✨ Enrich Profile" for AI analysis
5. Generate wikis with "📜 Generate Wiki"

### API Equivalent

The script uses the same backend pipeline as the web interface:

```bash
# Web API equivalent (single file)
curl -X POST http://localhost:8000/api/social-graph/ingest/file \
  -F "file=@myfile.txt" \
  -F "source_type=note"

# Batch endpoint
curl -X POST http://localhost:8000/api/social-graph/ingest/batch \
  -F "files=@file1.txt" \
  -F "files=@file2.txt" \
  -F "source_type=meeting"
```

### Future Enhancements

Potential improvements:
- Watch folder mode (automatic processing)
- Parallel processing for speed
- File format conversion (PDF, DOCX to text)
- Custom extraction rules
- Progress bar for large batches

### Support

- **Script Location**: `repo_src/backend/scripts/batch_process.py`
- **Documentation**: See `FILE_UPLOAD_GUIDE.md` in project root
- **API Docs**: `http://localhost:8000/docs`
- **Web Interface**: `http://localhost:5173`
