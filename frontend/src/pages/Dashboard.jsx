import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { UploadCloud, GitBranch } from 'lucide-react';
import { useAppContext } from '../context/AppContext';

const Dashboard = () => {
  const [file, setFile] = useState(null);
  const [github, setGithub] = useState('');
  const { analyzeResume, loading, error } = useAppContext();
  const navigate = useNavigate();

  const handleFileChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0]);
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      setFile(e.dataTransfer.files[0]);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!file) return;

    const formData = new FormData();
    formData.append('resume', file);
    if (github) formData.append('github_username', github);

    try {
      await analyzeResume(formData);
      navigate('/analysis');
    } catch (err) {
      console.error(err);
    }
  };

  return (
    <div className="max-w-3xl mx-auto py-12 px-6">
      <div className="text-center mb-10">
        <h1 className="text-3xl font-bold text-gray-900 mb-4">Analyze Resume & Match Jobs</h1>
        <p className="text-gray-500 text-lg">Upload your resume to get instant AI-driven job matches and insights.</p>
      </div>

      <div className="card">
        {error && (
          <div className="mb-6 p-4 bg-red-50 text-red-700 rounded-lg border border-red-100 flex items-center gap-3">
            <span className="font-semibold">Error:</span> {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-6">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">Resume Upload (PDF/TXT)</label>
            <div 
              onDragOver={(e) => e.preventDefault()}
              onDrop={handleDrop}
              className="border-2 border-dashed border-gray-300 rounded-xl p-10 text-center hover:bg-gray-50 transition-colors cursor-pointer"
              onClick={() => document.getElementById('file-upload').click()}
            >
              <UploadCloud className="w-12 h-12 text-gray-400 mx-auto mb-4" />
              {file ? (
                <p className="text-primary font-medium">{file.name}</p>
              ) : (
                <>
                  <p className="text-gray-600 mb-1">Drag and drop your file here, or click to browse</p>
                  <p className="text-sm text-gray-400">Supports .pdf and .txt</p>
                </>
              )}
              <input 
                id="file-upload" 
                type="file" 
                accept=".pdf,.txt" 
                className="hidden" 
                onChange={handleFileChange} 
              />
            </div>
          </div>

          <div>
            <label className="text-sm font-medium text-gray-700 mb-2 flex items-center gap-2">
              <GitBranch className="w-4 h-4" /> Optional: Attach GitHub
            </label>
            <input 
              type="text" 
              placeholder="github_username"
              className="input"
              value={github}
              onChange={(e) => setGithub(e.target.value)}
            />
            <p className="text-xs text-gray-500 mt-2">Provides verified projects to boost match odds.</p>
          </div>

          <button 
            type="submit" 
            className={`w-full py-3 rounded-lg font-medium text-white transition-all ${
              !file || loading 
                ? 'bg-indigo-300 cursor-not-allowed' 
                : 'bg-primary hover:bg-primary-hover shadow-md hover:shadow-lg'
            }`}
            disabled={!file || loading}
          >
            {loading ? (
              <span className="flex items-center justify-center gap-2">
                <svg className="animate-spin h-5 w-5 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24"><circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle><path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path></svg>
                Analyzing Intelligence...
              </span>
            ) : 'Analyze Resume'}
          </button>
        </form>
      </div>
    </div>
  );
};

export default Dashboard;
