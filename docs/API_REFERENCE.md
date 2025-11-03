# LifeOS Social Graph API Reference

This document provides a comprehensive reference for the LifeOS Social Graph backend API.

## Base URL

```
http://localhost:8000
```

## Interactive Documentation

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

---

## Authentication

Currently, the API does not require authentication. In production, you should implement proper authentication and authorization.

**Environment Variables Required:**
- `ANTHROPIC_API_KEY`: Your Anthropic API key for Claude-powered features

---

## API Endpoints

### Health Check

#### `GET /`
Root endpoint to confirm the API is running.

**Response:**
```json
{
  "message": "Welcome to the Backend API. Database is initialized."
}
```

#### `GET /api/hello`
Simple API endpoint to test connectivity.

**Response:**
```json
{
  "message": "Hello from FastAPI Backend!"
}
```

---

## People Management

### `POST /api/people/`
Create a new person in the social graph.

**Request Body:**
```json
{
  "name": "John Doe",
  "relationship_to_user": "colleague",
  "professional_background": "Software Engineer at TechCorp",
  "key_information": "Met at conference in 2023",
  "goals": "Wants to transition to ML engineering",
  "interests": "Machine learning, hiking, photography",
  "email": "john@example.com",
  "phone": "+1234567890",
  "profile_data": {
    "linkedin": "https://linkedin.com/in/johndoe"
  }
}
```

**Response:** `201 Created`
```json
{
  "id": 1,
  "name": "John Doe",
  "relationship_to_user": "colleague",
  "professional_background": "Software Engineer at TechCorp",
  "key_information": "Met at conference in 2023",
  "goals": "Wants to transition to ML engineering",
  "interests": "Machine learning, hiking, photography",
  "email": "john@example.com",
  "phone": "+1234567890",
  "profile_data": {
    "linkedin": "https://linkedin.com/in/johndoe"
  },
  "created_at": "2024-01-15T10:30:00Z",
  "updated_at": "2024-01-15T10:30:00Z",
  "last_interaction_at": null
}
```

### `GET /api/people/`
Get a list of people with optional filters.

**Query Parameters:**
- `skip` (int, default: 0): Pagination offset
- `limit` (int, default: 100): Maximum number of results
- `search` (string): Search by name (case-insensitive)
- `relationship_type` (string): Filter by relationship to user

**Examples:**
```
GET /api/people/?search=john
GET /api/people/?relationship_type=colleague
GET /api/people/?skip=10&limit=20
```

**Response:** `200 OK`
```json
[
  {
    "id": 1,
    "name": "John Doe",
    "relationship_to_user": "colleague",
    ...
  }
]
```

### `GET /api/people/{person_id}`
Get a specific person by ID.

**Response:** `200 OK` or `404 Not Found`

### `PUT /api/people/{person_id}`
Update an existing person's profile.

**Request Body:** (all fields optional)
```json
{
  "name": "John Doe",
  "professional_background": "Senior Software Engineer at TechCorp",
  "goals": "Currently learning ML and pursuing a transition"
}
```

**Response:** `200 OK`

### `DELETE /api/people/{person_id}`
Delete a person from the database.

**Response:** `204 No Content` or `404 Not Found`

### `GET /api/people/{person_id}/interactions`
Get all interactions for a specific person.

**Query Parameters:**
- `skip` (int, default: 0)
- `limit` (int, default: 100)

**Response:** `200 OK`
```json
[
  {
    "id": 1,
    "person_id": 1,
    "source_type": "transcript",
    "source_id": "meeting-2024-01-15",
    "content": "Discussed the new ML pipeline architecture...",
    "context": "Weekly team meeting",
    "sentiment": "positive",
    "topics": ["machine learning", "architecture"],
    "action_items": [
      {
        "description": "Send John the ML resources",
        "due_date": "2024-01-20"
      }
    ],
    "interaction_date": "2024-01-15T14:00:00Z",
    "created_at": "2024-01-15T14:30:00Z",
    "updated_at": "2024-01-15T14:30:00Z"
  }
]
```

### `GET /api/people/{person_id}/relationships`
Get all relationships for a specific person.

**Response:** `200 OK`
```json
{
  "person_id": 1,
  "outgoing_relationships": [
    {
      "id": 1,
      "related_person_id": 2,
      "relationship_type": "colleague_of",
      "description": "Work together on ML team",
      "strength": 8
    }
  ],
  "incoming_relationships": [
    {
      "id": 2,
      "from_person_id": 3,
      "relationship_type": "mentor_of",
      "description": "Mentors John in ML",
      "strength": 9
    }
  ]
}
```

---

## Interactions Management

### `POST /api/interactions/`
Create a new interaction for a person.

