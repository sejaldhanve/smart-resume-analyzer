import { useState } from 'react';

const Sidebar = ({ onUpload, loading }) => {
  const [file, setFile] = useState(null);
  const [github, setGithub] = useState('');

  const handleFileChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0]);
    }
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!file) {
      alert("Please upload a resume (PDF/txt) first!");
      return;
    }
    const formData = new FormData();
    formData.append('resume', file);
    if (github) {
      formData.append('github_username', github);
    }
    onUpload(formData);
  };

  return (
    <aside className="nb-sidebar">
      <h1 style={{ color: 'var(--nb-black)', fontSize: '2.5rem', marginBottom: '2rem' }}>
        MATCHER<span style={{ color: 'var(--nb-white)' }}>.AI</span>
      </h1>
      
      <form onSubmit={handleSubmit}>
        <div className="nb-form-group">
          <label>1. Upload Resume</label>
          <div className="nb-container" style={{ padding: '1rem', borderStyle: 'dashed', backgroundColor: 'var(--nb-bg)' }}>
            <input 
              type="file" 
              accept=".pdf,.txt" 
              onChange={handleFileChange}
              style={{ width: '100%' }}
            />
          </div>
        </div>

        <div className="nb-form-group">
          <label>2. GitHub Username (Optional)</label>
          <input 
            type="text" 
            className="nb-input" 
            placeholder="e.g. torvalds"
            value={github}
            onChange={(e) => setGithub(e.target.value)}
          />
        </div>

        <button 
          type="submit" 
          className="nb-btn primary" 
          style={{ width: '100%', marginTop: '1rem' }}
          disabled={loading}
        >
          {loading ? 'ANALYZING...' : 'ANALYZE & MATCH'}
        </button>
      </form>

      <div style={{ marginTop: 'auto', paddingTop: '2rem' }}>
         <div className="nb-container" style={{ padding: '1rem', backgroundColor: 'var(--nb-accent-2)' }}>
            <h3 style={{ fontSize: '1rem', margin: '0 0 0.5rem 0' }}>Neo-Brutalist Engine</h3>
            <p style={{ margin: 0, fontSize: '0.8rem', fontWeight: 600 }}>Powered by PGM Inference & Direct GitHub Integration.</p>
         </div>
      </div>
    </aside>
  );
};

export default Sidebar;
