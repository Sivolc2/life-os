import { useState } from 'react';
import { ingestText, type TextIngestionResponse } from '../services/api';

export function TextIngestion() {
  const [text, setText] = useState('');
  const [sourceType, setSourceType] = useState('note');
  const [isLoading, setIsLoading] = useState(false);
  const [result, setResult] = useState<TextIngestionResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    if (!text.trim()) {
      setError('Please enter some text');
      return;
    }

    setIsLoading(true);
    setError(null);
    setResult(null);

    try {
      const response = await ingestText({
        text,
        source_type: sourceType,
        source_id: `manual-${Date.now()}`,
        interaction_date: new Date().toISOString(),
      });

      setResult(response);
      setText(''); // Clear textarea on success
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to ingest text');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="ingest-container">
      <div className="ingest-header">
        <h2 className="ingest-title">◈ DATA INGESTION PROTOCOL</h2>
        <p className="ingest-subtitle">
          ▸ FEED TEXT DATA TO EXTRACT NEURAL NETWORK NODES ◂
        </p>
      </div>

      <form onSubmit={handleSubmit} className="ingest-form">
        <div className="form-group">
          <label htmlFor="source-type" className="form-label">
            ◉ SOURCE TYPE
          </label>
          <select
            id="source-type"
            value={sourceType}
            onChange={(e) => setSourceType(e.target.value)}
            className="form-select"
          >
            <option value="note">NOTE</option>
            <option value="transcript">TRANSCRIPT</option>
            <option value="message">MESSAGE</option>
            <option value="email">EMAIL</option>
            <option value="meeting">MEETING</option>
          </select>
        </div>

        <div className="form-group">
          <label htmlFor="text-input" className="form-label">
            ◉ TEXT CONTENT
          </label>
          <textarea
            id="text-input"
            value={text}
            onChange={(e) => setText(e.target.value)}
            placeholder="▸ PASTE DATA HERE... e.g., 'Had a meeting with John Smith from TechCorp. He mentioned...'"
            rows={10}
            className="form-textarea"
          />
        </div>

        <button
          type="submit"
          disabled={isLoading || !text.trim()}
          className="ingest-button-primary"
        >
          {isLoading ? '⚡ PROCESSING DATA...' : '⚡ INITIATE INGESTION'}
        </button>
      </form>

      {error && (
        <div className="alert-error">
          <div className="alert-icon">✗</div>
          <p className="alert-message">{error}</p>
        </div>
      )}

      {result && (
        <div className="alert-success">
          <div className="alert-header">
            <div className="alert-icon">✓</div>
            <h3 className="alert-title">INGESTION COMPLETE</h3>
          </div>
          <div className="result-stats">
            <div className="stat-item">
              <span className="stat-label">ENTITIES FOUND</span>
              <span className="stat-value">{result.entities_found}</span>
            </div>
            <div className="stat-item">
              <span className="stat-label">NODES CREATED</span>
              <span className="stat-value">{result.people_created}</span>
            </div>
            <div className="stat-item">
              <span className="stat-label">NODES UPDATED</span>
              <span className="stat-value">{result.people_updated}</span>
            </div>
            <div className="stat-item">
              <span className="stat-label">CONNECTIONS LOGGED</span>
              <span className="stat-value">{result.interactions_created}</span>
            </div>
          </div>

          {result.extracted_entities.length > 0 && (
            <div className="extracted-entities">
              <p className="entities-title">▸ EXTRACTED NETWORK NODES:</p>
              <div className="entity-list">
                {result.extracted_entities.map((entity, index) => (
                  <div key={index} className="entity-item">
                    <div className="entity-header">
                      <span className="entity-name">{entity.name}</span>
                      {entity.confidence && (
                        <span className="entity-confidence">
                          {Math.round(entity.confidence * 100)}% CONFIDENCE
                        </span>
                      )}
                    </div>
                    <p className="entity-context">
                      "{entity.context.substring(0, 150)}..."
                    </p>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
