/**
 * PersonDetail - Full profile view showing all information about a person
 */

import { useState, useEffect } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import type { Person, Interaction } from '../types';
import { fetchPerson } from '../services/api';

export default function PersonDetail() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [person, setPerson] = useState<Person | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!id) return;

    const loadPerson = async () => {
      try {
        setLoading(true);
        setError(null);
        const data = await fetchPerson(id);
        setPerson(data);
      } catch (err) {
        console.error('Error loading person:', err);
        setError(err instanceof Error ? err.message : 'Failed to load person');
      } finally {
        setLoading(false);
      }
    };

    loadPerson();
  }, [id]);

  const formatDate = (dateString: string) => {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'long',
      day: 'numeric',
    });
  };

  const formatInteractionType = (type: Interaction['type']) => {
    const icons = {
      conversation: '💬',
      message: '📱',
      note: '📝',
      meeting: '🤝',
    };
    return icons[type] || '📋';
  };

  if (loading) {
    return (
      <div className="person-detail-container">
        <div className="loading-state">
          <p>Loading profile...</p>
        </div>
      </div>
    );
  }

  if (error || !person) {
    return (
      <div className="person-detail-container">
        <div className="error-state">
          <p className="error-message">{error || 'Person not found'}</p>
          <button onClick={() => navigate('/')} className="back-button">
            Back to List
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="person-detail-container">
      <div className="detail-header">
        <Link to="/" className="back-link">
          ← Back to Social Graph
        </Link>
      </div>

      <div className="person-profile">
        <div className="profile-header">
          <div className="profile-avatar-large">
            {person.name.charAt(0).toUpperCase()}
          </div>
          <div className="profile-title">
            <h1>{person.name}</h1>
            <p className="profile-relationship">{person.relationship}</p>
          </div>
        </div>

        <div className="profile-sections">
          {/* Contact Information */}
          {(person.email || person.phone || person.location) && (
            <section className="profile-section">
              <h2>Contact Information</h2>
              <div className="info-grid">
                {person.email && (
                  <div className="info-item">
                    <span className="info-label">Email:</span>
                    <a href={`mailto:${person.email}`} className="info-value">
                      {person.email}
                    </a>
                  </div>
                )}
                {person.phone && (
                  <div className="info-item">
                    <span className="info-label">Phone:</span>
                    <span className="info-value">{person.phone}</span>
                  </div>
                )}
                {person.location && (
                  <div className="info-item">
                    <span className="info-label">Location:</span>
                    <span className="info-value">{person.location}</span>
                  </div>
                )}
              </div>
            </section>
          )}

          {/* Professional Background */}
          {(person.company || person.role || person.industry) && (
            <section className="profile-section">
              <h2>Professional Background</h2>
              <div className="info-grid">
                {person.company && (
                  <div className="info-item">
                    <span className="info-label">Company:</span>
                    <span className="info-value">{person.company}</span>
                  </div>
                )}
                {person.role && (
                  <div className="info-item">
                    <span className="info-label">Role:</span>
                    <span className="info-value">{person.role}</span>
                  </div>
                )}
                {person.industry && (
                  <div className="info-item">
                    <span className="info-label">Industry:</span>
                    <span className="info-value">{person.industry}</span>
                  </div>
                )}
              </div>
            </section>
          )}

          {/* Key Information */}
          {(person.interests && person.interests.length > 0) ||
          (person.goals && person.goals.length > 0) ? (
            <section className="profile-section">
              <h2>Key Information</h2>
              {person.interests && person.interests.length > 0 && (
                <div className="info-item">
                  <span className="info-label">Interests:</span>
                  <div className="tag-list">
                    {person.interests.map((interest, idx) => (
                      <span key={idx} className="tag">
                        {interest}
                      </span>
                    ))}
                  </div>
                </div>
              )}
              {person.goals && person.goals.length > 0 && (
                <div className="info-item">
                  <span className="info-label">Goals:</span>
                  <div className="tag-list">
                    {person.goals.map((goal, idx) => (
                      <span key={idx} className="tag">
                        {goal}
                      </span>
                    ))}
                  </div>
                </div>
              )}
            </section>
          ) : null}

          {/* Notes */}
          {person.notes && (
            <section className="profile-section">
              <h2>Notes</h2>
              <p className="notes-content">{person.notes}</p>
            </section>
          )}

          {/* Recent Interactions */}
          {person.interactions && person.interactions.length > 0 && (
            <section className="profile-section">
              <h2>Recent Interactions</h2>
              <div className="interactions-list">
                {person.interactions
                  .sort((a, b) => new Date(b.date).getTime() - new Date(a.date).getTime())
                  .map((interaction) => (
                    <div key={interaction.id} className="interaction-item">
                      <div className="interaction-header">
                        <span className="interaction-icon">
                          {formatInteractionType(interaction.type)}
                        </span>
                        <span className="interaction-type">{interaction.type}</span>
                        <span className="interaction-date">{formatDate(interaction.date)}</span>
                      </div>
                      <p className="interaction-summary">{interaction.summary}</p>
                      {interaction.context && (
                        <p className="interaction-context">{interaction.context}</p>
                      )}
                      {interaction.source && (
                        <span className="interaction-source">Source: {interaction.source}</span>
                      )}
                    </div>
                  ))}
              </div>
            </section>
          )}

          {/* Metadata */}
          <section className="profile-section metadata">
            <div className="metadata-grid">
              <div className="metadata-item">
                <span className="metadata-label">Profile created:</span>
                <span className="metadata-value">{formatDate(person.createdAt)}</span>
              </div>
              <div className="metadata-item">
                <span className="metadata-label">Last updated:</span>
                <span className="metadata-value">{formatDate(person.updatedAt)}</span>
              </div>
            </div>
          </section>
        </div>
      </div>
    </div>
  );
}
