from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from repo_src.backend.database.connection import get_db
from repo_src.backend.database.models import Relationship, Person
from repo_src.backend.data.schemas import (
    RelationshipCreate,
    RelationshipResponse,
    RelationshipUpdate
)

router = APIRouter(
    prefix="/api/relationships",
    tags=["relationships"],
    responses={404: {"description": "Relationship not found"}},
)

@router.post("/", response_model=RelationshipResponse, status_code=status.HTTP_201_CREATED)
def create_relationship(relationship: RelationshipCreate, db: Session = Depends(get_db)):
    """Create a new relationship between two people"""
    # Verify both people exist
    person1 = db.query(Person).filter(Person.id == relationship.person_id).first()
    person2 = db.query(Person).filter(Person.id == relationship.related_person_id).first()

    if not person1:
        raise HTTPException(status_code=404, detail=f"Person with id {relationship.person_id} not found")
    if not person2:
        raise HTTPException(status_code=404, detail=f"Person with id {relationship.related_person_id} not found")

    # Prevent self-relationships
    if relationship.person_id == relationship.related_person_id:
        raise HTTPException(status_code=400, detail="Cannot create a relationship between a person and themselves")

    db_relationship = Relationship(**relationship.dict())
    db.add(db_relationship)
    db.commit()
    db.refresh(db_relationship)
    return db_relationship

@router.get("/", response_model=List[RelationshipResponse])
def read_relationships(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Get a list of all relationships"""
    relationships = db.query(Relationship).offset(skip).limit(limit).all()
    return relationships

@router.get("/{relationship_id}", response_model=RelationshipResponse)
def read_relationship(relationship_id: int, db: Session = Depends(get_db)):
    """Get a specific relationship by ID"""
    db_relationship = db.query(Relationship).filter(Relationship.id == relationship_id).first()
    if db_relationship is None:
        raise HTTPException(status_code=404, detail="Relationship not found")
    return db_relationship

@router.put("/{relationship_id}", response_model=RelationshipResponse)
def update_relationship(relationship_id: int, relationship: RelationshipUpdate, db: Session = Depends(get_db)):
    """Update an existing relationship"""
    db_relationship = db.query(Relationship).filter(Relationship.id == relationship_id).first()
    if db_relationship is None:
        raise HTTPException(status_code=404, detail="Relationship not found")

    update_data = relationship.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_relationship, key, value)

    db.commit()
    db.refresh(db_relationship)
    return db_relationship

@router.delete("/{relationship_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_relationship(relationship_id: int, db: Session = Depends(get_db)):
    """Delete a relationship"""
    db_relationship = db.query(Relationship).filter(Relationship.id == relationship_id).first()
    if db_relationship is None:
        raise HTTPException(status_code=404, detail="Relationship not found")

    db.delete(db_relationship)
    db.commit()
    return None
