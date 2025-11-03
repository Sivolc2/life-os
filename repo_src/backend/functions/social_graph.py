"""
Social Graph API Endpoints

This module provides FastAPI endpoints for the LifeOS social graph system.
"""

from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File
from sqlalchemy.orm import Session
from typing import List, Optional
import os
from datetime import datetime

from repo_src.backend.database.connection import get_db
from repo_src.backend.database.models import Person, Interaction, Relationship
from repo_src.backend.data.schemas import (
    PersonCreate, PersonUpdate, PersonResponse,
    InteractionCreate, InteractionResponse,
    RelationshipCreate, RelationshipResponse,
    TextIngestionRequest, TextIngestionResponse,
    ProfileEnrichmentRequest, ProfileEnrichmentResponse,
    WikiGenerationRequest, WikiGenerationResponse,
    GraphQueryRequest, GraphQueryResponse
)
from repo_src.backend.pipelines.ingestion_pipeline import get_ingestion_pipeline
from repo_src.backend.pipelines.profile_enrichment import ProfileEnrichmentPipeline
from repo_src.backend.services.wiki_generation import get_wiki_generation_service
from repo_src.backend.services.state_manager import get_state_manager

router = APIRouter(prefix="/api/social-graph", tags=["social-graph"])


# ==================== Text Ingestion ====================

@router.post("/ingest", response_model=TextIngestionResponse)
async def ingest_text(
    request: TextIngestionRequest,
    db: Session = Depends(get_db)
):
    """
    Ingest text and extract entities to build the social graph.

    This endpoint analyzes the provided text, identifies mentions of people,
    creates or updates person records, and stores interaction data.
    """
    try:
        pipeline = get_ingestion_pipeline()
        result = await pipeline.ingest_text(
            text=request.text,
            db=db,
            source_type=request.source_type,
            source_id=request.source_id,
            interaction_date=request.interaction_date,
            use_claude_extraction=False,  # Use default extraction
            auto_enrich=True  # Auto-enrich profiles
        )

        return TextIngestionResponse(**result)

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ingestion failed: {str(e)}")


@router.post("/ingest/file", response_model=TextIngestionResponse)
async def ingest_file(
    file: UploadFile = File(...),
    source_type: Optional[str] = Query(None, description="Source type (e.g., transcript, note)"),
    db: Session = Depends(get_db)
):
    """
    Upload and ingest a text file to extract entities.

    Supports .txt, .md, and other text-based files.
    """
    try:
        # Read file content
        content = await file.read()
        text = content.decode('utf-8')

        # Use filename as source_id
        source_id = file.filename or f"upload-{datetime.now().isoformat()}"

        pipeline = get_ingestion_pipeline()
        result = await pipeline.ingest_text(
            text=text,
            db=db,
            source_type=source_type or "file_upload",
            source_id=source_id,
            interaction_date=datetime.now(),
            use_claude_extraction=False,
            auto_enrich=True
        )

        return TextIngestionResponse(**result)

    except UnicodeDecodeError:
        raise HTTPException(status_code=400, detail="File must be a text file (UTF-8 encoded)")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"File ingestion failed: {str(e)}")


@router.post("/ingest/batch")
async def ingest_batch(
    files: List[UploadFile] = File(...),
    source_type: Optional[str] = Query(None, description="Source type for all files"),
    db: Session = Depends(get_db)
):
    """
    Upload and ingest multiple text files at once.

    Returns summary of batch ingestion results.
    """
    try:
        pipeline = get_ingestion_pipeline()

        text_items = []
        for file in files:
            try:
                content = await file.read()
                text = content.decode('utf-8')

                text_items.append({
                    "text": text,
                    "source_type": source_type or "batch_upload",
                    "source_id": file.filename,
                    "interaction_date": datetime.now()
                })
            except UnicodeDecodeError:
                print(f"Warning: Skipping {file.filename} - not a text file")
                continue

        result = await pipeline.batch_ingest(
            text_items=text_items,
            db=db,
            use_claude_extraction=False,
            auto_enrich=True
        )

        return result

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Batch ingestion failed: {str(e)}")


# ==================== Person Endpoints ====================

