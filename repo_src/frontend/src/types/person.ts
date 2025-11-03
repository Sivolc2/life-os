/**
 * Core data types for the LifeOS social graph
 * These types align with the backend SQLAlchemy models
 */

export interface Interaction {
  id: number;
  person_id: number;
  source_type?: string;
  source_id?: string;
  content: string;
  context?: string;
  sentiment?: string;
  topics?: string[];
  action_items?: Array<{
    description: string;
    due_date?: string;
    priority?: string;
  }>;
  interaction_date?: string;
  created_at: string;
  updated_at: string;
}

export interface Person {
  id: number;
  name: string;
  relationship_to_user?: string;

  // Profile information
  professional_background?: string;
  key_information?: string;
  goals?: string;
  interests?: string;

  // Contact information
  email?: string;
  phone?: string;

  // Metadata - flexible JSON storage
  profile_data?: Record<string, any>;

  // Timestamps
  created_at: string;
  updated_at: string;
  last_interaction_at?: string;

  // Related data (loaded separately)
  interactions?: Interaction[];
  relationships?: Relationship[];
}

export interface PersonSummary {
  id: number;
  name: string;
  relationship_to_user?: string;
  email?: string;
  last_interaction_at?: string;
  created_at: string;
  updated_at: string;
}

export interface Relationship {
  id: number;
  person_id: number;
  related_person_id: number;
  relationship_type?: string;
  description?: string;
  strength?: number;
  created_at: string;
  updated_at: string;
}

export interface SearchFilters {
  search?: string;  // Changed from 'query' to match backend
  relationship_to_user?: string;  // Changed from 'relationship'
  skip?: number;
  limit?: number;
}
