# LifeOS File Upload & Batch Processing Guide

## Overview

LifeOS provides multiple ways to add information and update your social graph:

1. **Paste Text** - Copy and paste text directly into the web interface
2. **Upload Files** - Upload individual or multiple text files via web interface
3. **Batch Processing Script** - Process large folders of files via command line

## Method 1: Web Interface - Paste Text

### How to Use

1. Navigate to `http://localhost:5173`
2. Click **"📥 Ingest Text"** button
3. Select **"📝 Paste Text"** tab
4. Paste your text into the text area
5. Select source type (note, transcript, message, etc.)
6. Click **"Ingest Text"**

### Best For
- Quick one-off additions
- Copying from emails, chat messages, or documents
- Testing the system with examples

### Example
```
Had a meeting with Alice Johnson today. She's the VP of Engineering at
TechCorp and mentioned her colleague Bob Smith, the lead data scientist.
```

## Method 2: Web Interface - Upload Files

### How to Use

1. Navigate to `http://localhost:5173`
2. Click **"📥 Ingest Text"** button
3. Select **"📁 Upload Files"** tab
4. Either:
   - Click the upload area and select files
   - Drag and drop files into the upload area
5. Select source type for all files
6. Click **"Upload"**

### Supported File Types
- `.txt` - Plain text files
- `.md` - Markdown files
- `.markdown` - Markdown files

### Features
- Multiple file upload (batch processing)
- Drag and drop support
- Real-time progress and results
- Automatic entity extraction from all files

### Best For
- Uploading meeting notes
- Processing exported chat transcripts
- Importing multiple documents at once
- Organized file-based workflows

## Method 3: Command Line - Batch Processing Script

### Location
```
repo_src/backend/scripts/batch_process.py
```

### Basic Usage

```bash
cd repo_src/backend
python scripts/batch_process.py /path/to/your/files
```

### Advanced Usage

```bash
# Process with specific source type
python scripts/batch_process.py /path/to/files --source-type transcript

# Process AND enrich profiles with AI (requires OpenRouter API key)
python scripts/batch_process.py /path/to/files --enrich

# Both options combined
python scripts/batch_process.py /path/to/files --source-type meeting --enrich
```

### Arguments

| Argument | Description | Required |
|----------|-------------|----------|
| `directory` | Path to folder containing text files | Yes |
| `--source-type` | Source type for all files (default: "batch_file") | No |
| `--enrich` | Enrich profiles after ingestion using AI | No |

### Features

- **Recursive Search**: Finds all text files in subdirectories
- **Multiple Formats**: Supports `.txt`, `.md`, `.markdown`, `.text`, `.log`
- **Progress Tracking**: Shows processing status for each file
- **Summary Report**: Displays totals at the end
- **Error Handling**: Continues processing even if individual files fail
- **Metadata Preservation**: Uses file modification date as interaction date

### Example Output

```
======================================================================
LifeOS Batch Processing
======================================================================

Directory: /Users/me/Documents/meeting_notes
Source Type: meeting
Enrich Profiles: True

Searching for text files...
Found 15 text files

Processing: meeting_2024-01-15.txt
  ✓ Found 3 entities
    Created: 2, Updated: 1

Processing: meeting_2024-01-16.txt
  ✓ Found 2 entities
    Created: 0, Updated: 2

...

======================================================================
Batch Processing Complete
======================================================================

Files Processed: 15
  Successful: 14
  Failed: 1

Entities Found: 45
People Created: 12
People Updated: 15
Interactions Recorded: 45
```

### Best For
- Processing large collections of files
- Automated workflows and scripts
- Initial data import
- Scheduled batch updates

### Script Location for Reference

The batch processing script is stored at:
```
/Users/starsong/Central/Projects/interactives/life-os/repo_src/backend/scripts/batch_process.py
```

This is a **static location** you can always reference for batch operations.

## API Endpoints

All three methods use these backend endpoints:

### 1. Ingest Text
```
POST /api/social-graph/ingest
Content-Type: application/json

{
  "text": "Your text here...",
  "source_type": "note",
  "source_id": "optional-id",
  "interaction_date": "2024-01-15T10:30:00Z"
}
```

### 2. Upload Single File
```
POST /api/social-graph/ingest/file
Content-Type: multipart/form-data

file: <file>
source_type: transcript (optional query param)
```

### 3. Upload Multiple Files
```
POST /api/social-graph/ingest/batch
Content-Type: multipart/form-data

files: <file1>
files: <file2>
...
source_type: meeting (optional query param)
```

