from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime

from repo_src.backend.database.connection import get_db
from repo_src.backend.database.models import Interaction, Person
from repo_src.backend.data.schemas import (
    InteractionCreate,
    InteractionResponse,
    InteractionUpdate
)

router = APIRouter(
    prefix="/api/interactions",
    tags=["interactions"],
    responses={404: {"description": "Interaction not found"}},
)

@router.post("/", response_model=InteractionResponse, status_code=status.HTTP_201_CREATED)
def create_interaction(interaction: InteractionCreate, db: Session = Depends(get_db)):
    """Create a new interaction for a person"""
    # Verify person exists
    person = db.query(Person).filter(Person.id == interaction.person_id).first()
    if not person:
        raise HTTPException(status_code=404, detail=f"Person with id {interaction.person_id} not found")

    db_interaction = Interaction(**interaction.dict())
    db.add(db_interaction)

    # Update last_interaction_at on the person
    if interaction.interaction_date:
        if not person.last_interaction_at or interaction.interaction_date > person.last_interaction_at:
            person.last_interaction_at = interaction.interaction_date
    else:
        person.last_interaction_at = datetime.utcnow()

    db.commit()
    db.refresh(db_interaction)
    return db_interaction

@router.get("/", response_model=List[InteractionResponse])
def read_interactions(
    skip: int = 0,
    limit: int = 100,
    person_id: Optional[int] = Query(None, description="Filter by person ID"),
    source_type: Optional[str] = Query(None, description="Filter by source type"),
    db: Session = Depends(get_db)
):
    """Get a list of interactions with optional filters"""
    query = db.query(Interaction)

    if person_id:
        query = query.filter(Interaction.person_id == person_id)

    if source_type:
        query = query.filter(Interaction.source_type == source_type)

    interactions = query.order_by(Interaction.interaction_date.desc()).offset(skip).limit(limit).all()
    return interactions

@router.get("/{interaction_id}", response_model=InteractionResponse)
def read_interaction(interaction_id: int, db: Session = Depends(get_db)):
    """Get a specific interaction by ID"""
    db_interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
    if db_interaction is None:
        raise HTTPException(status_code=404, detail="Interaction not found")
    return db_interaction

@router.put("/{interaction_id}", response_model=InteractionResponse)
def update_interaction(interaction_id: int, interaction: InteractionUpdate, db: Session = Depends(get_db)):
    """Update an existing interaction"""
    db_interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
    if db_interaction is None:
        raise HTTPException(status_code=404, detail="Interaction not found")

    update_data = interaction.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_interaction, key, value)

    db.commit()
    db.refresh(db_interaction)
    return db_interaction

@router.delete("/{interaction_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_interaction(interaction_id: int, db: Session = Depends(get_db)):
    """Delete an interaction"""
    db_interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
    if db_interaction is None:
        raise HTTPException(status_code=404, detail="Interaction not found")

    db.delete(db_interaction)
    db.commit()
    return None