**Request Body:**
```json
{
  "person_id": 1,
  "source_type": "transcript",
  "source_id": "meeting-123",
  "content": "Had a great discussion about ML pipelines",
  "context": "Weekly sync meeting",
  "sentiment": "positive",
  "topics": ["machine learning", "pipelines"],
  "action_items": [
    {
      "description": "Follow up with resources",
      "priority": "high"
    }
  ],
  "interaction_date": "2024-01-15T14:00:00Z"
}
```

**Response:** `201 Created`

**Note:** Creating an interaction automatically updates the person's `last_interaction_at` timestamp.

### `GET /api/interactions/`
Get a list of interactions with optional filters.

**Query Parameters:**
- `skip` (int)
- `limit` (int)
- `person_id` (int): Filter by person
- `source_type` (string): Filter by source type

**Response:** `200 OK`

### `GET /api/interactions/{interaction_id}`
Get a specific interaction by ID.

**Response:** `200 OK` or `404 Not Found`

### `PUT /api/interactions/{interaction_id}`
Update an existing interaction.

**Response:** `200 OK`

### `DELETE /api/interactions/{interaction_id}`
Delete an interaction.

**Response:** `204 No Content`

---

## Relationships Management

### `POST /api/relationships/`
Create a new relationship between two people.

**Request Body:**
```json
{
  "person_id": 1,
  "related_person_id": 2,
  "relationship_type": "colleague_of",
  "description": "Work together on the ML infrastructure team",
  "strength": 8
}
```

**Response:** `201 Created`

**Validation:**
- Both persons must exist
- Cannot create self-relationships
- Strength must be between 1-10 if provided

### `GET /api/relationships/`
Get a list of all relationships.

**Query Parameters:**
- `skip` (int)
- `limit` (int)

**Response:** `200 OK`

### `GET /api/relationships/{relationship_id}`
Get a specific relationship by ID.

**Response:** `200 OK` or `404 Not Found`

### `PUT /api/relationships/{relationship_id}`
Update an existing relationship.

**Request Body:** (all fields optional)
```json
{
  "relationship_type": "close_colleague_of",
  "description": "Work closely together, frequent collaboration",
  "strength": 9
}
```

**Response:** `200 OK`

### `DELETE /api/relationships/{relationship_id}`
Delete a relationship.

**Response:** `204 No Content`

---

## Profile Enrichment (Claude AI)

### `POST /api/enrichment/{person_id}`
Enrich a person's profile using Claude AI to analyze their interactions.

**Requirements:**
- Person must exist
- Person must have at least one interaction
- `ANTHROPIC_API_KEY` environment variable must be set

**Process:**
1. Fetches all interactions for the person
2. Combines interaction content into a single text block
3. Sends to Claude for structured analysis
4. Updates profile fields with extracted information

**Response:** `200 OK`
```json
{
  "message": "Successfully enriched profile for person 1",
  "person_id": 1,
  "fields_updated": [
    "professional_background",
    "goals",
    "interests"
  ]
}
```

**Error Responses:**
- `404 Not Found`: Person doesn't exist or has no interactions
- `500 Internal Server Error`: Claude API error or configuration issue

### `POST /api/enrichment/batch`
Enrich all person profiles that have sufficient interaction data.

**Query Parameters:**
- `min_interactions` (int, default: 1): Minimum number of interactions required

**Response:** `200 OK`
```json
{
  "message": "Batch enrichment completed. Enriched 5 profiles, skipped 2, failed 0",
  "total_people": 7,
  "enriched": 5,
  "skipped": 2,
  "failed": 0,
  "details": [
    {
      "person_id": 1,
      "person_name": "John Doe",
      "fields_updated": ["professional_background", "goals"],
      "success": true
    }
  ]
}
```

---

## Wiki Generation

### `POST /api/wiki/generate/{person_id}`
Generate a wiki page (Markdown file) for a specific person.

**Query Parameters:**
- `output_dir` (string, default: "./wiki_output"): Directory for wiki files

**Response:** `200 OK`
```json
{
  "message": "Successfully generated wiki for person 1",
  "person_id": 1,
  "filepath": "./wiki_output/John_Doe.md",
  "output_dir": "./wiki_output"
}
```

**Generated File Structure:**
```markdown
# John Doe

*Profile ID: 1*

## Relationship to You

colleague

## Contact Information

- **Email:** john@example.com
- **Phone:** +1234567890

## Key Information

Met at conference in 2023...

## Professional Background

Software Engineer at TechCorp...

## Goals & Aspirations

Wants to transition to ML engineering...

## Interests & Hobbies

Machine learning, hiking, photography...

## Relationships

- **colleague_of:** [Jane Smith](Jane_Smith.md) - Work together on ML team (strength: 8/10)

## Recent Interactions

### 2024-01-15
*Source: transcript*

Discussed the new ML pipeline architecture...

*Topics: machine learning, architecture*

**Action Items:**
- Send John the ML resources

---

## Metadata

- **Created:** 2024-01-15 10:30:00
- **Last Updated:** 2024-01-15 14:30:00
- **Last Interaction:** 2024-01-15 14:00:00

---

*Generated by LifeOS on 2024-01-15 15:00:00*
```

