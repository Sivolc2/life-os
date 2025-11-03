# LifeOS Frontend-Backend Integration Guide

This guide explains how the frontend and backend are connected and how to work with the full stack.

## Architecture Overview

```
Frontend (React + Vite)          Backend (FastAPI + SQLAlchemy)
Port: 5173                       Port: 8000

┌─────────────────────┐         ┌──────────────────────┐
│  React Components   │         │   FastAPI Routes     │
│  - PersonList       │────────▶│  /api/social-graph/* │
│  - PersonCard       │  HTTP   │                      │
│  - TextIngestion    │  Fetch  │  - GET /people       │
│  - PersonDetail     │◀────────│  - POST /people      │
└─────────────────────┘         │  - POST /ingest      │
         │                      │  - POST /enrich      │
         │                      └──────────────────────┘
         │                               │
    ┌────▼────┐                     ┌───▼────┐
    │ API     │                     │ SQLite │
    │ Service │                     │   or   │
    │ Layer   │                     │ Postgres│
    └─────────┘                     └────────┘
```

## Data Flow

### 1. Text Ingestion Flow

```
User pastes text
    ↓
TextIngestion component
    ↓
POST /api/social-graph/ingest
    ↓
Backend ingestion pipeline
    ↓
Entity extraction (NLP/spaCy)
    ↓
Database: Create/Update People + Interactions
    ↓
Response with stats
    ↓
Frontend shows success message
```

### 2. Profile Enrichment Flow

```
User clicks "Enrich Profile"
    ↓
POST /api/social-graph/people/{id}/enrich
    ↓
Backend enrichment pipeline
    ↓
Fetch all interactions for person
    ↓
Send to Claude via OpenRouter
    ↓
Extract structured information
    ↓
Update person record
    ↓
Response with fields updated
    ↓
Frontend refreshes person view
```

### 3. Viewing People Flow

```
User visits homepage
    ↓
PersonList component mounts
    ↓
GET /api/social-graph/people
    ↓
Backend queries database
    ↓
Returns array of PersonSummary
    ↓
Frontend renders PersonCard components
    ↓
User clicks person card
    ↓
Navigate to /people/{id}
    ↓
GET /api/social-graph/people/{id}
GET /api/social-graph/people/{id}/interactions
    ↓
Backend returns full person data + interactions
    ↓
Frontend renders PersonDetail component
```

## Type Alignment

### Backend → Frontend Type Mapping

The types are now fully aligned between backend and frontend:

| Backend (Python)              | Frontend (TypeScript)        |
|-------------------------------|------------------------------|
| `Person` (SQLAlchemy Model)   | `Person` (interface)         |
| `Interaction` (Model)         | `Interaction` (interface)    |
| `Relationship` (Model)        | `Relationship` (interface)   |
| `PersonResponse` (Pydantic)   | `PersonSummary` (interface)  |

**Key Fields:**
- `relationship_to_user` (backend) = `relationship_to_user` (frontend)
- `last_interaction_at` (backend) = `last_interaction_at` (frontend)
- `professional_background` (text in backend) = `professional_background` (string in frontend)

## API Endpoints Reference

### Base URL
- Frontend default: `http://localhost:8000/api/social-graph`
- Configurable via `VITE_API_URL` environment variable

### People Management

```typescript
// Get all people
GET /people
Response: PersonSummary[]

// Search/filter people
GET /people?search=john&relationship_type=colleague&skip=0&limit=20
Response: PersonSummary[]

// Get specific person
GET /people/{id}
Response: Person

// Create person
POST /people
Body: PersonCreate
Response: Person

// Update person
PATCH /people/{id}
Body: Partial<Person>
Response: Person

// Delete person
DELETE /people/{id}
Response: 204 No Content
```

### Interactions

```typescript
// Get person's interactions
GET /people/{id}/interactions?skip=0&limit=50
Response: Interaction[]

// Create interaction
POST /interactions
Body: InteractionCreate
Response: Interaction
```

### Text Ingestion

```typescript
// Ingest text and extract entities
POST /ingest
Body: {
  text: string,
  source_type?: string,
  source_id?: string,
  interaction_date?: string
}
Response: TextIngestionResponse
```

