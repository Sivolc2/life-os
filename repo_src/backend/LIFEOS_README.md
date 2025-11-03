# LifeOS Backend - Complete Implementation Guide

## Overview

The LifeOS backend provides a complete social graph system that extracts people from unstructured text, maintains their profiles, tracks interactions, and generates human-readable wiki pages.

## Architecture

### Core Components

1. **Database Models** (`database/models.py`)
   - `Person`: Stores profile information about people
   - `Interaction`: Records mentions and interactions with people
   - `Relationship`: Tracks relationships between people

2. **Services**
   - **Entity Extraction** (`services/entity_extraction.py`): Identifies people in text using NLP (spaCy) and optionally Claude AI
   - **Profile Enrichment** (`services/profile_enrichment.py`): Uses Claude to extract structured information from interactions
   - **Wiki Generation** (`services/wiki_generation.py`): Generates Markdown wiki pages for each person

3. **Pipelines**
   - **Ingestion Pipeline** (`pipelines/ingestion_pipeline.py`): Orchestrates the entire process of extracting entities, creating/updating profiles, and enriching data
   - **Profile Enrichment Pipeline** (`pipelines/profile_enrichment.py`): Handles batch enrichment of profiles

4. **API Endpoints** (`functions/social_graph.py`)
   - Text ingestion
   - Person CRUD operations
   - Interaction management
   - Relationship tracking
   - Profile enrichment
   - Wiki generation

## Setup Instructions

### 1. Install Dependencies

```bash
cd repo_src/backend
pip install -r requirements.txt
```

### 2. Install NLP Models (Optional but Recommended)

For better entity extraction:

```bash
python -m spacy download en_core_web_sm
```

### 3. Set Up Environment Variables

Create a `.env` file in the backend directory:

```bash
# Required for Claude-powered features
ANTHROPIC_API_KEY=your_api_key_here

# Database (SQLite by default)
DATABASE_URL=sqlite:///./lifeos.db

# Server configuration
PORT=8000
LOG_LEVEL=INFO
```

### 4. Run the Server

```bash
# From the project root
cd repo_src/backend
python -m uvicorn repo_src.backend.main:app --reload --app-dir ../..
```

Or use the npm script:

```bash
cd repo_src/backend
npm run dev
```

The API will be available at `http://localhost:8000`

## API Usage

### 1. Text Ingestion

**Endpoint:** `POST /api/social-graph/ingest`

Ingest text and automatically extract people:

```bash
curl -X POST http://localhost:8000/api/social-graph/ingest \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Had a great meeting with John Smith today. He mentioned his friend Sarah Johnson is interested in our project. John works at TechCorp as a senior engineer.",
    "source_type": "transcript",
    "source_id": "meeting-2024-01-15",
    "interaction_date": "2024-01-15T14:30:00Z"
  }'
```

Response:
```json
{
  "message": "Text ingestion completed successfully",
  "entities_found": 2,
  "people_created": 2,
  "people_updated": 0,
  "interactions_created": 2,
  "extracted_entities": [
    {
      "name": "John Smith",
      "context": "Had a great meeting with John Smith today...",
      "confidence": 0.7
    },
    {
      "name": "Sarah Johnson",
      "context": "...his friend Sarah Johnson is interested...",
      "confidence": 0.7
    }
  ]
}
```

### 2. List People

**Endpoint:** `GET /api/social-graph/people`

```bash
curl http://localhost:8000/api/social-graph/people?limit=10&search=John
```

### 3. Get Person Details

**Endpoint:** `GET /api/social-graph/people/{person_id}`

```bash
curl http://localhost:8000/api/social-graph/people/1
```

### 4. Enrich a Profile

**Endpoint:** `POST /api/social-graph/people/{person_id}/enrich`

Use Claude to analyze all interactions and enrich the profile:

```bash
curl -X POST http://localhost:8000/api/social-graph/people/1/enrich
```

### 5. Generate Wiki Pages

**Endpoint:** `POST /api/social-graph/wiki/generate`

Generate Markdown wiki pages for all people:

```bash
curl -X POST http://localhost:8000/api/social-graph/wiki/generate \
  -H "Content-Type: application/json" \
  -d '{}'
```

Or for a specific person:

```bash
curl -X POST http://localhost:8000/api/social-graph/wiki/generate \
  -H "Content-Type: application/json" \
  -d '{"person_id": 1}'
```

Wiki files are generated in `./wiki_output/` directory.

### 6. Get Interactions for a Person

**Endpoint:** `GET /api/social-graph/people/{person_id}/interactions`

```bash
curl http://localhost:8000/api/social-graph/people/1/interactions?limit=5
```

### 7. View Statistics

**Endpoint:** `GET /api/social-graph/stats`

```bash
curl http://localhost:8000/api/social-graph/stats
```

## How It Works

### Text Ingestion Flow

1. **Text Input**: User submits text via API
2. **Entity Extraction**: System identifies people mentioned in the text using:
   - spaCy NER (Named Entity Recognition)
   - Rule-based pattern matching
   - Optional: Claude AI for enhanced extraction
3. **Person Management**:
   - Creates new person records if they don't exist
   - Updates existing persons with new information
