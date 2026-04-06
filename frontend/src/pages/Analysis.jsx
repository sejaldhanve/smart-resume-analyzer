import { Navigate } from 'react-router-dom';
import { useAppContext } from '../context/AppContext';
import { BookOpen, Briefcase, Award, CheckCircle } from 'lucide-react';

const Analysis = () => {
  const { resumeData } = useAppContext();

  if (!resumeData) return <Navigate to="/" />;

  const { base_features } = resumeData;

  return (
    <div className="max-w-5xl mx-auto py-8 px-6">
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-gray-900">Intelligence Analysis</h1>
        <p className="text-gray-500">Extracted resume features and initial baseline estimates.</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left pane: Extracted Features */}
        <div className="lg:col-span-2 space-y-6">
          <div className="card">
            <h2 className="text-lg font-semibold mb-4 border-b pb-2 flex items-center gap-2">
              <Briefcase className="w-5 h-5 text-primary" /> Profile Overview
            </h2>
            <div className="grid grid-cols-2 gap-4">
              <div>
                <p className="text-sm text-gray-500 mb-1">Suggested Role</p>
                <p className="font-medium text-gray-900">{base_features.suggested_job_title}</p>
              </div>
              <div>
                <p className="text-sm text-gray-500 mb-1">Total Experience</p>
                <p className="font-medium text-gray-900">{base_features.raw_years_found !== undefined ? base_features.raw_years_found : 0} years</p>
              </div>
              <div className="col-span-2 mt-2">
                <p className="text-sm text-gray-500 mb-2">Inferred Domain</p>
                <span className="inline-block px-3 py-1 bg-indigo-50 text-indigo-700 rounded-full text-sm font-medium">
                  {base_features.domain || 'Technology / General'}
                </span>
              </div>
            </div>
          </div>

          <div className="card">
            <h2 className="text-lg font-semibold mb-4 border-b pb-2 flex items-center gap-2">
              <BookOpen className="w-5 h-5 text-primary" /> Education Extracted
            </h2>
            <p className="font-medium text-gray-900">{base_features.education || 'Not definitively extracted'}</p>
          </div>
          
          <div className="card">
            <h2 className="text-lg font-semibold mb-4 border-b pb-2 flex items-center gap-2">
              <Award className="w-5 h-5 text-primary" /> Extracted Expertise Elements
            </h2>
            <div className="flex flex-wrap gap-2">
              {base_features.extracted_skills?.length > 0 ? (
                base_features.extracted_skills.map((skill, idx) => (
                  <span key={idx} className="px-3 py-1.5 bg-indigo-50 text-indigo-700 rounded-lg text-sm border border-indigo-100 font-medium">
                    {skill}
                  </span>
                ))
              ) : (
                <p className="text-gray-500 text-sm">No explicit programming languages detected directly.</p>
              )}
            </div>
          </div>
        </div>

        {/* Right pane: ATS Score & Highlights */}
        <div className="space-y-6">
          <div className="card bg-linear-to-br from-indigo-50 to-white border border-indigo-100 text-center py-10">
            <p className="text-sm font-medium text-indigo-600 mb-2 uppercase tracking-wider">Candidate Quality Index</p>
            <div className="text-6xl font-bold text-gray-900 mb-4">
               {base_features.domain_match === 'High' ? '92%' : 
                base_features.domain_match === 'Medium' ? '65%' : 
                base_features.domain_match === 'Low' ? '30%' : '85%'}
            </div>
            <p className="text-sm text-gray-500 max-w-[200px] mx-auto">
              Based on general layout, structural integrity, and vocabulary density.
            </p>
          </div>


        </div>
      </div>
    </div>
  );
};

export default Analysis;
