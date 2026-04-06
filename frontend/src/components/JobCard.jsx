import { useState } from 'react';
import CoverLetterModal from './CoverLetterModal';

const JobCard = ({ job, resumeBaseFeatures }) => {
  const [modalOpen, setModalOpen] = useState(false);

  // Define brutalist colors based on fit
  let badgeClass = 'nb-badge ';
  if (job.best_fit_category === 'High') {
    badgeClass += 'green';
  } else if (job.best_fit_category === 'Medium') {
    badgeClass += 'yellow';
  } else {
    badgeClass += 'pink';
  }

  const handleGenerate = () => {
    setModalOpen(true);
  };

  return (
    <div className="nb-container" style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
        <div>
          <h2 style={{ fontSize: '1.5rem', marginBottom: '0.25rem' }}>{job.title}</h2>
          <p style={{ margin: '0', fontWeight: 'bold' }}>{job.company} • {job.location}</p>
        </div>
        <div style={{ textAlign: 'right' }}>
          <span className={badgeClass} style={{ fontSize: '1.2rem', padding: '0.5rem 1rem' }}>
            FIT: {job.match_score}%
          </span>
        </div>
      </div>

      <div>
         <h4 style={{ margin: '0.5rem 0' }}>Missing Required Skills:</h4>
         {job.missing_skills && job.missing_skills.length > 0 ? (
           <div style={{ display: 'flex', flexWrap: 'wrap' }}>
             {job.missing_skills.map((skill, i) => (
               <span key={i} className="nb-badge pink">{skill}</span>
             ))}
           </div>
         ) : (
           <span className="nb-badge green">None. Perfect Match!</span>
         )}
      </div>

      <div style={{ marginTop: 'auto', paddingTop: '1rem', borderTop: '2px solid var(--nb-black)' }}>
         <button className="nb-btn secondary" onClick={handleGenerate}>
            GENERATE COVER LETTER
         </button>
      </div>

      {modalOpen && (
        <CoverLetterModal 
          job={job} 
          resumeBaseFeatures={resumeBaseFeatures} 
          onClose={() => setModalOpen(false)} 
        />
      )}
    </div>
  );
};

export default JobCard;