@router.get("/people", response_model=List[PersonResponse])
async def list_people(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    search: Optional[str] = None,
    include_non_people: bool = Query(False, description="Include entities marked as non-people"),
    db: Session = Depends(get_db)
):
    """
    List all people in the social graph.

    Supports pagination and search by name.
    By default, only returns actual people (is_person=True).
    """
    query = db.query(Person)

    # Filter to only actual people by default
    if not include_non_people:
        query = query.filter(Person.is_person == True)

    if search:
        query = query.filter(Person.name.ilike(f"%{search}%"))

    people = query.offset(skip).limit(limit).all()
    return people


@router.get("/people/{person_id}", response_model=PersonResponse)
async def get_person(person_id: int, db: Session = Depends(get_db)):
    """
    Get a specific person by ID.
    """
    person = db.query(Person).filter(Person.id == person_id).first()
    if not person:
        raise HTTPException(status_code=404, detail="Person not found")

    return person


@router.post("/people", response_model=PersonResponse)
async def create_person(person: PersonCreate, db: Session = Depends(get_db)):
    """
    Manually create a new person in the social graph.
    """
    db_person = Person(**person.model_dump())
    db.add(db_person)
    db.commit()
    db.refresh(db_person)
    return db_person


@router.patch("/people/{person_id}", response_model=PersonResponse)
async def update_person(
    person_id: int,
    person_update: PersonUpdate,
    db: Session = Depends(get_db)
):
    """
    Update a person's profile information.
    """
    person = db.query(Person).filter(Person.id == person_id).first()
    if not person:
        raise HTTPException(status_code=404, detail="Person not found")

    # Update fields
    update_data = person_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(person, field, value)

    db.commit()
    db.refresh(person)
    return person


@router.delete("/people/{person_id}")
async def delete_person(person_id: int, db: Session = Depends(get_db)):
    """
    Delete a person and all their interactions.
    """
    person = db.query(Person).filter(Person.id == person_id).first()
    if not person:
        raise HTTPException(status_code=404, detail="Person not found")

    db.delete(person)
    db.commit()
    return {"message": f"Person {person_id} deleted successfully"}


# ==================== Interaction Endpoints ====================

