/**
 * PersonCard - Compact card view of a person for list display
 */

import { Link } from 'react-router-dom';
import type { PersonSummary } from '../types';

interface PersonCardProps {
  person: PersonSummary;
}

export default function PersonCard({ person }: PersonCardProps) {
  const formatDate = (dateString?: string) => {
    if (!dateString) return 'Never';
    const date = new Date(dateString);
    const now = new Date();
    const diffTime = Math.abs(now.getTime() - date.getTime());
    const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24));

    if (diffDays === 0) return 'Today';
    if (diffDays === 1) return 'Yesterday';
    if (diffDays < 7) return `${diffDays} days ago`;
    if (diffDays < 30) return `${Math.floor(diffDays / 7)} weeks ago`;
    if (diffDays < 365) return `${Math.floor(diffDays / 30)} months ago`;
    return `${Math.floor(diffDays / 365)} years ago`;
  };

  return (
    <Link to={`/people/${person.id}`} className="person-card">
      <div className="person-card-header">
        <div className="person-avatar">
          {person.name.charAt(0).toUpperCase()}
        </div>
        <div className="person-card-info">
          <h3 className="person-name">{person.name}</h3>
          <p className="person-relationship">
            {person.relationship_to_user || 'No relationship specified'}
          </p>
        </div>
      </div>

      <div className="person-card-details">
        {person.email && (
          <div className="person-contact">
            <span className="person-email">{person.email}</span>
          </div>
        )}

        <div className="person-card-footer">
          <span className="last-interaction">
            Last contact: {formatDate(person.last_interaction_at)}
          </span>
        </div>
      </div>
    </Link>
  );
}
