import { useState } from 'react';
import { Navigate } from 'react-router-dom';
import { useAppContext } from '../context/AppContext';
import { ChevronLeft, ChevronRight, Building, MapPin } from 'lucide-react';
import CoverLetterModal from '../components/CoverLetterModal';

const JobMatches = () => {
  const { resumeData } = useAppContext();
  const [modalJob, setModalJob] = useState(null);

  if (!resumeData) return <Navigate to="/" />;

  const { jobs, no_strong_matches, base_features } = resumeData;

  if (no_strong_matches || !jobs || jobs.length === 0) {
    return (
      <div className="max-w-3xl mx-auto py-12 px-6 text-center">
        <div className="card bg-gray-50 border border-gray-200 shadow-none py-16">
          <h2 className="text-2xl font-bold text-gray-900 mb-2">No High Probability Matches</h2>
          <p className="text-gray-500">Your profile does not currently intersect with top active listings.</p>
        </div>
      </div>
    );
  }



  return (
    <div className="w-full h-full min-h-screen py-8 px-6 flex flex-col pt-12 items-center">
      <div className="mb-6 text-center">
        <h1 className="text-2xl font-bold text-gray-900">Recommended Opportunities</h1>
        <p className="text-gray-500">Showing {jobs.length} top matches</p>
      </div>

      <div className="flex flex-col items-center gap-6 w-full max-w-4xl">
        {jobs.map((currentJob, idx) => (
          <div key={idx} className="card w-full max-w-3xl relative hover:shadow-md transition-shadow">
            {/* Fit Badge */}
            <div className="absolute top-6 right-6">
              <span className={`px-4 py-1.5 rounded-full text-sm font-semibold flex items-center gap-2 ${
                currentJob.best_fit_category === 'High' 
                  ? 'bg-green-100 text-green-700' 
                  : currentJob.best_fit_category === 'Medium'
                  ? 'bg-yellow-100 text-yellow-700'
                  : 'bg-red-100 text-red-700'
              }`}>
                {currentJob.match_score}% Match
              </span>
            </div>

            <h2 className="text-2xl font-bold text-gray-900 mb-3 pr-24">{currentJob.title}</h2>
            
            <div className="flex items-center gap-4 text-gray-600 mb-6 font-medium text-sm">
               <span className="flex items-center gap-1"><Building className="w-4 h-4" /> {currentJob.company}</span>
               <span className="flex items-center gap-1"><MapPin className="w-4 h-4" /> {currentJob.location}</span>
            </div>

            <div className="mb-8">
              <h4 className="text-sm font-semibold text-gray-900 mb-3 uppercase tracking-wider">Required Technical Skills</h4>
              <div className="flex flex-wrap gap-2">
                {currentJob.required_skills?.map((skill, sIdx) => {
                  const isMissing = currentJob.missing_skills?.includes(skill);
                  return (
                    <span 
                      key={sIdx} 
                      className={`px-3 py-1.5 rounded-lg text-sm font-medium ${
                        isMissing ? 'bg-red-50 text-red-600 border border-red-100' : 'bg-green-50 text-green-700 border border-green-100'
                      }`}
                    >
                      {skill} {isMissing && <span className="opacity-50 text-xs ml-1">(Missing)</span>}
                    </span>
                  )
                })}
              </div>
            </div>

            <div className="pt-6 border-t border-gray-100 flex gap-4">
               <a href={currentJob.url} target="_blank" rel="noreferrer" className="flex-1 btn-secondary text-center">
                 View Job Description
               </a>
               <button onClick={() => setModalJob(currentJob)} className="flex-1 btn-primary">
                 Generate Cover Letter
               </button>
            </div>
          </div>
        ))}
      </div>

      {modalJob && (
        <CoverLetterModal 
          job={modalJob} 
          resumeBaseFeatures={base_features}
          onClose={() => setModalJob(null)} 
        />
      )}
    </div>
  );
};

export default JobMatches;