@router.get("/people/{person_id}/interactions", response_model=List[InteractionResponse])
async def get_person_interactions(
    person_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=500),
    db: Session = Depends(get_db)
):
    """
    Get all interactions for a specific person.
    """
    person = db.query(Person).filter(Person.id == person_id).first()
    if not person:
        raise HTTPException(status_code=404, detail="Person not found")

    interactions = (
        db.query(Interaction)
        .filter(Interaction.person_id == person_id)
        .order_by(Interaction.interaction_date.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )

    return interactions


@router.post("/interactions", response_model=InteractionResponse)
async def create_interaction(
    interaction: InteractionCreate,
    db: Session = Depends(get_db)
):
    """
    Manually create a new interaction for a person.
    """
    # Verify person exists
    person = db.query(Person).filter(Person.id == interaction.person_id).first()
    if not person:
        raise HTTPException(status_code=404, detail="Person not found")

    db_interaction = Interaction(**interaction.model_dump())
    db.add(db_interaction)
    db.commit()
    db.refresh(db_interaction)

    # Update person's last interaction date
    person.last_interaction_at = db_interaction.interaction_date or db_interaction.created_at
    db.commit()

    return db_interaction


# ==================== Relationship Endpoints ====================

@router.get("/people/{person_id}/relationships", response_model=List[RelationshipResponse])
async def get_person_relationships(person_id: int, db: Session = Depends(get_db)):
    """
    Get all relationships for a specific person.
    """
    person = db.query(Person).filter(Person.id == person_id).first()
    if not person:
        raise HTTPException(status_code=404, detail="Person not found")

    relationships = (
        db.query(Relationship)
        .filter(
            (Relationship.person_id == person_id) |
            (Relationship.related_person_id == person_id)
        )
        .all()
    )

    return relationships


@router.post("/relationships", response_model=RelationshipResponse)
async def create_relationship(
    relationship: RelationshipCreate,
    db: Session = Depends(get_db)
):
    """
    Create a relationship between two people.
    """
    # Verify both people exist
    person1 = db.query(Person).filter(Person.id == relationship.person_id).first()
    person2 = db.query(Person).filter(Person.id == relationship.related_person_id).first()

    if not person1 or not person2:
        raise HTTPException(status_code=404, detail="One or both people not found")

    db_relationship = Relationship(**relationship.model_dump())
    db.add(db_relationship)
    db.commit()
    db.refresh(db_relationship)

    return db_relationship


# ==================== Profile Enrichment ====================

@router.post("/people/{person_id}/enrich", response_model=ProfileEnrichmentResponse)
async def enrich_person_profile(
    person_id: int,
    db: Session = Depends(get_db)
):
    """
    Enrich a person's profile using Claude AI.

    This analyzes all interactions for the person and extracts structured information.
    """
    try:
        pipeline = ProfileEnrichmentPipeline()
        result = pipeline.enrich_person_profile(person_id, db)

        return ProfileEnrichmentResponse(
            message="Profile enriched successfully",
            person_id=person_id,
            fields_updated=result["fields_updated"]
        )

    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Enrichment failed: {str(e)}")


@router.post("/enrich-all", response_model=dict)
async def enrich_all_profiles(
    min_interactions: int = Query(1, ge=1),
    db: Session = Depends(get_db)
):
    """
    Enrich all person profiles that have sufficient interaction data.
    """
    try:
        pipeline = ProfileEnrichmentPipeline()
        result = pipeline.enrich_all_profiles(db, min_interactions)

        return result

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Batch enrichment failed: {str(e)}")


# ==================== Wiki Generation ====================

@router.post("/wiki/generate", response_model=WikiGenerationResponse)
async def generate_wiki(
    request: WikiGenerationRequest,
    db: Session = Depends(get_db)
):
    """
    Generate wiki markdown files for person profiles.

    If person_id is provided, generates wiki for that person only.
    Otherwise, generates wikis for all people.
    """
    try:
        wiki_service = get_wiki_generation_service()

        if request.person_id:
            # Generate for single person
            person = db.query(Person).filter(Person.id == request.person_id).first()
            if not person:
                raise HTTPException(status_code=404, detail="Person not found")

            # Skip if not actually a person
            if not person.is_person:
                raise HTTPException(status_code=400, detail="Cannot generate wiki for non-person entity")

            # Get interactions and relationships
            interactions = db.query(Interaction).filter(
                Interaction.person_id == request.person_id
            ).all()

            relationships = db.query(Relationship).filter(
                (Relationship.person_id == request.person_id) |
                (Relationship.related_person_id == request.person_id)
            ).all()

            # Convert to dicts
            person_data = {
                "id": person.id,
                "name": person.name,
                "relationship_to_user": person.relationship_to_user,
                "professional_background": person.professional_background,
                "key_information": person.key_information,
                "goals": person.goals,
                "interests": person.interests,
                "email": person.email,
                "phone": person.phone,
                "profile_data": person.profile_data,
                "created_at": person.created_at,
                "updated_at": person.updated_at,
                "last_interaction_at": person.last_interaction_at
            }

            interaction_dicts = [
                {
                    "content": i.content,
                    "context": i.context,
                    "source_type": i.source_type,
                    "interaction_date": i.interaction_date,
                    "created_at": i.created_at
                }
                for i in interactions
            ]

            relationship_dicts = [
                {
                    "relationship_type": r.relationship_type,
                    "description": r.description
                }
                for r in relationships
            ]

            wiki_service.generate_wiki_page(person_data, interaction_dicts, relationship_dicts)
            files_generated = 1

        else:
            # Generate for all people (only actual people, not concepts/etc)
            people = db.query(Person).filter(Person.is_person == True).all()

            for person in people:
                interactions = db.query(Interaction).filter(
                    Interaction.person_id == person.id
                ).all()

                relationships = db.query(Relationship).filter(
                    (Relationship.person_id == person.id) |
                    (Relationship.related_person_id == person.id)
                ).all()

                person_data = {
                    "id": person.id,
                    "name": person.name,
                    "relationship_to_user": person.relationship_to_user,
                    "professional_background": person.professional_background,
                    "key_information": person.key_information,
                    "goals": person.goals,
                    "interests": person.interests,
                    "email": person.email,
                    "phone": person.phone,
                    "profile_data": person.profile_data,
                    "created_at": person.created_at,
                    "updated_at": person.updated_at,
                    "last_interaction_at": person.last_interaction_at
                }

                interaction_dicts = [
                    {
                        "content": i.content,
                        "context": i.context,
                        "source_type": i.source_type,
                        "interaction_date": i.interaction_date,
                        "created_at": i.created_at
                    }
                    for i in interactions
                ]

                relationship_dicts = [
                    {
                        "relationship_type": r.relationship_type,
                        "description": r.description
                    }
                    for r in relationships
                ]

                wiki_service.generate_wiki_page(person_data, interaction_dicts, relationship_dicts)

            files_generated = len(people)

            # Generate index page
            people_dicts = [
                {
                    "name": p.name,
                    "relationship_to_user": p.relationship_to_user
                }
                for p in people
            ]
            wiki_service.generate_index_page(people_dicts)

        return WikiGenerationResponse(
            message="Wiki generated successfully",
            files_generated=files_generated,
            output_path=wiki_service.get_output_directory()
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Wiki generation failed: {str(e)}")


# ==================== Stats and Analytics ====================

@router.get("/stats")
async def get_stats(db: Session = Depends(get_db)):
    """
    Get statistics about the social graph.
    Only counts actual people (is_person=True).
    """
    # Only count actual people
    total_people = db.query(Person).filter(Person.is_person == True).count()

    # Get IDs of actual people for filtering interactions/relationships
    actual_person_ids = [p.id for p in db.query(Person.id).filter(Person.is_person == True).all()]

    # Count interactions for actual people only
    total_interactions = db.query(Interaction).filter(
        Interaction.person_id.in_(actual_person_ids)
    ).count() if actual_person_ids else 0

    # Count relationships involving actual people only
    total_relationships = db.query(Relationship).filter(
        (Relationship.person_id.in_(actual_person_ids)) &
        (Relationship.related_person_id.in_(actual_person_ids))
    ).count() if actual_person_ids else 0

    return {
        "total_people": total_people,
        "total_interactions": total_interactions,
        "total_relationships": total_relationships,
        "avg_interactions_per_person": (
            total_interactions / total_people if total_people > 0 else 0
        )
    }


# ==================== State Management ====================

@router.post("/state/export")
async def export_state(db: Session = Depends(get_db)):
    """
    Export the entire database state to a JSON file.

    This creates a snapshot of all people, interactions, and relationships
    that can be used to restore the database or share data.
    """
    try:
        state_manager = get_state_manager()
        output_path = state_manager.export_state(db)

        return {
            "message": "State exported successfully",
            "file_path": output_path,
            "stats": {
                "total_people": db.query(Person).count(),
                "total_interactions": db.query(Interaction).count(),
                "total_relationships": db.query(Relationship).count()
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Export failed: {str(e)}")


@router.post("/state/import")
async def import_state(
    clear_existing: bool = Query(False, description="Clear existing data before import"),
    db: Session = Depends(get_db)
):
    """
    Import database state from a JSON file.

    By default, merges with existing data. Set clear_existing=true to replace all data.
    """
    try:
        state_manager = get_state_manager()

        if not state_manager.state_exists():
            raise HTTPException(
                status_code=404,
                detail=f"State file not found at {state_manager.get_state_file_path()}"
            )

        stats = state_manager.import_state(db, clear_existing=clear_existing)

        return {
            "message": "State imported successfully",
            "stats": stats
        }
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Import failed: {str(e)}")


@router.get("/state/exists")
async def check_state_exists():
    """
    Check if a state file exists and can be imported.
    """
    state_manager = get_state_manager()
    return {
        "exists": state_manager.state_exists(),
        "path": state_manager.get_state_file_path()
    }


@router.post("/sample-data/load")
async def load_sample_data(db: Session = Depends(get_db)):
    """
    Load sample data from the sample_data directory.

    This ingests all markdown files from sample_data/obsidian_notes/ and processes them.
    """
    try:
        from pathlib import Path
        import sys

        # Find project root (where sample_data directory is located)
        # Work backwards from the current file
        current_file = Path(__file__).resolve()
        project_root = current_file.parent.parent.parent.parent  # Go up to project root
        sample_data_dir = project_root / "sample_data" / "obsidian_notes"

        if not sample_data_dir.exists():
            raise HTTPException(
                status_code=404,
                detail=f"Sample data directory not found: {sample_data_dir}. Project root: {project_root}"
            )

        # Get all markdown files except README and SAMPLE
        md_files = [
            f for f in sample_data_dir.glob("*.md")
            if f.name != "README.md"
            and not f.name.startswith(".")
            and "SAMPLE" not in f.name.upper()
        ]

        if not md_files:
            raise HTTPException(
                status_code=404,
                detail="No markdown files found in sample_data directory"
            )

        # Prepare text items for batch ingestion
        pipeline = get_ingestion_pipeline()
        text_items = []

        for md_file in md_files:
            with open(md_file, "r", encoding="utf-8") as f:
                text = f.read()

                # Extract person name from filename if it matches "1on1 - Name.md" pattern
                import re
                filename_match = re.match(r'1on1\s*-\s*(.+)\.md$', md_file.name, re.IGNORECASE)
                person_name = filename_match.group(1).strip() if filename_match else None

                text_items.append({
                    "text": text,
                    "source_type": "sample_note",
                    "source_id": md_file.name,
                    "interaction_date": datetime.now(),
                    "primary_person": person_name  # Add the person from filename
                })

        # Batch ingest without enrichment (enrichment can be done manually later)
        result = await pipeline.batch_ingest(
            text_items=text_items,
            db=db,
            use_claude_extraction=False,
            auto_enrich=False
        )

        # Export state after successful ingestion
        state_manager = get_state_manager()
        state_file = state_manager.export_state(db)

        return {
            "message": "Sample data loaded successfully",
            "files_processed": len(md_files),
            "ingestion_result": result,
            "state_exported_to": state_file
        }

    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Sample data load failed: {str(e)}")


# ==================== Graph Query with LLM ====================

@router.post("/query", response_model=GraphQueryResponse)
async def query_graph(
    request: GraphQueryRequest,
    db: Session = Depends(get_db)
):
    """
    Query the social graph using natural language powered by LLM.

    This endpoint allows you to ask questions about your network, analyze patterns,
    get summaries, and receive suggestions based on your social graph data.
    """
    try:
        from repo_src.backend.adapters.claude_adapter import ClaudeAdapter

        # Initialize Claude adapter
        adapter = ClaudeAdapter()

        # Gather relevant context from the database
        people = db.query(Person).filter(Person.is_person == True).all()

        # Build context summary
        context = {
            "people_count": len(people),
            "people": []
        }

        for person in people[:50]:  # Limit to 50 people to avoid token limits
            person_context = {
                "name": person.name,
                "relationship": person.relationship_to_user,
                "professional_background": person.professional_background,
                "key_information": person.key_information,
                "last_interaction": person.last_interaction_at.isoformat() if person.last_interaction_at else None
            }

            # Get interaction count
            interaction_count = db.query(Interaction).filter(
                Interaction.person_id == person.id
            ).count()
            person_context["interaction_count"] = interaction_count

            context["people"].append(person_context)

        # Get total interaction count
        total_interactions = db.query(Interaction).count()
        context["total_interactions"] = total_interactions

        # Get total relationships
        total_relationships = db.query(Relationship).count()
        context["total_relationships"] = total_relationships

        # Build prompt for Claude
        prompt = f"""You are an AI assistant helping analyze a personal social graph/network.

User's Query: {request.query}

Social Graph Context:
- Total people in network: {context['people_count']}
- Total interactions recorded: {total_interactions}
- Total relationships: {total_relationships}

People in Network:
"""

        for p in context["people"]:
            prompt += f"\n- {p['name']}"
            if p['relationship']:
                prompt += f" ({p['relationship']})"
            if p['professional_background']:
                prompt += f" - {p['professional_background']}"
            if p['interaction_count'] > 0:
                prompt += f" - {p['interaction_count']} interactions"

        prompt += "\n\nBased on this social graph data, please provide a helpful, insightful answer to the user's query. Be specific and reference actual people and data from the graph when relevant."

        # Query Claude
        completion = adapter.client.chat.completions.create(
            model=adapter.model,
            messages=[
                {"role": "user", "content": prompt}
            ],
            max_tokens=1500
        )

        response_text = completion.choices[0].message.content

        return GraphQueryResponse(
            query=request.query,
            response=response_text,
            context_used=context if request.include_context else None
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Query failed: {str(e)}")
