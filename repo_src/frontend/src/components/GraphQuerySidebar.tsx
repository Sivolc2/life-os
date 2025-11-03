import { useState, useRef, useEffect } from 'react';
import { queryGraph, type GraphQueryResponse } from '../services/api';

interface Message {
  id: string;
  type: 'user' | 'assistant';
  content: string;
  timestamp: Date;
}

const SUGGESTED_QUERIES = [
  "Who are the people I interact with most?",
  "Show me patterns in my network",
  "Who should I reach out to?",
  "Summarize my recent interactions"
];

export function GraphQuerySidebar() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim() || isLoading) return;

    const userMessage: Message = {
      id: Date.now().toString(),
      type: 'user',
      content: input,
      timestamp: new Date()
    };

    setMessages(prev => [...prev, userMessage]);
    setInput('');
    setIsLoading(true);
    setError(null);

    try {
      const response = await queryGraph({ query: input, include_context: false });

      const assistantMessage: Message = {
        id: (Date.now() + 1).toString(),
        type: 'assistant',
        content: response.response,
        timestamp: new Date()
      };

      setMessages(prev => [...prev, assistantMessage]);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to query graph');
    } finally {
      setIsLoading(false);
    }
  };

  const handleSuggestedQuery = (query: string) => {
    setInput(query);
  };

  return (
    <div className="graph-query-sidebar">
      <div className="sidebar-header">
        <h3 className="sidebar-title">
          <span className="sidebar-icon">⚡</span>
          NEURAL QUERY
        </h3>
        <p className="sidebar-subtitle">Ask about your network</p>
      </div>

      <div className="messages-container">
        {messages.length === 0 && (
          <div className="welcome-state">
            <div className="welcome-icon">◈</div>
            <p className="welcome-text">
              Query your social graph with natural language
            </p>
            <div className="suggested-queries">
              <p className="suggested-label">▸ TRY ASKING:</p>
              {SUGGESTED_QUERIES.map((query, idx) => (
                <button
                  key={idx}
                  onClick={() => handleSuggestedQuery(query)}
                  className="suggested-query-button"
                >
                  {query}
                </button>
              ))}
            </div>
          </div>
        )}

        {messages.map((message) => (
          <div key={message.id} className={`message message-${message.type}`}>
            <div className="message-icon">
              {message.type === 'user' ? '▸' : '◈'}
            </div>
            <div className="message-content">
              <p className="message-text">{message.content}</p>
            </div>
          </div>
        ))}

        {isLoading && (
          <div className="message message-assistant">
            <div className="message-icon">◈</div>
            <div className="message-content">
              <div className="loading-indicator">
                <span className="loading-dot"></span>
                <span className="loading-dot"></span>
                <span className="loading-dot"></span>
              </div>
            </div>
          </div>
        )}

        {error && (
          <div className="message-error">
            <span className="error-icon">✗</span>
            <span className="error-text">{error}</span>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      <form onSubmit={handleSubmit} className="query-input-form">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="▸ Ask about your network..."
          className="query-input"
          disabled={isLoading}
        />
        <button
          type="submit"
          disabled={isLoading || !input.trim()}
          className="query-submit-button"
        >
          ⚡
        </button>
      </form>
    </div>
  );
}
