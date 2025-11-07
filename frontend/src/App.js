import React, { useState } from 'react';
import axios from 'axios';
import './App.css';

const API_URL = process.env.REACT_APP_BACKEND_URL || 'http://localhost:8000';

function App() {
  const [activeTab, setActiveTab] = useState('search'); // 'search' or 'ingest'
  
  const [formData, setFormData] = useState({
    summary: '',
    text: '',
    acceptanceCriteria: '',
    projectName: '',
    priority: 'P1'
  });
  
  const [searchConfig, setSearchConfig] = useState({
    vectorWeight: 0.6,
    bm25Weight: 0.4,
    topK: 10
  });
  
  // Ingest form state
  const [ingestData, setIngestData] = useState({
    summary: '',
    text: '',
    acceptanceCriteria: '',
    projectName: '',
    priority: 'P1',
    storyId: '',
    parentSummary: '',
    statusCategory: '',
    risk: ''
  });
  
  const [bulkIngestText, setBulkIngestText] = useState('');
  const [ingestMode, setIngestMode] = useState('single'); // 'single' or 'bulk'
  
  const [results, setResults] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [ingestSuccess, setIngestSuccess] = useState(null);
  const [healthStatus, setHealthStatus] = useState(null);

  // Check health status on mount
  React.useEffect(() => {
    checkHealth();
  }, []);

  const checkHealth = async () => {
    try {
      const response = await axios.get(`${API_URL}/health`);
      setHealthStatus(response.data);
    } catch (err) {
      console.error('Health check failed:', err);
      setHealthStatus({ status: 'unhealthy' });
    }
  };

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
  };

  const handleIngestInputChange = (e) => {
    const { name, value } = e.target;
    setIngestData(prev => ({
      ...prev,
      [name]: value
    }));
  };

  const handleWeightChange = (type, value) => {
    const numValue = parseFloat(value);
    if (type === 'vector') {
      setSearchConfig(prev => ({
        ...prev,
        vectorWeight: numValue,
        bm25Weight: parseFloat((1 - numValue).toFixed(2))
      }));
    } else if (type === 'topK') {
      setSearchConfig(prev => ({
        ...prev,
        topK: parseInt(value)
      }));
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    setResults(null);

    try {
      const payload = {
        user_story: {
          summary: formData.summary,
          text: formData.text,
          acceptanceCriteria: formData.acceptanceCriteria,
          projectName: formData.projectName,
          priority: formData.priority
        },
        top_k: searchConfig.topK,
        vector_weight: searchConfig.vectorWeight,
        bm25_weight: searchConfig.bm25Weight
      };

      const response = await axios.post(`${API_URL}/api/retrieve`, payload);
      setResults(response.data);
    } catch (err) {
      const errorDetail = err.response?.data?.detail;
      if (Array.isArray(errorDetail)) {
        // Pydantic validation errors
        const errorMessages = errorDetail.map(e => `${e.loc.join('.')}: ${e.msg}`).join(', ');
        setError(errorMessages);
      } else {
        setError(errorDetail || err.message || 'An error occurred');
      }
      console.error('Retrieval error:', err);
    } finally {
      setLoading(false);
    }
  };

  const clearForm = () => {
    setFormData({
      summary: '',
      text: '',
      acceptanceCriteria: '',
      projectName: '',
      priority: 'P1'
    });
    setResults(null);
    setError(null);
  };

  const handleIngestSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    setIngestSuccess(null);

    try {
      let stories = [];
      
      if (ingestMode === 'single') {
        stories = [{
          summary: ingestData.summary,
          text: ingestData.text,
          acceptanceCriteria: ingestData.acceptanceCriteria,
          projectName: ingestData.projectName,
          priority: ingestData.priority,
          storyId: ingestData.storyId || undefined,
          parentSummary: ingestData.parentSummary || undefined,
          statusCategory: ingestData.statusCategory || undefined,
          risk: ingestData.risk || undefined
        }];
      } else {
        // Parse bulk JSON
        stories = JSON.parse(bulkIngestText);
        if (!Array.isArray(stories)) {
          throw new Error('Bulk data must be a JSON array');
        }
      }

      const response = await axios.post(`${API_URL}/api/ingest`, stories);
      setIngestSuccess(`Successfully ingested ${response.data.ingested_count} user stories!`);
      
      // Clear form on success
      if (ingestMode === 'single') {
        setIngestData({
          summary: '',
          text: '',
          acceptanceCriteria: '',
          projectName: '',
          priority: 'P1',
          storyId: '',
          parentSummary: '',
          statusCategory: '',
          risk: ''
        });
      } else {
        setBulkIngestText('');
      }
      
      // Refresh health status to update count
      checkHealth();
    } catch (err) {
      const errorDetail = err.response?.data?.detail;
      setError(errorDetail || err.message || 'An error occurred during ingestion');
      console.error('Ingestion error:', err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="App">
      <header className="App-header">
        <h1>🔍 RAG User Stories Finder</h1>
        <p>Find relevant and impacted user stories using hybrid search</p>
        {healthStatus && (
          <div className={`health-status ${healthStatus.status}`}>
            Status: {healthStatus.status} | Stories in DB: {healthStatus.total_stories || 0}
          </div>
        )}
      </header>

      <div className="tabs">
        <button 
          className={`tab ${activeTab === 'search' ? 'active' : ''}`}
          onClick={() => setActiveTab('search')}
        >
          🔍 Search Stories
        </button>
        <button 
          className={`tab ${activeTab === 'ingest' ? 'active' : ''}`}
          onClick={() => setActiveTab('ingest')}
        >
          📥 Ingest Stories
        </button>
      </div>

      <div className="container">
        {activeTab === 'search' && (
          <>
            <div className="form-section">
              <h2>Enter Your User Story</h2>
          <form onSubmit={handleSubmit}>
            <div className="form-group">
              <label>Summary/Title *</label>
              <input
                type="text"
                name="summary"
                value={formData.summary}
                onChange={handleInputChange}
                required
                placeholder="e.g., Doctor Activities, Patient Registration"
              />
            </div>

            <div className="form-group">
              <label>Description</label>
              <textarea
                name="text"
                value={formData.text}
                onChange={handleInputChange}
                rows="4"
                placeholder="Detailed description of the user story (optional)"
              />
            </div>

            <div className="form-group">
              <label>Project Name</label>
              <input
                type="text"
                name="projectName"
                value={formData.projectName}
                onChange={handleInputChange}
                placeholder="e.g., Healthcare Portal, Patient Management"
              />
            </div>

            <div className="form-group">
              <label>Priority</label>
              <select
                name="priority"
                value={formData.priority}
                onChange={handleInputChange}
              >
                <option value="P0">P0 - Critical</option>
                <option value="P1">P1 - High</option>
                <option value="P2">P2 - Medium</option>
                <option value="P3">P3 - Low</option>
              </select>
            </div>

            <div className="form-group">
              <label>Acceptance Criteria</label>
              <textarea
                name="acceptanceCriteria"
                value={formData.acceptanceCriteria}
                onChange={handleInputChange}
                rows="3"
                placeholder="Enter acceptance criteria (optional)"
              />
            </div>

            <div className="search-config-section">
              <h3>🎚️ Search Configuration</h3>
              
              <div className="form-group">
                <label>
                  Vector Search Weight: {(searchConfig.vectorWeight * 100).toFixed(0)}%
                  <span className="weight-info"> (Semantic similarity)</span>
                </label>
                <input
                  type="range"
                  min="0"
                  max="1"
                  step="0.1"
                  value={searchConfig.vectorWeight}
                  onChange={(e) => handleWeightChange('vector', e.target.value)}
                  className="slider"
                />
              </div>

              <div className="form-group">
                <label>
                  BM25 Keyword Weight: {(searchConfig.bm25Weight * 100).toFixed(0)}%
                  <span className="weight-info"> (Keyword matching)</span>
                </label>
                <div className="weight-display">
                  <span className="weight-bar" style={{width: `${searchConfig.bm25Weight * 100}%`}}></span>
                  <span className="weight-text">{(searchConfig.bm25Weight * 100).toFixed(0)}%</span>
                </div>
              </div>

              <div className="form-group">
                <label>Number of Results: {searchConfig.topK}</label>
                <input
                  type="range"
                  min="5"
                  max="20"
                  step="1"
                  value={searchConfig.topK}
                  onChange={(e) => handleWeightChange('topK', e.target.value)}
                  className="slider"
                />
              </div>
            </div>

            <div className="form-actions">
              <button type="submit" disabled={loading} className="btn-primary">
                {loading ? 'Searching...' : 'Find Similar Stories'}
              </button>
              <button type="button" onClick={clearForm} className="btn-secondary">
                Clear
              </button>
            </div>
          </form>

          {error && (
            <div className="error-message">
              <strong>Error:</strong> {error}
            </div>
          )}
        </div>

        {results && (
          <div className="results-section">
            <h2>📊 Search Results</h2>
            <p className="results-summary">
              Found {results.total_found} relevant user stories
            </p>

            <div className="results-list">
              {results.results.map((result) => (
                <div key={result.story.id} className="result-card">
                  <div className="result-header">
                    <span className="rank">#{result.rank}</span>
                    <h3>{result.story.summary}</h3>
                    {result.story.priority && (
                      <span className={`priority priority-${result.story.priority.toLowerCase()}`}>
                        {result.story.priority}
                      </span>
                    )}
                  </div>

                  <div className="result-meta">
                    {result.story.storyId && <span className="story-id">{result.story.storyId}</span>}
                    {result.story.projectName && <span className="epic">{result.story.projectName}</span>}
                    {result.story.statusCategory && <span className="status">{result.story.statusCategory}</span>}
                  </div>

                  {result.story.text && <p className="description">{result.story.text}</p>}

                  {result.story.acceptanceCriteria && (
                    <div className="acceptance-criteria">
                      <strong>Acceptance Criteria:</strong>
                      <p>{result.story.acceptanceCriteria}</p>
                    </div>
                  )}

                  <div className="scores">
                    <div className="score-item">
                      <span className="score-label">Vector Score:</span>
                      <span className="score-value">{result.vector_score.toFixed(4)}</span>
                    </div>
                    <div className="score-item">
                      <span className="score-label">BM25 Score:</span>
                      <span className="score-value">{result.bm25_score.toFixed(4)}</span>
                    </div>
                    <div className="score-item highlight">
                      <span className="score-label">Combined Score:</span>
                      <span className="score-value">{result.combined_score.toFixed(4)}</span>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}
          </>
        )}

        {activeTab === 'ingest' && (
          <div className="form-section">
            <h2>📥 Ingest User Stories</h2>
            
            <div className="ingest-mode-selector">
              <button 
                className={`mode-btn ${ingestMode === 'single' ? 'active' : ''}`}
                onClick={() => setIngestMode('single')}
              >
                Single Story
              </button>
              <button 
                className={`mode-btn ${ingestMode === 'bulk' ? 'active' : ''}`}
                onClick={() => setIngestMode('bulk')}
              >
                Bulk Upload (JSON)
              </button>
            </div>

            <form onSubmit={handleIngestSubmit}>
              {ingestMode === 'single' ? (
                <>
                  <div className="form-group">
                    <label>Summary/Title *</label>
                    <input
                      type="text"
                      name="summary"
                      value={ingestData.summary}
                      onChange={handleIngestInputChange}
                      required
                      placeholder="e.g., Doctor Activities, Patient Registration"
                    />
                  </div>

                  <div className="form-group">
                    <label>Description</label>
                    <textarea
                      name="text"
                      value={ingestData.text}
                      onChange={handleIngestInputChange}
                      rows="4"
                      placeholder="Detailed description of the user story"
                    />
                  </div>

                  <div className="form-row">
                    <div className="form-group">
                      <label>Story ID</label>
                      <input
                        type="text"
                        name="storyId"
                        value={ingestData.storyId}
                        onChange={handleIngestInputChange}
                        placeholder="e.g., US-1234"
                      />
                    </div>

                    <div className="form-group">
                      <label>Project Name</label>
                      <input
                        type="text"
                        name="projectName"
                        value={ingestData.projectName}
                        onChange={handleIngestInputChange}
                        placeholder="e.g., Healthcare Portal"
                      />
                    </div>
                  </div>

                  <div className="form-row">
                    <div className="form-group">
                      <label>Priority</label>
                      <select
                        name="priority"
                        value={ingestData.priority}
                        onChange={handleIngestInputChange}
                      >
                        <option value="P0">P0 - Critical</option>
                        <option value="P1">P1 - High</option>
                        <option value="P2">P2 - Medium</option>
                        <option value="P3">P3 - Low</option>
                      </select>
                    </div>

                    <div className="form-group">
                      <label>Status</label>
                      <input
                        type="text"
                        name="statusCategory"
                        value={ingestData.statusCategory}
                        onChange={handleIngestInputChange}
                        placeholder="e.g., In Progress, Done"
                      />
                    </div>
                  </div>

                  <div className="form-group">
                    <label>Parent Summary</label>
                    <input
                      type="text"
                      name="parentSummary"
                      value={ingestData.parentSummary}
                      onChange={handleIngestInputChange}
                      placeholder="Parent epic or feature"
                    />
                  </div>

                  <div className="form-group">
                    <label>Risk Level</label>
                    <input
                      type="text"
                      name="risk"
                      value={ingestData.risk}
                      onChange={handleIngestInputChange}
                      placeholder="e.g., High, Medium, Low"
                    />
                  </div>

                  <div className="form-group">
                    <label>Acceptance Criteria</label>
                    <textarea
                      name="acceptanceCriteria"
                      value={ingestData.acceptanceCriteria}
                      onChange={handleIngestInputChange}
                      rows="3"
                      placeholder="Enter acceptance criteria"
                    />
                  </div>
                </>
              ) : (
                <div className="form-group">
                  <label>Bulk JSON Data *</label>
                  <textarea
                    value={bulkIngestText}
                    onChange={(e) => setBulkIngestText(e.target.value)}
                    rows="15"
                    required
                    placeholder={`Enter JSON array of user stories, e.g.:
[
  {
    "summary": "Patient Registration",
    "text": "As a receptionist, I want to register new patients...",
    "projectName": "Healthcare Portal",
    "priority": "P1",
    "acceptanceCriteria": "Patient can be registered with basic info"
  },
  {
    "summary": "Doctor Appointment Booking",
    "text": "As a patient, I want to book appointments...",
    "projectName": "Healthcare Portal",
    "priority": "P2"
  }
]`}
                    className="bulk-textarea"
                  />
                  <p className="help-text">
                    💡 Paste an array of JSON objects. Required field: <code>summary</code>. 
                    Optional fields: <code>text</code>, <code>projectName</code>, <code>priority</code>, 
                    <code>acceptanceCriteria</code>, <code>storyId</code>, <code>statusCategory</code>, 
                    <code>parentSummary</code>, <code>risk</code>
                  </p>
                </div>
              )}

              <div className="form-actions">
                <button type="submit" disabled={loading} className="btn-primary">
                  {loading ? 'Ingesting...' : `Ingest ${ingestMode === 'single' ? 'Story' : 'Stories'}`}
                </button>
              </div>
            </form>

            {ingestSuccess && (
              <div className="success-message">
                <strong>✓ Success:</strong> {ingestSuccess}
              </div>
            )}

            {error && (
              <div className="error-message">
                <strong>Error:</strong> {error}
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}

export default App;
