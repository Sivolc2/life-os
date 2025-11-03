/**
 * API service layer for communicating with the LifeOS backend
 * Assumes backend will provide these endpoints
 */

import type { Person, PersonSummary, SearchFilters } from '../types';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/social-graph';

/**
 * Fetch all people in the social graph
 */
export async function fetchPeople(): Promise<PersonSummary[]> {
  const response = await fetch(`${API_BASE_URL}/people`);
  if (!response.ok) {
    throw new Error(`Failed to fetch people: ${response.status} ${response.statusText}`);
  }
  return response.json();
}

/**
 * Fetch detailed information for a specific person
 */
export async function fetchPerson(id: string | number): Promise<Person> {
  const response = await fetch(`${API_BASE_URL}/people/${id}`);
  if (!response.ok) {
    throw new Error(`Failed to fetch person ${id}: ${response.status} ${response.statusText}`);
  }
  return response.json();
}

/**
 * Search and filter people in the social graph
 * Uses the main /people endpoint with query parameters
 */
export async function searchPeople(filters: SearchFilters): Promise<PersonSummary[]> {
  const params = new URLSearchParams();

  if (filters.search) params.append('search', filters.search);
  if (filters.relationship_to_user) params.append('relationship_type', filters.relationship_to_user);
  if (filters.skip !== undefined) params.append('skip', filters.skip.toString());
  if (filters.limit !== undefined) params.append('limit', filters.limit.toString());

  const response = await fetch(`${API_BASE_URL}/people?${params.toString()}`);
  if (!response.ok) {
    throw new Error(`Failed to search people: ${response.status} ${response.statusText}`);
  }
  return response.json();
}

/**
 * Create a new person profile
 */
export async function createPerson(person: Partial<Person>): Promise<Person> {
  const response = await fetch(`${API_BASE_URL}/people`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(person),
  });

  if (!response.ok) {
    throw new Error(`Failed to create person: ${response.status} ${response.statusText}`);
  }
  return response.json();
}

/**
 * Update an existing person profile
 */
export async function updatePerson(id: string | number, updates: Partial<Person>): Promise<Person> {
  const response = await fetch(`${API_BASE_URL}/people/${id}`, {
    method: 'PATCH',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(updates),
  });

  if (!response.ok) {
    throw new Error(`Failed to update person ${id}: ${response.status} ${response.statusText}`);
  }
  return response.json();
}

/**
 * Delete a person from the social graph
 */
export async function deletePerson(id: string | number): Promise<void> {
  const response = await fetch(`${API_BASE_URL}/people/${id}`, {
    method: 'DELETE',
  });

  if (!response.ok) {
    throw new Error(`Failed to delete person ${id}: ${response.status} ${response.statusText}`);
  }
}

// ==================== LifeOS-Specific Features ====================

export interface TextIngestionRequest {
  text: string;
  source_type?: string;
  source_id?: string;
  interaction_date?: string;
}

export interface TextIngestionResponse {
  message: string;
  entities_found: number;
  people_created: number;
  people_updated: number;
  interactions_created: number;
  extracted_entities: Array<{
    name: string;
    context: string;
    confidence?: number;
  }>;
}

export interface Interaction {
  id: number;
  person_id: number;
  source_type?: string;
  source_id?: string;
  content: string;
  context?: string;
  sentiment?: string;
  topics?: string[];
  action_items?: any[];
  interaction_date?: string;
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

export interface ProfileEnrichmentResponse {
  message: string;
  person_id: number;
  fields_updated: string[];
}

export interface WikiGenerationResponse {
  message: string;
  files_generated: number;
  output_path: string;
}

export interface Stats {
  total_people: number;
  total_interactions: number;
  total_relationships: number;
  avg_interactions_per_person: number;
}

/**
 * Ingest text and extract entities automatically
 */
export async function ingestText(request: TextIngestionRequest): Promise<TextIngestionResponse> {
  const response = await fetch(`${API_BASE_URL}/ingest`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(request),
  });

  if (!response.ok) {
    throw new Error(`Failed to ingest text: ${response.status} ${response.statusText}`);
  }
  return response.json();
}

/**
 * Get interactions for a specific person
 */
export async function fetchInteractions(personId: string | number): Promise<Interaction[]> {
  const response = await fetch(`${API_BASE_URL}/people/${personId}/interactions`);
  if (!response.ok) {
    throw new Error(`Failed to fetch interactions: ${response.status} ${response.statusText}`);
  }
  return response.json();
}

/**
 * Get relationships for a specific person
 */