### Profile Enrichment

```typescript
// Enrich single profile with AI
POST /people/{id}/enrich
Response: {
  message: string,
  person_id: number,
  fields_updated: string[]
}

// Batch enrich all profiles
POST /enrich-all?min_interactions=1
Response: {
  total_people: number,
  enriched: number,
  skipped: number,
  failed: number,
  details: Array<...>
}
```

### Wiki Generation

```typescript
// Generate wiki for specific person
POST /wiki/generate
Body: { person_id: number }
Response: WikiGenerationResponse

// Generate wikis for all people
POST /wiki/generate
Body: {}
Response: WikiGenerationResponse
```

### Analytics

```typescript
// Get social graph statistics
GET /stats
Response: {
  total_people: number,
  total_interactions: number,
  total_relationships: number,
  avg_interactions_per_person: number
}
```

## Environment Configuration

### Frontend (.env)

```bash
# repo_src/frontend/.env
VITE_API_URL=http://localhost:8000/api/social-graph
VITE_APP_TITLE=LifeOS - Personal Social Graph
```

### Backend (.env)

```bash
# Project root or repo_src/backend/.env
OPENROUTER_API_KEY=sk-or-v1-xxxxx
OPENROUTER_MODEL=anthropic/claude-3.5-sonnet
DATABASE_URL=sqlite:///app_default.db
PORT=8000
LOG_LEVEL=info
```

## Running the Full Stack

### Option 1: Both Together (Recommended)

```bash
# From project root
pnpm dev
```

This starts:
- Frontend on http://localhost:5173
- Backend on http://localhost:8000

### Option 2: Separately

```bash
# Terminal 1: Backend
pnpm dev:backend

# Terminal 2: Frontend
pnpm dev:frontend
```

### Option 3: Production Build

```bash
# Build both
pnpm build

# Frontend build → repo_src/frontend/dist
# Backend runs with: python -m uvicorn repo_src.backend.main:app
```

## CORS Configuration

The backend is configured to accept requests from the frontend:

```python
# repo_src/backend/main.py
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # Vite dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

For production, update to your domain:
```python
allow_origins=["https://your-domain.com"]
```

## Error Handling

### Frontend Pattern

```typescript
try {
  const people = await fetchPeople();
  setPeople(people);
} catch (err) {
  console.error('Error loading people:', err);
  setError(err instanceof Error ? err.message : 'Failed to load people');
}
```

### Backend Pattern

```python
@router.get("/people/{person_id}")
async def get_person(person_id: int, db: Session = Depends(get_db)):
    person = db.query(Person).filter(Person.id == person_id).first()
    if not person:
        raise HTTPException(status_code=404, detail="Person not found")
    return person
