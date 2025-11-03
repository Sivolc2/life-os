import { useState } from 'react';
import { TextIngestion } from '../components/TextIngestion';
import { FileUpload } from '../components/FileUpload';
import { Link, useNavigate } from 'react-router-dom';
import { loadSampleData } from '../services/api';

export default function IngestPage() {
  const [activeTab, setActiveTab] = useState<'text' | 'file'>('text');
  const [isLoadingSample, setIsLoadingSample] = useState(false);
  const [sampleDataResult, setSampleDataResult] = useState<any>(null);
  const [sampleDataError, setSampleDataError] = useState<string | null>(null);
  const navigate = useNavigate();

  const handleComplete = () => {
    // Refresh or navigate after successful ingestion
    setTimeout(() => {
      navigate('/');
    }, 2000);
  };

  const handleLoadSampleData = async () => {
    setIsLoadingSample(true);
    setSampleDataError(null);
    setSampleDataResult(null);

    try {
      const result = await loadSampleData();
      setSampleDataResult(result);

      // Navigate to home after successful load
      setTimeout(() => {
        navigate('/');
      }, 3000);
    } catch (err) {
      setSampleDataError(err instanceof Error ? err.message : 'Failed to load sample data');
    } finally {
      setIsLoadingSample(false);
    }
  };

  return (
    <div className="ingest-page-container">
      <div className="ingest-page-header">
        <Link to="/" className="hypertech-back-link">
          ← BACK TO NEURAL NETWORK
        </Link>
      </div>

      <div className="page-hero">
        <h1 className="page-title">⚡ DATA INGESTION SYSTEM</h1>
        <p className="page-subtitle">
          ▸ IMPORT RAW DATA TO EXPAND YOUR NEURAL NETWORK GRAPH ◂
        </p>
      </div>

      {/* Tab Navigation */}
      <div className="tab-navigation">
        <button
          onClick={() => setActiveTab('text')}
          className={`tab-button ${activeTab === 'text' ? 'tab-active' : ''}`}
        >
          <span className="tab-icon">◈</span>
          PASTE TEXT
        </button>
        <button
          onClick={() => setActiveTab('file')}
          className={`tab-button ${activeTab === 'file' ? 'tab-active' : ''}`}
        >
          <span className="tab-icon">◉</span>
          UPLOAD FILES
        </button>
      </div>

      {/* Tab Content */}
      <div className="tab-content">
        {activeTab === 'text' ? <TextIngestion /> : <FileUpload onComplete={handleComplete} />}
      </div>

      {/* Sample Data Section */}
      <div className="sample-data-section" style={{ margin: '2rem 0', padding: '1.5rem', background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)', borderRadius: '8px', border: '2px solid #00ff88' }}>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '1rem' }}>
          <div>
            <h3 style={{ color: '#00ff88', fontSize: '1.5rem', fontWeight: 'bold', marginBottom: '0.5rem' }}>
              ⚡ QUICK START: LOAD SAMPLE DATA
            </h3>
            <p style={{ color: '#ffffff', fontSize: '0.9rem' }}>
              ▸ Pre-loaded conversations and profiles ready to explore ◂
            </p>
          </div>
        </div>

        <button
          onClick={handleLoadSampleData}
          disabled={isLoadingSample}
          style={{
            width: '100%',
            padding: '1rem',
            background: isLoadingSample ? '#555' : '#00ff88',
            color: '#000',
            border: 'none',
            borderRadius: '4px',
            fontSize: '1rem',
            fontWeight: 'bold',
            cursor: isLoadingSample ? 'not-allowed' : 'pointer',
            transition: 'all 0.3s ease',
            textTransform: 'uppercase',
            letterSpacing: '1px'
          }}
          onMouseEnter={(e) => {
            if (!isLoadingSample) {
              e.currentTarget.style.background = '#00dd77';
              e.currentTarget.style.transform = 'scale(1.02)';
            }
          }}
          onMouseLeave={(e) => {
            if (!isLoadingSample) {
              e.currentTarget.style.background = '#00ff88';
              e.currentTarget.style.transform = 'scale(1)';
            }
          }}
        >
          {isLoadingSample ? '◈ LOADING SAMPLE DATA...' : '◈ LOAD SAMPLE DATA NOW'}
        </button>

        {sampleDataError && (
          <div style={{ marginTop: '1rem', padding: '1rem', background: '#ff4444', borderRadius: '4px', color: '#fff' }}>
            <strong>ERROR:</strong> {sampleDataError}
          </div>
        )}

        {sampleDataResult && (
          <div style={{ marginTop: '1rem', padding: '1rem', background: '#00ff88', borderRadius: '4px', color: '#000' }}>
            <h4 style={{ fontWeight: 'bold', marginBottom: '0.5rem' }}>✓ SAMPLE DATA LOADED</h4>
            <div style={{ fontSize: '0.9rem' }}>
              <p>• Files Processed: {sampleDataResult.files_processed}</p>
              <p>• People Created: {sampleDataResult.ingestion_result?.total_people_created || 0}</p>
              <p>• Interactions Recorded: {sampleDataResult.ingestion_result?.total_interactions_created || 0}</p>
              <p>• State Saved: {sampleDataResult.state_exported_to}</p>
            </div>
            <p style={{ marginTop: '0.5rem', fontSize: '0.85rem' }}>
              → Redirecting to home page...
            </p>
          </div>
        )}
      </div>

      <div className="info-panel">
        <div className="panel-header">
          <span className="panel-icon">▸</span>
          <h3 className="panel-title">SYSTEM PROTOCOL</h3>
        </div>
        <ul className="protocol-list">
          <li>◈ Paste any text that mentions people you know</li>
          <li>◈ The system automatically extracts names and context</li>
          <li>◈ People are created or updated in your network graph</li>
          <li>◈ Interactions are recorded with timestamps</li>
          <li>◈ Profiles can be enriched with AI for deeper insights</li>
        </ul>
      </div>

      <div className="example-panel">
        <div className="panel-header">
          <span className="panel-icon">◉</span>
          <h3 className="panel-title">EXAMPLE DATA INPUT</h3>
        </div>
        <div className="example-content">
          <p>
            "Had a great meeting with Alice Johnson today. She's the VP of Engineering at TechCorp
            and mentioned her colleague Bob Smith, the lead data scientist. Alice is passionate
            about AI and wants to collaborate on our project. Her email is alice@techcorp.com"
          </p>
        </div>
        <p className="example-result">
          ▸ OUTPUT: Extract <span className="highlight">Alice Johnson</span> and <span className="highlight">Bob Smith</span> with full context
        </p>
      </div>
    </div>
  );
}
