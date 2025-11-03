/**
 * PersonDetailEnhanced - Enhanced profile view with interactions and enrichment
 */

import { useState, useEffect } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import type { Person } from '../types';
import {
  fetchPerson,
  fetchInteractions,
  enrichProfile,
  generateWiki,
  type Interaction,
} from '../services/api';

export default function PersonDetailEnhanced() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [person, setPerson] = useState<Person | null>(null);
  const [interactions, setInteractions] = useState<Interaction[]>([]);
  const [loading, setLoading] = useState(true);
  const [enriching, setEnriching] = useState(false);
  const [generatingWiki, setGeneratingWiki] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [successMessage, setSuccessMessage] = useState<string | null>(null);

  useEffect(() => {
    if (!id) return;

    const loadData = async () => {
      try {
        setLoading(true);
        setError(null);
        const [personData, interactionsData] = await Promise.all([
          fetchPerson(id),
          fetchInteractions(id),
        ]);
        setPerson(personData);
        setInteractions(interactionsData);
      } catch (err) {
        console.error('Error loading data:', err);
        setError(err instanceof Error ? err.message : 'Failed to load data');
      } finally {
        setLoading(false);
      }
    };

    loadData();
  }, [id]);

  const handleEnrichProfile = async () => {
    if (!id) return;

    setEnriching(true);
    setError(null);
    setSuccessMessage(null);

    try {
      const result = await enrichProfile(id);
      setSuccessMessage(
        `Profile enriched! Updated fields: ${result.fields_updated.join(', ')}`
      );

      // Reload person data
      const updatedPerson = await fetchPerson(id);
      setPerson(updatedPerson);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to enrich profile');
    } finally {
      setEnriching(false);
    }
  };

  const handleGenerateWiki = async () => {
    if (!id) return;

    setGeneratingWiki(true);
    setError(null);
    setSuccessMessage(null);

    try {
      const result = await generateWiki(Number(id));
      setSuccessMessage(`Wiki generated at: ${result.output_path}`);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to generate wiki');
    } finally {
      setGeneratingWiki(false);
    }
  };

  const formatDate = (dateString?: string | null) => {
    if (!dateString) return 'N/A';
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'long',
      day: 'numeric',
    });
  };

  const parseJsonField = (field?: string): string[] => {
    if (!field) return [];
    try {
      const parsed = JSON.parse(field);
      if (Array.isArray(parsed)) return parsed;
      if (typeof parsed === 'string') return [parsed];
      return [];
    } catch {
      // If it's not JSON, treat as comma-separated
      return field.split(',').map(s => s.trim()).filter(Boolean);
    }
  };

  if (loading) {
    return (
      <div className="wiki-container">
        <div className="loading-state">
          <div className="mystical-spinner"></div>
          <p>Summoning profile from the astral plane...</p>
        </div>
      </div>
    );
  }

  if (error && !person) {
    return (
      <div className="wiki-container">
        <div className="error-state">
          <p className="error-message">{error}</p>
          <button onClick={() => navigate('/')} className="back-button">
            ← Return to Social Graph
          </button>
        </div>
      </div>
    );
  }

  if (!person) return null;

  const interests = parseJsonField(person.interests);
  const goals = parseJsonField(person.goals);

  return (
    <div className="wiki-container">
      {/* Header Navigation */}
      <div className="wiki-header">
        <Link to="/" className="wiki-back-link">
          ← Back to Constellation
        </Link>
        <div className="wiki-actions">
          <button
            onClick={handleEnrichProfile}
            disabled={enriching}
            className="mystical-button"
          >
            {enriching ? '✨ Enriching...' : '✨ Enrich Profile'}
          </button>
          <button
            onClick={handleGenerateWiki}
            disabled={generatingWiki}
            className="mystical-button"
          >
            {generatingWiki ? '📜 Generating...' : '📜 Generate Wiki'}
          </button>
        </div>
      </div>

      {/* Messages */}
      {error && (
        <div className="mystical-alert error-alert">
          <p>{error}</p>
        </div>
      )}
      {successMessage && (
        <div className="mystical-alert success-alert">
          <p>{successMessage}</p>
        </div>
      )}

      {/* Main Wiki Content */}
      <div className="wiki-page">

        {/* Hero Section */}
        <div className="wiki-hero">
          <div className="wiki-avatar-container">
            <div className="wiki-avatar">
              {person.name.charAt(0).toUpperCase()}
            </div>
            <div className="avatar-glow"></div>
          </div>
          <div className="wiki-title-section">
            <h1 className="wiki-title">{person.name}</h1>
            {person.relationship_to_user && (
              <p className="wiki-subtitle">
                <span className="subtitle-icon">🌟</span>
                {person.relationship_to_user}
              </p>
            )}
          </div>
        </div>

        {/* Quick Info Bar */}
        <div className="wiki-quick-info">
          {person.email && (
            <div className="quick-info-item">
              <span className="info-icon">📧</span>
              <a href={`mailto:${person.email}`}>{person.email}</a>
            </div>
          )}
          {person.phone && (
            <div className="quick-info-item">
              <span className="info-icon">📱</span>
              <span>{person.phone}</span>
            </div>
          )}
          {person.last_interaction_at && (
            <div className="quick-info-item">
              <span className="info-icon">⏰</span>
              <span>Last seen: {formatDate(person.last_interaction_at)}</span>
            </div>
          )}
        </div>

        {/* Main Content Grid */}
        <div className="wiki-content">
          {/* Left Column */}
          <div className="wiki-main-column">

            {/* Professional Background */}
            {person.professional_background && (
              <section className="wiki-section">
                <h2 className="section-title">
                  <span className="title-icon">💼</span>
                  Professional Background
                </h2>
                <div className="section-content">
                  <p>{person.professional_background}</p>
                </div>
              </section>
            )}

            {/* Key Information */}
            {person.key_information && (
              <section className="wiki-section">
                <h2 className="section-title">
                  <span className="title-icon">🔑</span>
                  Key Information
                </h2>
                <div className="section-content">
                  <p>{person.key_information}</p>
                </div>
              </section>
            )}

            {/* Interactions */}
            {interactions.length > 0 && (
              <section className="wiki-section">
                <h2 className="section-title">
                  <span className="title-icon">💬</span>
                  Recent Interactions ({interactions.length})
                </h2>
                <div className="interactions-timeline">
                  {interactions
                    .sort((a, b) => {
                      const dateA = a.interaction_date || a.created_at;
                      const dateB = b.interaction_date || b.created_at;
                      return new Date(dateB).getTime() - new Date(dateA).getTime();
                    })
                    .map((interaction) => (
                      <div key={interaction.id} className="timeline-item">
                        <div className="timeline-marker"></div>
                        <div className="timeline-content">
                          <div className="timeline-header">
                            <span className="timeline-date">
                              {formatDate(interaction.interaction_date)}
                            </span>
                            {interaction.source_type && (
                              <span className="timeline-source">{interaction.source_type}</span>
                            )}
                          </div>
                          <p className="timeline-text">{interaction.content}</p>
                          {interaction.context && (
                            <p className="timeline-context">Context: {interaction.context}</p>
                          )}
                          {interaction.sentiment && (
                            <span className="sentiment-badge">{interaction.sentiment}</span>
                          )}
                          {interaction.topics && interaction.topics.length > 0 && (
                            <div className="topic-tags">
                              {interaction.topics.map((topic, idx) => (
                                <span key={idx} className="topic-tag">
                                  {topic}
                                </span>
                              ))}
                            </div>
                          )}
                        </div>
                      </div>
                    ))}
                </div>
              </section>
            )}
          </div>

          {/* Right Sidebar */}
          <div className="wiki-sidebar">
            {/* Interests */}
            {interests.length > 0 && (
              <section className="sidebar-section">
                <h3 className="sidebar-title">
                  <span className="title-icon">✨</span>
                  Interests
                </h3>
                <div className="tag-cloud">
                  {interests.map((interest, idx) => (
                    <span key={idx} className="mystical-tag">
                      {interest}
                    </span>
                  ))}
                </div>
              </section>
            )}

            {/* Goals */}
            {goals.length > 0 && (
              <section className="sidebar-section">
                <h3 className="sidebar-title">
                  <span className="title-icon">🎯</span>
                  Goals
                </h3>
                <div className="tag-cloud">
                  {goals.map((goal, idx) => (
                    <span key={idx} className="mystical-tag goal-tag">
                      {goal}
                    </span>
                  ))}
                </div>
              </section>
            )}

            {/* Metadata */}
            <section className="sidebar-section metadata-section">
              <h3 className="sidebar-title">
                <span className="title-icon">📊</span>
                Cosmic Record
              </h3>
              <div className="metadata-list">
                <div className="metadata-row">
                  <span className="meta-label">Soul ID</span>
                  <span className="meta-value">#{person.id}</span>
                </div>
                <div className="metadata-row">
                  <span className="meta-label">Discovered</span>
                  <span className="meta-value">{formatDate(person.created_at)}</span>
                </div>
                <div className="metadata-row">
                  <span className="meta-label">Last Updated</span>
                  <span className="meta-value">{formatDate(person.updated_at)}</span>
                </div>
                {interactions && (
                  <div className="metadata-row">
                    <span className="meta-label">Interactions</span>
                    <span className="meta-value">{interactions.length}</span>
                  </div>
                )}
              </div>
            </section>
          </div>
        </div>
      </div>
    </div>
  );
}