### `POST /api/wiki/generate/all`
Generate wiki pages for all people in the database.

**Query Parameters:**
- `output_dir` (string, default: "./wiki_output")

**Response:** `200 OK`
```json
{
  "message": "Successfully generated 7 wiki files",
  "files_generated": 7,
  "output_path": "./wiki_output"
}
```

**Additional Files Generated:**
- `index.md`: An index page listing all people, grouped by relationship type

---

## Database Schema

### Person
- `id`: Integer (Primary Key)
- `name`: String (Required)
- `relationship_to_user`: String (Optional)
- `professional_background`: Text (Optional)
- `key_information`: Text (Optional)
- `goals`: Text (Optional)
- `interests`: Text (Optional)
- `email`: String (Optional)
- `phone`: String (Optional)
- `profile_data`: JSON (Optional) - Flexible storage for additional data
- `created_at`: DateTime
- `updated_at`: DateTime
- `last_interaction_at`: DateTime (Optional)

### Interaction
- `id`: Integer (Primary Key)
- `person_id`: Integer (Foreign Key to Person)
- `source_type`: String (Optional) - e.g., "transcript", "message", "note"
- `source_id`: String (Optional) - External reference
- `content`: Text (Required)
- `context`: Text (Optional)
- `sentiment`: String (Optional) - e.g., "positive", "neutral", "negative"
- `topics`: JSON (Optional) - Array of topics
- `action_items`: JSON (Optional) - Array of action items
- `interaction_date`: DateTime (Optional)
- `created_at`: DateTime
- `updated_at`: DateTime

### Relationship
- `id`: Integer (Primary Key)
- `person_id`: Integer (Foreign Key to Person)
- `related_person_id`: Integer (Foreign Key to Person)
- `relationship_type`: String (Optional) - e.g., "colleague_of", "friend_of"
- `description`: Text (Optional)
- `strength`: Integer (Optional, 1-10)
- `created_at`: DateTime
- `updated_at`: DateTime

---

## Error Responses

All endpoints return standard HTTP status codes:

- `200 OK`: Successful GET/PUT request
- `201 Created`: Successful POST request
- `204 No Content`: Successful DELETE request
- `400 Bad Request`: Invalid request data
- `404 Not Found`: Resource not found
- `500 Internal Server Error`: Server error

**Error Response Format:**
```json
{
  "detail": "Error message here"
}
```

---

## Development Workflow

### Starting the Backend

```bash
# From project root
pnpm dev:backend

# Or directly
cd repo_src/backend
python main.py
```

### Running Tests

```bash
cd repo_src/backend
pytest tests/
```

### Setting Environment Variables

Create a `.env` file in `repo_src/backend/`:

```env
ANTHROPIC_API_KEY=your_api_key_here
DATABASE_URL=sqlite:///app_default.db  # or PostgreSQL connection string
PORT=8000
LOG_LEVEL=info
```

---

## Integration with Frontend

The API includes CORS middleware configured for `http://localhost:5173` (Vite dev server).

For production, update the CORS settings in `main.py`:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://your-frontend-domain.com"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

---

## Next Steps

### Recommended Enhancements

1. **Authentication & Authorization**
   - Add user authentication (JWT tokens)
   - Implement role-based access control
   - Secure sensitive endpoints

2. **Advanced Querying**
   - Full-text search across profiles
   - Graph traversal queries for relationship networks
   - Timeline views of interactions

3. **Batch Operations**
   - Bulk import/export
   - CSV/JSON data import
   - Backup and restore functionality

4. **Real-time Features**
   - WebSocket support for live updates
   - Real-time notifications for action items

5. **Analytics**
   - Relationship strength scoring algorithms
   - Interaction frequency analysis
   - Network visualization data endpoints

6. **Integration**
   - Calendar integration for scheduling
   - Email client integration for context
   - Slack/Discord webhooks for notifications

---

## Architecture Notes

The backend follows a **functional-core architecture**:

- **`database/`**: SQLAlchemy models and connection management
- **`data/`**: Pydantic schemas for validation
- **`functions/`**: API route handlers (pure logic)
- **`adapters/`**: External service wrappers (I/O operations)
- **`pipelines/`**: Orchestration layers combining functions and adapters

This separation ensures:
- Testability (pure functions)
- Maintainability (clear boundaries)
- AI-friendliness (organized, modular code)
