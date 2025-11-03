from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime

from repo_src.backend.database.connection import get_db
from repo_src.backend.database.models import Person, Interaction, Relationship
from repo_src.backend.data.schemas import (
    PersonCreate,
    PersonResponse,
    PersonUpdate,
    InteractionResponse
)

router = APIRouter(
    prefix="/api/people",
    tags=["people"],
    responses={404: {"description": "Person not found"}},
)

@router.post("/", response_model=PersonResponse, status_code=status.HTTP_201_CREATED)
def create_person(person: PersonCreate, db: Session = Depends(get_db)):
    """Create a new person in the social graph"""
    db_person = Person(**person.dict())
    db.add(db_person)
    db.commit()
    db.refresh(db_person)
    return db_person

@router.get("/", response_model=List[PersonResponse])
def read_people(
    skip: int = 0,
    limit: int = 100,
    search: Optional[str] = Query(None, description="Search by name"),
    relationship_type: Optional[str] = Query(None, description="Filter by relationship to user"),
    db: Session = Depends(get_db)
):
    """Get a list of people from the database with optional filters"""
    query = db.query(Person)

    if search:
        query = query.filter(Person.name.ilike(f"%{search}%"))

    if relationship_type:
        query = query.filter(Person.relationship_to_user == relationship_type)

    people = query.offset(skip).limit(limit).all()
    return people

@router.get("/{person_id}", response_model=PersonResponse)
def read_person(person_id: int, db: Session = Depends(get_db)):
    """Get a specific person by ID"""
    db_person = db.query(Person).filter(Person.id == person_id).first()
    if db_person is None:
        raise HTTPException(status_code=404, detail="Person not found")
    return db_person

@router.put("/{person_id}", response_model=PersonResponse)
def update_person(person_id: int, person: PersonUpdate, db: Session = Depends(get_db)):
    """Update an existing person's profile"""
    db_person = db.query(Person).filter(Person.id == person_id).first()
    if db_person is None:
        raise HTTPException(status_code=404, detail="Person not found")

    update_data = person.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_person, key, value)

    db.commit()
    db.refresh(db_person)
    return db_person

@router.delete("/{person_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_person(person_id: int, db: Session = Depends(get_db)):
    """Delete a person from the database"""
    db_person = db.query(Person).filter(Person.id == person_id).first()
    if db_person is None:
        raise HTTPException(status_code=404, detail="Person not found")

    db.delete(db_person)
    db.commit()
    return None

@router.get("/{person_id}/interactions", response_model=List[InteractionResponse])
def get_person_interactions(
    person_id: int,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get all interactions for a specific person"""
    db_person = db.query(Person).filter(Person.id == person_id).first()
    if db_person is None:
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

@router.get("/{person_id}/relationships")
def get_person_relationships(person_id: int, db: Session = Depends(get_db)):
    """Get all relationships for a specific person"""
    db_person = db.query(Person).filter(Person.id == person_id).first()
    if db_person is None:
        raise HTTPException(status_code=404, detail="Person not found")

    # Get relationships where this person is the source
    outgoing = (
        db.query(Relationship)
        .filter(Relationship.person_id == person_id)
        .all()
    )

    # Get relationships where this person is the target
    incoming = (
        db.query(Relationship)
        .filter(Relationship.related_person_id == person_id)
        .all()
    )

    return {
        "person_id": person_id,
        "outgoing_relationships": [
            {
                "id": r.id,
                "related_person_id": r.related_person_id,
                "relationship_type": r.relationship_type,
                "description": r.description,
                "strength": r.strength
            }
            for r in outgoing
        ],
        "incoming_relationships": [
            {
                "id": r.id,
                "from_person_id": r.person_id,
                "relationship_type": r.relationship_type,
                "description": r.description,
                "strength": r.strength
            }
            for r in incoming
        ]
    }