## Workflow Recommendations

### For Daily Use
1. **Quick Notes**: Use web paste for quick mentions and notes
2. **Documents**: Upload files via web interface when you have a few files
3. **End of Day**: Batch process your day's notes folder

### For Initial Setup
1. **Collect Files**: Gather all your historical notes, transcripts, emails into one folder
2. **Run Batch Script**: Process everything at once
3. **Enrich Profiles**: Run with `--enrich` flag to analyze all data with AI

### For Ongoing Maintenance
1. **Daily/Weekly**: Upload new files via web interface
2. **Monthly**: Run batch script on new folders
3. **As Needed**: Enrich specific profiles when you want deeper insights

## Directory Structure Example

Organize your source files for easy batch processing:

```
/my-lifeos-data/
├── meeting-notes/
│   ├── 2024-01/
│   │   ├── meeting-2024-01-15.txt
│   │   ├── meeting-2024-01-16.txt
│   │   └── meeting-2024-01-20.txt
│   └── 2024-02/
│       └── ...
├── transcripts/
│   ├── call-with-alice.txt
│   ├── standup-2024-01-15.txt
│   └── ...
└── emails/
    ├── important-email-01.txt
    └── ...
```

Then process them:
```bash
# Process all meeting notes
python scripts/batch_process.py /my-lifeos-data/meeting-notes --source-type meeting

# Process all transcripts
python scripts/batch_process.py /my-lifeos-data/transcripts --source-type transcript
```

## Tips for Best Results

### Text Quality
- **Be explicit**: Mention people by full name initially
- **Add context**: Include what you discussed or learned
- **Include dates**: Helps track interaction history

### File Organization
- **Consistent naming**: Use dates in filenames (e.g., `meeting-2024-01-15.txt`)
- **Logical grouping**: Organize by type (meetings, calls, emails)
- **Clean up**: Remove system files before batch processing

### Processing Strategy
- **Start small**: Test with a few files first
- **Check results**: Review extracted entities in the web interface
- **Iterate**: Adjust text quality and try again
- **Enrich selectively**: AI enrichment costs money, use wisely

## Troubleshooting

### Files Not Being Processed

**Problem**: Script skips certain files

**Solutions:**
- Ensure files have `.txt`, `.md`, or `.markdown` extension
- Check file encoding is UTF-8
- Verify files aren't empty
- Check file permissions

### No Entities Extracted

**Problem**: Files processed but no people found

**Solutions:**
- Ensure names are clearly mentioned (e.g., "John Smith" not just "John")
- Add more context around names
- Check if spaCy is installed: `pip install spacy && python -m spacy download en_core_web_sm`

### API Key Errors

**Problem**: Enrichment fails

**Solutions:**
- Verify `OPENROUTER_API_KEY` is set in `.env`
- Check API key has credits
- Run without `--enrich` flag first

### Memory Issues with Large Batches

**Problem**: Script crashes with many files

**Solutions:**
- Process in smaller batches
- Close other applications
- Use more powerful machine for large imports

## Monitoring Progress

### Via Web Interface
- Dashboard shows total people, interactions, relationships
- Click on people to see their interactions
- Stats update in real-time

### Via Command Line
- Script shows progress for each file
- Final summary with totals
- Error messages for failed files

### Via API
```bash
# Get statistics
curl http://localhost:8000/api/social-graph/stats

# List all people
curl http://localhost:8000/api/social-graph/people
```

## Next Steps After Upload

1. **Review Extracted People**: Check that entities were correctly identified
2. **Enrich Profiles**: Use "✨ Enrich Profile" button for AI analysis
3. **Generate Wikis**: Create Markdown pages with "📜 Generate Wiki"
4. **Explore Graph**: Click through relationships and interactions
5. **Add More Data**: Continue adding information over time

## Cost Considerations

### Free Operations
- Text ingestion (paste or upload)
- File uploads
- Basic entity extraction (with spaCy)
- Wiki generation
- Viewing and browsing

### Paid Operations (OpenRouter)
- Profile enrichment: ~$0.01 per person
- Batch enrichment: ~$0.01 × number of people

**Tip**: Process and review data first, then enrich only the most important profiles.

## Support

- **Web Interface**: `http://localhost:5173`
- **API Docs**: `http://localhost:8000/docs`
- **Batch Script**: `repo_src/backend/scripts/batch_process.py`
- **Configuration**: `repo_src/backend/.env`
