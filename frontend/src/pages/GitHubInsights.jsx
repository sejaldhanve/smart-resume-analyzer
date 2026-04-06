import { useState } from 'react';
import { Navigate } from 'react-router-dom';
import { useAppContext } from '../context/AppContext';
import { 
  GitBranch, Code, FolderGit2, AlertTriangle, CheckCircle2, 
  Activity, Star, Clock, User, Plus, Loader2 
} from 'lucide-react';

const GitHubInsights = () => {
  const { resumeData, setResumeData } = useAppContext();
  const [manualLink, setManualLink] = useState('');
  const [validating, setValidating] = useState(false);
  const [errorMsg, setErrorMsg] = useState('');

  if (!resumeData) return <Navigate to="/" replace />;
  const { base_features } = resumeData;

  const totalActivity = base_features?.github_total_activity || 0;
  const allRepos = base_features?.all_github_repos || [];
  const verifiedProjects = base_features?.github_verified_projects || [];
  const unverifiedProjects = base_features?.unverified_resume_projects || [];
  const verifiedSkills = base_features?.github_verified_skills || [];

  if (allRepos.length === 0 && unverifiedProjects.length === 0 && verifiedProjects.length === 0) {
    return (
      <div className="max-w-3xl mx-auto py-12 px-6 text-center">
        <div className="card bg-gray-50 border border-gray-200 shadow-none py-16">
          <GitBranch className="w-12 h-12 text-gray-400 mx-auto mb-4" />
          <h2 className="text-xl font-bold text-gray-900 mb-2">No GitHub Data</h2>
          <p className="text-gray-500 mb-6">No verified open source footprint or structured projects were detected.</p>
        </div>
      </div>
    );
  }

  const handleManualAdd = async () => {
    if (!manualLink.trim()) return;
    setValidating(true);
    setErrorMsg('');
    try {
        const res = await fetch('/validate_manual_project', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ url: manualLink })
        });
        const data = await res.json();
        
        if (res.ok) {
            // Hot patch contexts
            const updated = { ...resumeData };
            updated.base_features.github_verified_projects = [
                ...verifiedProjects,
                data
            ];
            // Infer unverified project mapped (just prune the first unverified one arbitrarily for demo, or don't)
            setResumeData(updated);
            setManualLink('');
        } else {
            setErrorMsg(data.error || 'Failed to validate repository.');
        }
    } catch (e) {
        setErrorMsg('Network error validating link.');
    }
    setValidating(false);
  };

  return (
    <div className="max-w-7xl mx-auto py-8 px-6">
      <div className="mb-8 flex items-center justify-between border-b border-gray-200 pb-6">
        <div className="flex items-center gap-3">
            <div className="p-3 bg-gray-900 text-white rounded-lg">
                <GitBranch className="w-6 h-6" />
            </div>
            <div>
                <h1 className="text-2xl font-bold text-gray-900">GitHub Activity Insights</h1>
                <p className="text-gray-500">Cross-referencing resume claims against real-world commits.</p>
            </div>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
        {/* Activity Overview */}
        <div className="card col-span-1 md:col-span-3 lg:col-span-1 bg-gray-900 text-white">
          <h3 className="text-lg font-semibold mb-4 flex items-center gap-2">
            <Activity className="w-5 h-5 text-indigo-400" />
            Activity Overview
          </h3>
          <div className="flex items-center justify-between py-3 border-b border-gray-700">
            <span className="text-gray-400">Total Repositories</span>
            <span className="font-bold text-xl">{allRepos.length}</span>
          </div>
          <div className="flex items-center justify-between py-3 border-b border-gray-700">
            <span className="text-gray-400">Total Valid Projects</span>
            <span className="font-bold text-xl">{verifiedProjects.length}</span>
          </div>
          <div className="flex items-center justify-between py-3 border-b border-gray-700">
            <span className="text-gray-400">Est. Recent Contributions</span>
            <span className="font-bold text-xl text-indigo-400">{totalActivity}</span>
          </div>
        </div>

        {/* Missing / Unverified Projects */}
        <div className="card col-span-1 md:col-span-3 lg:col-span-2 border-orange-200 bg-orange-50/30">
          <h3 className="text-lg font-semibold mb-3 flex items-center gap-2 text-gray-900">
            <AlertTriangle className="w-5 h-5 text-orange-500" />
            Unverified Resume Projects Found
          </h3>
          <p className="text-sm text-gray-600 mb-4">
            We extracted the following projects from the resume, but could not fuzzily map them to the GitHub profile. They might be private repos, team-owned, or non-technical.
          </p>
          
          <div className="flex flex-wrap gap-2 mb-6">
            {unverifiedProjects.length > 0 ? unverifiedProjects.map((p, i) => (
                <span key={i} className="px-3 py-1.5 bg-white border border-gray-200 rounded-lg text-sm font-medium text-gray-700 shadow-sm">
                    {p}
                </span>
            )) : <span className="text-gray-500 italic text-sm">All mapped perfectly!</span>}
          </div>

          <div className="bg-white p-4 rounded-xl border border-gray-200 shadow-sm">
              <label className="block text-sm font-medium text-gray-700 mb-2">Manually Add Project Link (Verify a Private/Team Repo)</label>
              <div className="flex gap-2">
                  <input 
                    type="text" 
                    placeholder="https://github.com/organization/repo" 
                    className="input flex-1"
                    value={manualLink}
                    onChange={(e) => setManualLink(e.target.value)}
                  />
                  <button 
                    onClick={handleManualAdd}
                    disabled={validating || !manualLink.trim()}
                    className="btn-primary"
                  >
                    {validating ? <Loader2 className="w-4 h-4 animate-spin" /> : <Plus className="w-4 h-4" />} Add
                  </button>
              </div>
              {errorMsg && <p className="text-red-500 text-sm mt-2">{errorMsg}</p>}
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        
        {/* Left Col: Projects List */}
        <div className="lg:col-span-2 space-y-6">
          <h3 className="text-lg font-bold text-gray-900 flex items-center gap-2">
            <FolderGit2 className="w-5 h-5 text-primary" /> Validated Projects
          </h3>
          <div className="space-y-4">
            {verifiedProjects.map((repo, idx) => (
              <div key={idx} className="card hover:shadow-md transition-shadow">
                <div className="flex justify-between items-start mb-3">
                  <a href={repo.url} target="_blank" rel="noopener noreferrer" className="text-lg font-semibold text-indigo-600 hover:underline">
                    {repo.name}
                  </a>
                  <span className={`px-2.5 py-1 text-xs font-semibold rounded-full ${
                    repo.confidence?.includes('Verified') ? 'bg-green-100 text-green-700' : 'bg-yellow-100 text-yellow-700'
                  }`}>
                    {repo.confidence || 'Verified via GitHub ✔'}
                  </span>
                </div>
                
                <div className="flex flex-wrap gap-4 text-sm text-gray-600">
                    <div className="flex items-center gap-1.5">
                        <User className="w-4 h-4" /> 
                        <span className="font-medium text-gray-900">{repo.role}</span>
                    </div>
                    <div className="flex items-center gap-1.5">
                        <Code className="w-4 h-4" /> {repo.tech_stack}
                    </div>
                    <div className="flex items-center gap-1.5">
                        <Activity className="w-4 h-4" /> 
                        Activity: <span className={
                            repo.activity_level === 'High' ? 'text-green-600 font-medium' : 
                            repo.activity_level === 'Medium' ? 'text-yellow-600 font-medium' : ''
                        }>{repo.activity_level}</span>
                    </div>
                    <div className="flex items-center gap-1.5">
                        <Clock className="w-4 h-4" /> Updated: {repo.last_updated}
                    </div>
                </div>
              </div>
            ))}
            {verifiedProjects.length === 0 && <p className="text-gray-500">No validated projects explicitly mapped.</p>}
          </div>
        </div>

        {/* Right Col: Verified Skills & Consistency */}
        <div className="space-y-6">
            <div className="card bg-indigo-50 border-indigo-100">
                <h3 className="text-lg font-semibold mb-4 text-indigo-900 flex items-center gap-2">
                   <Star className="w-5 h-5 text-indigo-600" />
                   Skill Confidence
                </h3>
                  <p className="text-sm text-indigo-700 mb-4">
                    Skills inherently verified via active repositories, providing massive native boosts to your Job Alignment scores.
                  </p>
                  <div className="flex flex-wrap gap-2">
                    {verifiedSkills.map((skill, idx) => (
                      <span key={idx} className="px-3 py-1 bg-white border border-indigo-200 text-indigo-700 rounded-full text-sm font-medium">
                        {skill}
                      </span>
                    ))}
                    {verifiedSkills.length === 0 && <span className="text-sm text-gray-500">No core languages detected.</span>}
                </div>
            </div>

            <div className="card">
                <h3 className="text-lg font-semibold mb-4 flex items-center gap-2">
                   <CheckCircle2 className="w-5 h-5 text-green-500" />
                   Total Public Inventory
                </h3>
                <div className="space-y-3">
                    {allRepos.slice(0, 8).map((r, i) => (
                        <div key={i} className="flex justify-between items-center text-sm border-b border-gray-100 pb-2">
                            <span className="text-gray-700 truncate max-w-[150px]">{r.name}</span>
                            <span className="text-gray-400">{r.tech_stack}</span>
                        </div>
                    ))}
                    {allRepos.length > 8 && <p className="text-xs text-gray-400 text-center pt-2">+{allRepos.length - 8} more repositories found...</p>}
                    {allRepos.length === 0 && <p className="text-sm text-gray-500 italic">No public repositories linked.</p>}
                </div>
            </div>
        </div>

      </div>
    </div>
  );
};

export default GitHubInsights;
