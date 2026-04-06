import JobCard from './JobCard';

const Dashboard = ({ data }) => {
  if (!data) return null;

  const { base_features, jobs, no_strong_matches } = data;

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '2rem' }}>
      <div className="nb-container" style={{ backgroundColor: 'var(--nb-accent-2)' }}>
         <h1 style={{ marginBottom: '0.5rem' }}>Intelligence Report</h1>
         <div style={{ display: 'flex', gap: '2rem', flexWrap: 'wrap' }}>
            <div>
               <strong>Suggested Title:</strong> {base_features.suggested_job_title}
            </div>
            <div>
               <strong>Total Experience:</strong> {base_features.experience?.total_years || 0} years
            </div>
            <div>
               <strong>Education Level:</strong> {base_features.education?.degree_level || 'N/A'}
            </div>
         </div>
      </div>

      {base_features.github_verified_projects && base_features.github_verified_projects.length > 0 && (
        <div className="nb-container">
           <h2>Verified GitHub Portfolio</h2>
           <div style={{ display: 'flex', flexWrap: 'wrap', gap: '1rem' }}>
              {base_features.github_verified_projects.map((proj, idx) => (
                <a key={idx} href={proj.url} target="_blank" rel="noreferrer" style={{ textDecoration: 'none' }}>
                  <div className="nb-badge blue" style={{ padding: '0.5rem 1rem', fontSize: '1rem', cursor: 'pointer', border: '3px solid black' }}>
                    📦 {proj.name}
                  </div>
                </a>
              ))}
           </div>
        </div>
      )}

      <div>
        <h2>Job Recommendations</h2>
        {no_strong_matches ? (
           <div className="nb-container" style={{ backgroundColor: 'var(--nb-accent-1)', color: 'var(--nb-white)' }}>
             <h3>No Strong Matches Found</h3>
             <p>Your profile does not currently have high (&gt;25%) probability matches for the fetched jobs.</p>
           </div>
        ) : (
           <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(350px, 1fr))', gap: '1.5rem' }}>
             {jobs.map((job, idx) => (
               <JobCard key={idx} job={job} resumeBaseFeatures={base_features} />
             ))}
           </div>
        )}
      </div>

    </div>
  );
};

export default Dashboard;