4. **Interaction Recording**: Stores the text snippet where each person was mentioned
5. **Auto-Enrichment** (if enabled):
   - Analyzes all interactions for the person
   - Extracts structured information (role, background, goals, etc.)
   - Updates the person's profile

### Profile Enrichment with Claude

When you enrich a profile, Claude analyzes all interactions and extracts:

- **Relationship to user**: colleague, friend, family, client, etc.
- **Professional background**: Job title, company, expertise
- **Key information**: Personality traits, notable facts
- **Goals**: Their aspirations and objectives
- **Interests**: Hobbies and passions
- **Contact info**: Email, phone (if mentioned)
- **Topics**: Common discussion topics
- **Recent highlights**: Summary of recent interactions
- **Action items**: Follow-ups and commitments

### Wiki Generation

Wiki pages include:
- Metadata (created, last updated, last interaction)
- Contact information
- Professional background
- Key information
- Goals and interests
- Relationships with other people
- Recent interactions
- Action items with priorities

## Database Schema

### Person Table
```sql
- id (Primary Key)
- name
- relationship_to_user
- professional_background
- key_information
- goals
- interests
- email
- phone
- profile_data (JSON)
- created_at
- updated_at
- last_interaction_at
```

### Interaction Table
```sql
- id (Primary Key)
- person_id (Foreign Key -> Person)
- source_type
- source_id
- content
- context
- sentiment
- topics (JSON)
- action_items (JSON)
- interaction_date
- created_at
- updated_at
```

### Relationship Table
```sql
- id (Primary Key)
- person_id (Foreign Key -> Person)
- related_person_id (Foreign Key -> Person)
- relationship_type
- description
- strength (1-10)
- created_at
- updated_at
```

## Configuration Options

### Entity Extraction Modes

The ingestion pipeline supports different extraction modes:

1. **spaCy (default)**: Fast, works offline, good accuracy
2. **Rule-based**: Fallback when spaCy unavailable, simple patterns
3. **Claude-powered**: Most accurate, requires API key, slower

### Auto-Enrichment

By default, profiles are automatically enriched after ingestion. You can disable this:

```python
# In your API call
{
  "text": "...",
  "auto_enrich": false
}
```

## Example Use Cases

### Use Case 1: Meeting Transcripts

```bash
# Ingest a meeting transcript
curl -X POST http://localhost:8000/api/social-graph/ingest \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Meeting with Alice Johnson from Marketing and Bob Lee from Engineering. Alice mentioned the new campaign launch, while Bob discussed the technical architecture.",
    "source_type": "transcript",
    "source_id": "meeting-2024-01-15"
  }'

# Generate wikis
curl -X POST http://localhost:8000/api/social-graph/wiki/generate \
  -H "Content-Type: application/json" \
  -d '{}'
```

### Use Case 2: Email Processing

```bash
curl -X POST http://localhost:8000/api/social-graph/ingest \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Email from Dr. Emily Chen about the research collaboration. She works at Stanford University and is interested in our AI project. Her email is emily.chen@stanford.edu",
    "source_type": "email",
    "source_id": "email-123"
  }'
```

### Use Case 3: Batch Enrichment

```bash
# Enrich all profiles with at least 3 interactions
curl -X POST "http://localhost:8000/api/social-graph/enrich-all?min_interactions=3"
```

## Advanced Features

### Custom Profile Data

The `profile_data` JSON field allows storing custom structured data:

```python
person.profile_data = {
    "linkedin": "https://linkedin.com/in/johndoe",
    "tags": ["engineering", "AI", "startup"],
    "custom_field": "custom_value"
}
```

### Relationship Tracking

Track how people know each other:

```bash
curl -X POST http://localhost:8000/api/social-graph/relationships \
  -H "Content-Type: application/json" \
  -d '{
    "person_id": 1,
    "related_person_id": 2,
    "relationship_type": "colleague",
    "description": "Work together on Project X",
    "strength": 8
  }'
```

## Performance Considerations

- **spaCy extraction**: ~100-500ms per document
- **Claude extraction**: ~2-5 seconds per document (API latency)
- **Profile enrichment**: ~3-10 seconds per person (depends on interaction count)
- **Wiki generation**: ~100ms per person

## Troubleshooting

### spaCy Model Not Found

```bash
python -m spacy download en_core_web_sm
```

### Claude API Errors

Ensure `ANTHROPIC_API_KEY` is set in your `.env` file.

### Database Issues

Delete the database and restart:

```bash
rm lifeos.db
python -m uvicorn repo_src.backend.main:app --reload --app-dir ../..
```

## API Documentation

Once the server is running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Future Enhancements

The architecture supports future features:

1. **Graph Visualization**: The database schema is designed for graph visualization libraries (D3.js, React Flow)
2. **Action Triggers**: The `action_items` field in interactions can drive automated TODO generation
3. **Advanced Search**: Full-text search across all interactions
4. **Sentiment Analysis**: Track sentiment trends over time
5. **Network Analysis**: Identify clusters and influencers in your social graph

## Contributing

When extending the backend:

1. Add new models to `database/models.py`
2. Create corresponding Pydantic schemas in `data/schemas.py`
3. Implement business logic in `services/` or `pipelines/`
4. Add API endpoints in `functions/`
5. Update this README with new features
