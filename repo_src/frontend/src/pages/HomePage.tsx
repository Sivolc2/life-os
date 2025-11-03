/**
 * HomePage - Landing page showing the person list and stats
 */

import { useState, useEffect } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import PersonList from '../components/PersonList';
import { GraphQuerySidebar } from '../components/GraphQuerySidebar';
import { fetchStats, loadSampleData, exportState, generateWiki, type Stats } from '../services/api';

export default function HomePage() {
  const navigate = useNavigate();
  const [stats, setStats] = useState<Stats | null>(null);
  const [loadingState, setLoadingState] = useState<'idle' | 'loading' | 'success' | 'error'>('idle');
  const [message, setMessage] = useState<string>('');
  const [exportingState, setExportingState] = useState(false);
  const [generatingWiki, setGeneratingWiki] = useState(false);

  useEffect(() => {
    const loadStats = async () => {
      try {
        const data = await fetchStats();
        setStats(data);
      } catch (err) {
        console.error('Error loading stats:', err);
      }
    };

    loadStats();
  }, []);

  const handleLoadSampleData = async () => {
    try {
      setLoadingState('loading');
      setMessage('');
      const result = await loadSampleData();
      setLoadingState('success');
      setMessage(`✅ Successfully loaded ${result.files_processed} sample files!`);

      // Reload stats after loading sample data
      const newStats = await fetchStats();
      setStats(newStats);

      // Clear success message after 5 seconds
      setTimeout(() => {
        setLoadingState('idle');
        setMessage('');
      }, 5000);
    } catch (err) {
      setLoadingState('error');
      setMessage(`❌ Failed to load sample data: ${err instanceof Error ? err.message : 'Unknown error'}`);

      // Clear error message after 5 seconds
      setTimeout(() => {
        setLoadingState('idle');
        setMessage('');
      }, 5000);
    }
  };

  const handleExportState = async () => {
    try {
      setExportingState(true);
      setMessage('');
      const result = await exportState();
      setMessage(`✅ State exported successfully to ${result.file_path}`);

      // Clear success message after 5 seconds
      setTimeout(() => {
        setMessage('');
      }, 5000);
    } catch (err) {
      setMessage(`❌ Failed to export state: ${err instanceof Error ? err.message : 'Unknown error'}`);
      setTimeout(() => {
        setMessage('');
      }, 5000);
    } finally {
      setExportingState(false);
    }
  };

  const handleGenerateWiki = async () => {
    try {
      setGeneratingWiki(true);
      setMessage('');
      const result = await generateWiki();
      setMessage(`✅ Wiki generated successfully! ${result.files_generated} files created at ${result.output_path}`);

      // Clear success message after 5 seconds
      setTimeout(() => {
        setMessage('');
      }, 5000);
    } catch (err) {
      setMessage(`❌ Failed to generate wiki: ${err instanceof Error ? err.message : 'Unknown error'}`);
      setTimeout(() => {
        setMessage('');
      }, 5000);
    } finally {
      setGeneratingWiki(false);
    }
  };

  return (
    <div className="home-page-layout">
      {/* Header with Actions */}
      <div className="mb-6 flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold mb-2">LifeOS Social Graph</h1>
          <p className="text-gray-600">Your personal network at a glance</p>
        </div>
        <div className="flex gap-3 flex-wrap">
          <button
            onClick={handleLoadSampleData}
            disabled={loadingState === 'loading'}
            className={`px-6 py-3 rounded-lg transition-colors ${
              loadingState === 'loading'
                ? 'bg-gray-400 cursor-not-allowed'
                : 'bg-purple-600 text-white hover:bg-purple-700'
            }`}
          >
            {loadingState === 'loading' ? '⏳ Loading...' : '🎲 Load Sample Data'}
          </button>
          <button
            onClick={handleExportState}
            disabled={exportingState}
            className={`px-6 py-3 rounded-lg transition-colors ${
              exportingState
                ? 'bg-gray-400 cursor-not-allowed'
                : 'bg-green-600 text-white hover:bg-green-700'
            }`}
          >
            {exportingState ? '⏳ Exporting...' : '💾 Save State'}
          </button>
          <button
            onClick={handleGenerateWiki}
            disabled={generatingWiki}
            className={`px-6 py-3 rounded-lg transition-colors ${
              generatingWiki
                ? 'bg-gray-400 cursor-not-allowed'
                : 'bg-indigo-600 text-white hover:bg-indigo-700'
            }`}
          >
            {generatingWiki ? '⏳ Generating...' : '📖 Generate Wiki'}
          </button>
          <button
            onClick={() => navigate('/ingest')}
            className="px-6 py-3 rounded-lg transition-colors"
          >
            📥 Ingest Text
          </button>
        </div>
      </div>

      {/* Status Message */}
      {message && (
        <div
          className={`mb-6 p-4 rounded-lg ${
            loadingState === 'success'
              ? 'bg-green-100 border border-green-400 text-green-700'
              : 'bg-red-100 border border-red-400 text-red-700'
          }`}
        >
          {message}
        </div>
      )}

      {/* Stats */}
      {stats && (
        <div className="mb-6 grid grid-cols-1 md:grid-cols-4 gap-4">
          <div className="bg-white rounded-lg shadow p-4">
            <div className="text-3xl font-bold text-blue-600">{stats.total_people}</div>
            <div className="text-sm text-gray-600">People</div>
          </div>
          <div className="bg-white rounded-lg shadow p-4">
            <div className="text-3xl font-bold text-green-600">{stats.total_interactions}</div>
            <div className="text-sm text-gray-600">Interactions</div>
          </div>
          <div className="bg-white rounded-lg shadow p-4">
            <div className="text-3xl font-bold text-purple-600">{stats.total_relationships}</div>
            <div className="text-sm text-gray-600">Relationships</div>
          </div>
          <div className="bg-white rounded-lg shadow p-4">
            <div className="text-3xl font-bold text-orange-600">
              {stats.avg_interactions_per_person.toFixed(1)}
            </div>
            <div className="text-sm text-gray-600">Avg Interactions</div>
          </div>
        </div>
      )}

      {/* Main Content with Sidebar */}
      <div className="home-content-grid">
        <div className="main-content-area">
          {/* Person List */}
          <PersonList />
        </div>

        {/* Graph Query Sidebar */}
        <aside className="query-sidebar-container">
          <GraphQuerySidebar />
        </aside>
      </div>
    </div>
  );
}
