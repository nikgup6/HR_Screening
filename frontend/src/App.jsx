import React, { useState, useEffect } from 'react';
import { UploadCloud, CheckCircle, AlertTriangle, Check, Settings, User as UserIcon, LayoutDashboard, FileText, ChevronRight, Plus } from 'lucide-react';

const API_BASE_URL = 'http://localhost:8000/api/v1/screen';
const API_CANDIDATES_URL = 'http://localhost:8000/api/v1/candidates';

const ScoreRing = ({ score, label, color = "var(--primary)" }) => {
  const percentage = score || 0;
  return (
    <div className="score-circle" style={{ '--percentage': `${percentage}%`, '--primary': color }}>
      <div className="score-inner">
        <span className="score-value">{percentage}</span>
        <span className="score-label">{label}</span>
      </div>
    </div>
  );
};

export default function App() {
  const [currentView, setCurrentView] = useState('dashboard'); // 'dashboard' or 'screening'
  
  // Dashboard state
  const [candidates, setCandidates] = useState([]);
  const [loadingCandidates, setLoadingCandidates] = useState(false);

  // Screening state
  const [level, setLevel] = useState('basic');
  const [formData, setFormData] = useState({
    candidate_name: '',
    email: '',
    job_description_text: ''
  });
  const [resumeFile, setResumeFile] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    if (currentView === 'dashboard') {
      fetchCandidates();
    }
  }, [currentView]);

  const fetchCandidates = async () => {
    setLoadingCandidates(true);
    try {
      const res = await fetch(API_CANDIDATES_URL);
      const data = await res.json();
      setCandidates(data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoadingCandidates(false);
    }
  };

  const handleInputChange = (e) => setFormData({ ...formData, [e.target.name]: e.target.value });
  const handleLevelChange = (e) => setLevel(e.target.value);
  const handleFileChange = (e) => {
    if (e.target.files && e.target.files.length > 0) {
      setResumeFile(e.target.files[0]);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!resumeFile) {
        setError("Please select a precise PDF Resume to upload.");
        return;
    }
    setIsLoading(true);
    setError(null);
    setResult(null);

    try {
      const dataToSubmit = new FormData();
      dataToSubmit.append('candidate_name', formData.candidate_name);
      dataToSubmit.append('email', formData.email);
      dataToSubmit.append('job_description_text', formData.job_description_text);
      dataToSubmit.append('resume_file', resumeFile);

      const response = await fetch(`${API_BASE_URL}/${level}`, { method: 'POST', body: dataToSubmit });
      
      if (!response.ok) {
        let errStr = response.statusText;
        try {
          const errData = await response.json();
          if (errData.detail) errStr = typeof errData.detail === 'string' ? errData.detail : JSON.stringify(errData.detail);
        } catch(e) {}
        throw new Error(`${errStr}`);
      }
      
      const data = await response.json();
      setResult(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setIsLoading(false);
    }
  };

  const renderDashboard = () => (
    <div className="card" style={{ animation: 'fadeIn 0.5s ease-out forwards' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '2rem' }}>
        <h2 style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', color: 'var(--text-main)' }}>
          <LayoutDashboard size={20}/> Screened Candidates Dashboard
        </h2>
        <button onClick={() => setCurrentView('screening')} className="btn" style={{ width: 'auto' }}>
          <Plus size={16}/> New Screening
        </button>
      </div>

      {loadingCandidates ? (
        <div style={{ padding: '2rem', textAlign: 'center', color: 'var(--text-muted)' }}>
          <Settings className="lucide-spin" style={{ animation: 'spin 2s linear infinite', marginBottom: '1rem' }} size={24} />
          <p>Loading candidates...</p>
        </div>
      ) : candidates.length === 0 ? (
        <div style={{ padding: '3rem', textAlign: 'center', border: '1px dashed var(--border)', borderRadius: '8px' }}>
          <FileText size={48} color="var(--border)" style={{ marginBottom: '1rem', display: 'inline-block' }} />
          <p style={{ color: 'var(--text-muted)' }}>No candidates screened yet. Start your first screening!</p>
        </div>
      ) : (
        <div style={{ overflowX: 'auto' }}>
          <table style={{ width: '100%', borderCollapse: 'collapse', textAlign: 'left' }}>
            <thead>
              <tr style={{ borderBottom: '2px solid var(--border)', color: 'var(--text-muted)' }}>
                <th style={{ padding: '1rem 0.5rem' }}>Candidate Name</th>
                <th style={{ padding: '1rem 0.5rem' }}>Level</th>
                <th style={{ padding: '1rem 0.5rem' }}>Match Score</th>
                <th style={{ padding: '1rem 0.5rem' }}>Risk Level</th>
                <th style={{ padding: '1rem 0.5rem' }}>Date Scored</th>
              </tr>
            </thead>
            <tbody>
              {candidates.map(c => (
                <tr key={c._id} style={{ borderBottom: '1px solid var(--border)' }}>
                  <td style={{ padding: '1rem 0.5rem', fontWeight: 600, color: 'var(--text-main)' }}>{c.candidate_name}</td>
                  <td style={{ padding: '1rem 0.5rem' }}>
                    <span className="tag" style={{ backgroundColor: 'var(--surface-hover)', fontSize: '0.75rem', border: '1px solid var(--border)', color: 'var(--text-muted)' }}>
                      {c.level_processed.toUpperCase()}
                    </span>
                  </td>
                  <td style={{ padding: '1rem 0.5rem' }}>
                    <strong style={{ color: 'var(--text-main)' }}>{c.scores?.match_score || 0}%</strong>
                  </td>
                  <td style={{ padding: '1rem 0.5rem' }}>
                    {c.insights?.risk_level ? (
                      <span className={`tag ${c.insights.risk_level === 'Low' ? 'tag-success' : c.insights.risk_level === 'High' ? 'tag-danger' : 'tag-warning'}`} style={{ fontSize: '0.75rem' }}>
                        {c.insights.risk_level}
                      </span>
                    ) : <span style={{color: 'var(--text-muted)'}}>-</span>}
                  </td>
                  <td style={{ padding: '1rem 0.5rem', color: 'var(--text-muted)', fontSize: '0.875rem' }}>
                    {new Date(c.created_at).toLocaleDateString()}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );

  const renderScreening = () => (
    <div className="card" style={{ animation: 'fadeIn 0.5s ease-out forwards' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '2rem' }}>
        <h2 style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', color: 'var(--text-main)' }}>
          <UserIcon size={20}/> Candidate Submission
        </h2>
        <button onClick={() => setCurrentView('dashboard')} className="btn" style={{ width: 'auto', backgroundColor: 'var(--surface-hover)', color: 'var(--text-main)', border: '1px solid var(--border)' }}>
          ← Back to Dashboard
        </button>
      </div>
      
      {!result ? (
        <form onSubmit={handleSubmit}>
          <div className="grid-2">
            <div className="form-group">
              <label className="form-label">Candidate Name</label>
              <input required className="form-input" name="candidate_name" value={formData.candidate_name} onChange={handleInputChange} placeholder="E.g., John Doe" />
            </div>
            <div className="form-group">
              <label className="form-label">Analysis Level</label>
              <select className="form-select" value={level} onChange={handleLevelChange}>
                <option value="basic">🟢 Basic (Resume + JD)</option>
                <option value="intermediate">🟡 Intermediate (+ Links Extracted)</option>
                <option value="advanced">🔴 Advanced (+ Verification)</option>
              </select>
            </div>
          </div>

          <div className="grid-2">
            <div className="form-group">
              <label className="form-label">Resume PDF Upload</label>
              <div style={{ padding: '0.5rem 0' }}>
                  <input required type="file" accept=".pdf" className="form-input" onChange={handleFileChange} />
              </div>
              <small style={{ color: 'var(--text-muted)' }}>We will intelligently extract text & Links.</small>
            </div>
            <div className="form-group">
              <label className="form-label">Job Description Text</label>
              <textarea required className="form-textarea" name="job_description_text" value={formData.job_description_text} onChange={handleInputChange} placeholder="Paste job requirements here..." />
            </div>
          </div>

          {error && (
            <div style={{ padding: '1rem', backgroundColor: 'rgba(239, 68, 68, 0.1)', color: 'var(--danger)', borderRadius: '8px', marginBottom: '1.5rem', display: 'flex', gap: '0.5rem', alignItems: 'center' }}>
              <AlertTriangle size={18} /> {error}
            </div>
          )}

          <button type="submit" className="btn" disabled={isLoading} style={{ marginTop: '2rem' }}>
            {isLoading ? (
              <> <Settings className="lucide-spin" style={{ animation: 'spin 2s linear infinite' }} size={18} /> Analyzing via Multi-Agent System... </>
            ) : (
              <> <Check size={18} /> Run Automated Screening </>
            )}
          </button>
        </form>
      ) : (
        <>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '2rem' }}>
            <h2 style={{ color: 'var(--text-main)' }}>Screening Results</h2>
            <button onClick={() => { setResult(null); setFormData({...formData, candidate_name: '', job_description_text: ''}); setResumeFile(null); }} className="btn" style={{ width: 'auto', backgroundColor: 'var(--surface-hover)', color: 'var(--text-main)', border: '1px solid var(--border)' }}>New Screening</button>
          </div>
          
          <div style={{ display: 'flex', gap: '2rem', justifyContent: 'center', flexWrap: 'wrap', marginBottom: '3rem' }}>
            <ScoreRing score={result.scores?.match_score} label="Match Score" />
            {level !== 'basic' && result.scores?.authenticity_score !== undefined && (
              <ScoreRing score={result.scores?.authenticity_score} label="Authenticity" color="var(--success)" />
            )}
          </div>

          <div className="grid-2">
            <div style={{ backgroundColor: 'var(--surface-hover)', padding: '1.5rem', borderRadius: '8px' }}>
              <h3 style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', color: 'var(--success)' }}>
                <CheckCircle size={18}/> Key Strengths
              </h3>
              <ul style={{ marginTop: '1rem', listStyle: 'none' }}>
                {result.insights?.strengths?.map((str, i) => (
                  <li key={i} style={{ marginBottom: '0.5rem', paddingLeft: '1.5rem', position: 'relative', color: 'var(--text-main)' }}>
                    <span style={{ position: 'absolute', left: 0, color: 'var(--success)' }}>•</span> {str}
                  </li>
                ))}
              </ul>
            </div>
            
            <div style={{ backgroundColor: 'var(--surface-hover)', padding: '1.5rem', borderRadius: '8px' }}>
              <h3 style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', color: 'var(--warning)' }}>
                <AlertTriangle size={18}/> Concerns & Weaknesses
              </h3>
              <ul style={{ marginTop: '1rem', listStyle: 'none' }}>
                {result.insights?.weaknesses?.map((weak, i) => (
                  <li key={i} style={{ marginBottom: '0.5rem', paddingLeft: '1.5rem', position: 'relative', color: 'var(--text-main)' }}>
                    <span style={{ position: 'absolute', left: 0, color: 'var(--warning)' }}>•</span> {weak}
                  </li>
                ))}
              </ul>
            </div>
          </div>

          {result.explanation && (
            <div style={{ marginTop: '2rem', backgroundColor: 'var(--bg-color)', padding: '1.5rem', borderLeft: '4px solid var(--primary)', borderRadius: '4px' }}>
              <h3 style={{ marginBottom: '0.5rem', color: 'var(--text-main)' }}>AI Decision Summary</h3>
              <p style={{ color: 'var(--text-muted)' }}>{result.explanation}</p>
            </div>
          )}
          
          {result.insights?.risk_level && (
            <div style={{ marginTop: '2rem', textAlign: 'center' }}>
              <strong style={{ color: 'var(--text-main)' }}>Risk Assessment: </strong> 
              <span className={`tag ${result.insights.risk_level === 'Low' ? 'tag-success' : result.insights.risk_level === 'High' ? 'tag-danger' : 'tag-warning'}`}>
                {result.insights.risk_level} Risk
              </span>
            </div>
          )}
        </>
      )}
    </div>
  );

  return (
    <div className="app-container">
      <header className="header" style={{ cursor: 'pointer', display: 'flex', alignItems: 'center' }} onClick={() => setCurrentView('dashboard')}>
        <div style={{ backgroundColor: 'var(--primary)', padding: '0.5rem', borderRadius: '8px', display: 'inline-flex', alignItems: 'center', justifyContent: 'center' }}>
          <UploadCloud color="white" size={24} />
        </div>
        <h1 style={{ color: 'var(--text-main)', fontSize: '1.25rem', margin: 0 }}>Agentic HR Screener</h1>
        <nav style={{ marginLeft: 'auto', display: 'flex', gap: '1.5rem' }}>
          <button onClick={(e) => {e.stopPropagation(); setCurrentView('dashboard')}} style={{ background: 'none', border: 'none', color: currentView === 'dashboard' ? 'var(--primary)' : 'var(--text-muted)', fontWeight: 600, cursor: 'pointer', fontSize: '1rem' }}>Dashboard</button>
          <button onClick={(e) => {e.stopPropagation(); setCurrentView('screening')}} style={{ background: 'none', border: 'none', color: currentView === 'screening' ? 'var(--primary)' : 'var(--text-muted)', fontWeight: 600, cursor: 'pointer', fontSize: '1rem' }}>Screening</button>
        </nav>
      </header>
      
      <main className="main-content">
        {currentView === 'dashboard' ? renderDashboard() : renderScreening()}
      </main>
      
      <style>{`
        @keyframes spin {
          from { transform: rotate(0deg); }
          to { transform: rotate(360deg); }
        }
      `}</style>
    </div>
  );
}
// Note: We imported Plus above mentally but we need to ensure it's in lucide-react. I'll define it or use UploadCloud in the dashboard button to be safe. Wait, I used Plus in renderDashboard? I used Plus size={16}, I better add it to imports!
// Ah I forgot to import Plus! I'll quickly fix it in the next step or just import it. Let me just add Plus to the lucide-react import linearly.
