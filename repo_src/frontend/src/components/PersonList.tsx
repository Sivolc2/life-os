/**
 * PersonList - Main view for browsing and searching people in the social graph
 */

import { useState, useEffect } from 'react';
import PersonCard from './PersonCard';
import type { PersonSummary, SearchFilters } from '../types';
import { fetchPeople, searchPeople } from '../services/api';

export default function PersonList() {
  const [people, setPeople] = useState<PersonSummary[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [searchQuery, setSearchQuery] = useState('');
  const [filters, setFilters] = useState<SearchFilters>({});

  // Load people on mount
  useEffect(() => {
    loadPeople();
  }, []);

  const loadPeople = async () => {
    try {
      setLoading(true);
      setError(null);
      const data = await fetchPeople();
      setPeople(data);
    } catch (err) {
      console.error('Error loading people:', err);
      setError(err instanceof Error ? err.message : 'Failed to load people');
    } finally {
      setLoading(false);
    }
  };

  const handleSearch = async (e: React.FormEvent) => {
    e.preventDefault();

    if (!searchQuery.trim() && Object.keys(filters).length === 0) {
      loadPeople();
      return;
    }

    try {
      setLoading(true);
      setError(null);
      const data = await searchPeople({
        ...filters,
        search: searchQuery.trim() || undefined,
      });
      setPeople(data);
    } catch (err) {
      console.error('Error searching people:', err);
      setError(err instanceof Error ? err.message : 'Failed to search people');
    } finally {
      setLoading(false);
    }
  };

  const clearSearch = () => {
    setSearchQuery('');
    setFilters({});
    loadPeople();
  };

  return (
    <div className="person-list-container">
      <div className="person-list-header">
        <h1>Your Social Graph</h1>
        <p className="subtitle">
          {people.length} {people.length === 1 ? 'person' : 'people'} in your network
        </p>
      </div>

      <form onSubmit={handleSearch} className="search-form">
        <div className="search-input-group">
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder="Search by name, company, or notes..."
            className="search-input"
          />
          <button type="submit" className="search-button">
            Search
          </button>
          {(searchQuery || Object.keys(filters).length > 0) && (
            <button type="button" onClick={clearSearch} className="clear-button">
              Clear
            </button>
          )}
        </div>

        <div className="filter-group">
          <select
            value={filters.relationship_to_user || ''}
            onChange={(e) =>
              setFilters({ ...filters, relationship_to_user: e.target.value || undefined })
            }
            className="filter-select"
          >
            <option value="">All relationships</option>
            <option value="friend">Friends</option>
            <option value="colleague">Colleagues</option>
            <option value="family">Family</option>
            <option value="acquaintance">Acquaintances</option>
            <option value="mentor">Mentors</option>
            <option value="mentee">Mentees</option>
          </select>
        </div>
      </form>

      {loading ? (
        <div className="loading-state">
          <p>Loading your social graph...</p>
        </div>
      ) : error ? (
        <div className="error-state">
          <p className="error-message">{error}</p>
          <button onClick={loadPeople} className="retry-button">
            Try Again
          </button>
        </div>
      ) : people.length === 0 ? (
        <div className="empty-state">
          <h2>No people found</h2>
          <p>
            {searchQuery || Object.keys(filters).length > 0
              ? 'Try adjusting your search filters'
              : 'Your social graph is empty. People will appear here as they are discovered from your interactions.'}
          </p>
        </div>
      ) : (
        <div className="person-grid">
          {people.map((person) => (
            <PersonCard key={person.id} person={person} />
          ))}
        </div>
      )}
    </div>
  );
}
