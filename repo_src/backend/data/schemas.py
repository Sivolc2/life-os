from pydantic import BaseModel, Field
from typing import Optional, Dict, List, Any
from datetime import datetime

class ItemBase(BaseModel):
    name: str
    description: Optional[str] = None

class ItemCreate(ItemBase):
    """Schema for creating a new item"""
    pass

class ItemUpdate(BaseModel):
    """Schema for updating an existing item"""
    name: Optional[str] = None
    description: Optional[str] = None

class ItemResponse(ItemBase):
    """Schema for returning item data in responses"""
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True # Updated from orm_mode for Pydantic V2 compatibility


# ================== Person Schemas ==================

class PersonBase(BaseModel):
    name: str
    relationship_to_user: Optional[str] = None
    professional_background: Optional[str] = None
    key_information: Optional[str] = None
    goals: Optional[str] = None
    interests: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    profile_data: Optional[Dict[str, Any]] = None

class PersonCreate(PersonBase):
    """Schema for creating a new person"""
    pass

class PersonUpdate(BaseModel):
    """Schema for updating an existing person"""
    name: Optional[str] = None
    relationship_to_user: Optional[str] = None
    professional_background: Optional[str] = None
    key_information: Optional[str] = None
    goals: Optional[str] = None
    interests: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    profile_data: Optional[Dict[str, Any]] = None
    last_interaction_at: Optional[datetime] = None

class PersonResponse(PersonBase):
    """Schema for returning person data in responses"""
    id: int
    is_person: bool = True  # Flag to indicate if this is actually a person
    created_at: datetime
    updated_at: datetime
    last_interaction_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# ================== Interaction Schemas ==================

class InteractionBase(BaseModel):
    person_id: int
    source_type: Optional[str] = None
    source_id: Optional[str] = None
    content: str
    context: Optional[str] = None
    sentiment: Optional[str] = None
    topics: Optional[List[str]] = None
    action_items: Optional[List[Dict[str, Any]]] = None
    interaction_date: Optional[datetime] = None

class InteractionCreate(InteractionBase):
    """Schema for creating a new interaction"""
    pass

class InteractionUpdate(BaseModel):
    """Schema for updating an existing interaction"""
    source_type: Optional[str] = None
    source_id: Optional[str] = None
    content: Optional[str] = None
    context: Optional[str] = None
    sentiment: Optional[str] = None
    topics: Optional[List[str]] = None
    action_items: Optional[List[Dict[str, Any]]] = None
    interaction_date: Optional[datetime] = None

class InteractionResponse(InteractionBase):
    """Schema for returning interaction data in responses"""
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ================== Relationship Schemas ==================

class RelationshipBase(BaseModel):
    person_id: int
    related_person_id: int
    relationship_type: Optional[str] = None
    description: Optional[str] = None
    strength: Optional[int] = Field(None, ge=1, le=10)

class RelationshipCreate(RelationshipBase):
    """Schema for creating a new relationship"""
    pass

class RelationshipUpdate(BaseModel):
    """Schema for updating an existing relationship"""
    relationship_type: Optional[str] = None
    description: Optional[str] = None
    strength: Optional[int] = Field(None, ge=1, le=10)

class RelationshipResponse(RelationshipBase):
    """Schema for returning relationship data in responses"""
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ================== Ingestion Schemas ==================

class TextIngestionRequest(BaseModel):
    """Schema for text ingestion request"""
    text: str = Field(..., description="The text to process for entity extraction")
    source_type: Optional[str] = Field(None, description="Type of source (e.g., 'transcript', 'message', 'note')")
    source_id: Optional[str] = Field(None, description="ID of the source document")
    interaction_date: Optional[datetime] = Field(None, description="When the interaction occurred")

class ExtractedEntity(BaseModel):
    """Schema for an extracted entity (person)"""
    name: str
    context: str
    confidence: Optional[float] = None

class TextIngestionResponse(BaseModel):
    """Schema for text ingestion response"""
    message: str
    entities_found: int
    people_created: int
    people_updated: int
    interactions_created: int
    extracted_entities: List[ExtractedEntity]

class ProfileEnrichmentRequest(BaseModel):
    """Schema for requesting profile enrichment"""
    person_id: int

class ProfileEnrichmentResponse(BaseModel):
    """Schema for profile enrichment response"""
    message: str
    person_id: int
    fields_updated: List[str]

class WikiGenerationRequest(BaseModel):
    """Schema for wiki generation request"""
    person_id: Optional[int] = Field(None, description="Generate wiki for specific person, or all if not specified")

class WikiGenerationResponse(BaseModel):
    """Schema for wiki generation response"""
    message: str
    files_generated: int
    output_path: str


# ================== Graph Query Schemas ==================

class GraphQueryRequest(BaseModel):
    """Schema for querying the social graph with LLM"""
    query: str = Field(..., description="Natural language query about the social graph")
    include_context: bool = Field(True, description="Whether to include relevant graph context in the response")

class GraphQueryResponse(BaseModel):
    """Schema for graph query response"""
    query: str
    response: str
    context_used: Optional[Dict[str, Any]] = Field(None, description="Context from the graph that was used to answer the query") 