from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, JSON, Boolean
from sqlalchemy.sql import func # for server_default=func.now()
from sqlalchemy.orm import relationship
from repo_src.backend.database.connection import Base

class Item(Base):
    __tablename__ = "items"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String, index=True, nullable=False)
    description = Column(String, index=True, nullable=True)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now()) # server_default for initial creation


class Person(Base):
    """Represents a person in the social graph."""
    __tablename__ = "people"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String, index=True, nullable=False)

    # Profile information
    relationship_to_user = Column(String, nullable=True)  # e.g., "colleague", "friend", "family"
    professional_background = Column(Text, nullable=True)
    key_information = Column(Text, nullable=True)
    goals = Column(Text, nullable=True)
    interests = Column(Text, nullable=True)

    # Contact information
    email = Column(String, nullable=True)
    phone = Column(String, nullable=True)

    # Metadata
    profile_data = Column(JSON, nullable=True)  # Flexible JSON storage for additional structured data
    is_person = Column(Boolean, nullable=False, default=True, server_default='1')  # Flag to filter out non-person entities

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())
    last_interaction_at = Column(DateTime(timezone=True), nullable=True)

    # Relationships
    interactions = relationship("Interaction", back_populates="person", cascade="all, delete-orphan")
    relationships_from = relationship("Relationship", foreign_keys="Relationship.person_id", back_populates="person", cascade="all, delete-orphan")
    relationships_to = relationship("Relationship", foreign_keys="Relationship.related_person_id", back_populates="related_person", cascade="all, delete-orphan")


class Interaction(Base):
    """Represents an interaction or mention of a person in source text."""
    __tablename__ = "interactions"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    person_id = Column(Integer, ForeignKey("people.id"), nullable=False)

    # Source information
    source_type = Column(String, nullable=True)  # e.g., "transcript", "message", "note"
    source_id = Column(String, nullable=True)  # Reference to external source

    # Content
    content = Column(Text, nullable=False)  # The text content where person was mentioned
    context = Column(Text, nullable=True)  # Additional context around the interaction

    # Extracted information
    sentiment = Column(String, nullable=True)  # e.g., "positive", "neutral", "negative"
    topics = Column(JSON, nullable=True)  # List of topics discussed
    action_items = Column(JSON, nullable=True)  # Any action items identified

    # Timestamps
    interaction_date = Column(DateTime(timezone=True), nullable=True)  # When the interaction occurred
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())

    # Relationships
    person = relationship("Person", back_populates="interactions")


class Relationship(Base):
    """Represents a relationship between two people in the graph."""
    __tablename__ = "relationships"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    person_id = Column(Integer, ForeignKey("people.id"), nullable=False)
    related_person_id = Column(Integer, ForeignKey("people.id"), nullable=False)

    # Relationship information
    relationship_type = Column(String, nullable=True)  # e.g., "colleague_of", "friend_of", "works_with"
    description = Column(Text, nullable=True)  # Description of how they're related
    strength = Column(Integer, nullable=True)  # Optional: 1-10 scale of relationship strength

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())

    # Relationships
    person = relationship("Person", foreign_keys=[person_id], back_populates="relationships_from")
    related_person = relationship("Person", foreign_keys=[related_person_id], back_populates="relationships_to") 