```

## Common Integration Issues

### Issue 1: CORS Errors

**Symptom:**
```
Access to fetch at 'http://localhost:8000/api/social-graph/people'
from origin 'http://localhost:5173' has been blocked by CORS policy
```

**Solution:**
- Check backend CORS configuration includes frontend origin
- Restart backend after CORS changes

### Issue 2: 404 Not Found

**Symptom:** `GET /api/people 404 Not Found`

**Solution:**
- Ensure API base URL includes `/api/social-graph`
- Check `VITE_API_URL` in frontend `.env`
- Verify backend routes are registered in `main.py`

### Issue 3: Type Mismatches

**Symptom:** TypeScript errors or unexpected data structure

**Solution:**
- Use updated types in `/repo_src/frontend/src/types/person.ts`
- Field names must match backend exactly (snake_case)
- Numbers stay as numbers (not strings)

### Issue 4: OpenRouter API Errors

**Symptom:** `Failed to enrich profile: 401 Unauthorized`

**Solution:**
- Set `OPENROUTER_API_KEY` in backend `.env`
- Get key from https://openrouter.ai/
- Restart backend after adding key

## Development Workflow

### Adding a New Feature

1. **Define Backend Route**
   ```python
   # repo_src/backend/functions/your_feature.py
   @router.post("/your-endpoint")
   async def your_function(data: YourSchema, db: Session = Depends(get_db)):
       # Implementation
       return result
   ```

2. **Register Route**
   ```python
   # repo_src/backend/main.py
   from repo_src.backend.functions.your_feature import router as your_router
   app.include_router(your_router)
   ```

3. **Add Frontend API Function**
   ```typescript
   // repo_src/frontend/src/services/api.ts
   export async function yourFunction(data: YourType): Promise<ResultType> {
     const response = await fetch(`${API_BASE_URL}/your-endpoint`, {
       method: 'POST',
       headers: { 'Content-Type': 'application/json' },
       body: JSON.stringify(data),
     });
     if (!response.ok) throw new Error(`Failed: ${response.status}`);
     return response.json();
   }
   ```

4. **Create Frontend Component**
   ```typescript
   // repo_src/frontend/src/components/YourComponent.tsx
   import { yourFunction } from '../services/api';

   export function YourComponent() {
     // Use the API function
     const handleAction = async () => {
       const result = await yourFunction(data);
       // Update UI
     };
   }
   ```

5. **Test Integration**
   ```bash
   # Start both services
   pnpm dev

   # Open browser
   http://localhost:5173

   # Check network tab for API calls
   # Check backend logs for requests
   ```

## Testing the Integration

### Manual Testing Checklist

- [ ] Start backend: `pnpm dev:backend`
- [ ] Start frontend: `pnpm dev:frontend`
- [ ] Visit http://localhost:5173
- [ ] Check API health: http://localhost:8000/docs
- [ ] Test text ingestion (paste sample text)
- [ ] Verify people appear in list
- [ ] Click person card → verify detail view loads
- [ ] Test profile enrichment (requires OpenRouter key)
- [ ] Check browser console for errors
- [ ] Check backend terminal for request logs

### Sample Test Data

```typescript
// Paste this into text ingestion
const sampleText = `
Had a great meeting with Sarah Johnson from DataCorp today.
She's the VP of Engineering and is really interested in AI applications.
We discussed potential collaboration on the ML pipeline project.

Also caught up with Mike Chen, who's now working at StartupXYZ.
He mentioned they're hiring for backend engineers and asked if
I knew anyone interested.
`;
```

After ingestion, you should see:
- 2 new people created (Sarah Johnson, Mike Chen)
- 2 interactions recorded
- People appear in the list on homepage

## Debugging Tips

### Frontend Debugging

```typescript
// Add debug logging in API service
export async function fetchPeople() {
  console.log('Fetching from:', `${API_BASE_URL}/people`);
  const response = await fetch(`${API_BASE_URL}/people`);
  console.log('Response status:', response.status);
  const data = await response.json();
  console.log('Received data:', data);
  return data;
}
```

### Backend Debugging

```python
# Add logging in routes
import logging
logger = logging.getLogger(__name__)

@router.get("/people")
async def list_people(db: Session = Depends(get_db)):
    logger.info("Fetching all people")
    people = db.query(Person).all()
    logger.info(f"Found {len(people)} people")
    return people
```

### Network Debugging

```bash
# Watch API requests
# Browser DevTools → Network tab
# Filter: Fetch/XHR

# Or use curl
curl http://localhost:8000/api/social-graph/people

# Check response
curl -v http://localhost:8000/api/social-graph/stats
```

## Next Steps

1. ✅ Backend and frontend types are aligned
2. ✅ API endpoints are working
3. ✅ Components use correct field names
4. ✅ OpenRouter integration documented
5. 📝 Add authentication (JWT)
6. 📝 Add real-time updates (WebSockets)
7. 📝 Add relationship graph visualization
8. 📝 Deploy to production

## Resources

- **API Documentation**: http://localhost:8000/docs
- **Backend Setup**: `/docs/SETUP_BACKEND.md`
- **Backend Summary**: `/docs/BACKEND_SUMMARY.md`
- **API Reference**: `/docs/API_REFERENCE.md`
- **OpenRouter Docs**: https://openrouter.ai/docs
- **FastAPI Docs**: https://fastapi.tiangolo.com/
- **React Router**: https://reactrouter.com/