export async function fetchRelationships(personId: string | number): Promise<Relationship[]> {
  const response = await fetch(`${API_BASE_URL}/people/${personId}/relationships`);
  if (!response.ok) {
    throw new Error(`Failed to fetch relationships: ${response.status} ${response.statusText}`);
  }
  return response.json();
}

/**
 * Enrich a person's profile using AI
 */
export async function enrichProfile(personId: string | number): Promise<ProfileEnrichmentResponse> {
  const response = await fetch(`${API_BASE_URL}/people/${personId}/enrich`, {
    method: 'POST',
  });

  if (!response.ok) {
    throw new Error(`Failed to enrich profile: ${response.status} ${response.statusText}`);
  }
  return response.json();
}

/**
 * Generate wiki pages for people
 */
export async function generateWiki(personId?: string | number): Promise<WikiGenerationResponse> {
  const body = personId ? { person_id: personId } : {};
  const response = await fetch(`${API_BASE_URL}/wiki/generate`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(body),
  });

  if (!response.ok) {
    throw new Error(`Failed to generate wiki: ${response.status} ${response.statusText}`);
  }
  return response.json();
}

/**
 * Get social graph statistics
 */
export async function fetchStats(): Promise<Stats> {
  const response = await fetch(`${API_BASE_URL}/stats`);
  if (!response.ok) {
    throw new Error(`Failed to fetch stats: ${response.status} ${response.statusText}`);
  }
  return response.json();
}

/**
 * Upload and ingest a single text file
 */
export async function ingestFile(
  file: File,
  sourceType?: string
): Promise<TextIngestionResponse> {
  const formData = new FormData();
  formData.append('file', file);

  const url = new URL(`${API_BASE_URL}/ingest/file`);
  if (sourceType) {
    url.searchParams.append('source_type', sourceType);
  }

  const response = await fetch(url.toString(), {
    method: 'POST',
    body: formData,
  });

  if (!response.ok) {
    throw new Error(`Failed to ingest file: ${response.status} ${response.statusText}`);
  }
  return response.json();
}

/**
 * Upload and ingest multiple text files in batch
 */
export async function ingestBatch(files: File[], sourceType?: string): Promise<any> {
  const formData = new FormData();
  files.forEach((file) => {
    formData.append('files', file);
  });

  const url = new URL(`${API_BASE_URL}/ingest/batch`);
  if (sourceType) {
    url.searchParams.append('source_type', sourceType);
  }

  const response = await fetch(url.toString(), {
    method: 'POST',
    body: formData,
  });

  if (!response.ok) {
    throw new Error(`Failed to ingest files: ${response.status} ${response.statusText}`);
  }
  return response.json();
}

/**
 * Load sample data from the sample_data directory
 */
export async function loadSampleData(): Promise<any> {
  const response = await fetch(`${API_BASE_URL}/sample-data/load`, {
    method: 'POST',
  });

  if (!response.ok) {
    throw new Error(`Failed to load sample data: ${response.status} ${response.statusText}`);
  }
  return response.json();
}

/**
 * Check if state file exists
 */
export async function checkStateExists(): Promise<{ exists: boolean; path: string }> {
  const response = await fetch(`${API_BASE_URL}/state/exists`);
  if (!response.ok) {
    throw new Error(`Failed to check state: ${response.status} ${response.statusText}`);
  }
  return response.json();
}

/**
 * Export current database state to JSON
 */
export async function exportState(): Promise<any> {
  const response = await fetch(`${API_BASE_URL}/state/export`, {
    method: 'POST',
  });

  if (!response.ok) {
    throw new Error(`Failed to export state: ${response.status} ${response.statusText}`);
  }
  return response.json();
}

/**
 * Import database state from JSON
 */
export async function importState(clearExisting: boolean = false): Promise<any> {
  const url = new URL(`${API_BASE_URL}/state/import`);
  if (clearExisting) {
    url.searchParams.append('clear_existing', 'true');
  }

  const response = await fetch(url.toString(), {
    method: 'POST',
  });

  if (!response.ok) {
    throw new Error(`Failed to import state: ${response.status} ${response.statusText}`);
  }
  return response.json();
}

/**
 * Graph query types
 */
export interface GraphQueryRequest {
  query: string;
  include_context?: boolean;
}

export interface GraphQueryResponse {
  query: string;
  response: string;
  context_used?: any;
}

/**
 * Query the social graph using natural language
 */
export async function queryGraph(request: GraphQueryRequest): Promise<GraphQueryResponse> {
  const response = await fetch(`${API_BASE_URL}/query`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(request),
  });

  if (!response.ok) {
    throw new Error(`Failed to query graph: ${response.status} ${response.statusText}`);
  }
  return response.json();
}
