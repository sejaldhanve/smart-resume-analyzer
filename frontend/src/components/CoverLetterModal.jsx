import { useState, useEffect } from 'react';
import { X, Play, Mail, Copy, Download } from 'lucide-react';

const CoverLetterModal = ({ job, resumeBaseFeatures, onClose }) => {
  const [loading, setLoading] = useState(true);
  const [data, setData] = useState(null);
  const [error, setError] = useState(null);
  
  // Audio state
  const [isPlaying, setIsPlaying] = useState(false);
  
  // Email state
  const [emailOpen, setEmailOpen] = useState(false);
  const [recipient, setRecipient] = useState('');
  const [emailStatus, setEmailStatus] = useState('');

  useEffect(() => {
    const fetchLetter = async () => {
      try {
        const payload = {
          match_category: job.best_fit_category,
          match_score: job.match_score,
          experience_years: resumeBaseFeatures.raw_years_found ?? resumeBaseFeatures.experience?.total_years ?? 0,
          domain_match: (resumeBaseFeatures.domain_match === 'Strong Match' || resumeBaseFeatures.domain_match === 'High') ? 0.9 : 
                       (resumeBaseFeatures.domain_match === 'Moderate Match' || resumeBaseFeatures.domain_match === 'Medium') ? 0.6 : 0.3,
          skills_matched: job.required_skills ? job.required_skills.filter(s => !job.missing_skills?.includes(s)) : [],
          missing_skills: job.missing_skills || []
        };

        const res = await fetch('/generate_cover_letter_pgm', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json'
          },
          body: JSON.stringify(payload)
        });

        if (!res.ok) throw new Error("Failed to generate cover letter");
        const json = await res.json();
        setData(json);
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    };
    
    fetchLetter();
  }, [job, resumeBaseFeatures]);

  const handleSynthesize = async () => {
    if (!data?.cover_letter) return;
    setIsPlaying(true);
    try {
      const res = await fetch('/synthesize_audio', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text: data.cover_letter })
      });
      if (!res.ok) throw new Error("Audio synthesis failed");
      
      const blob = await res.blob();
      const url = URL.createObjectURL(blob);
      const audio = new Audio(url);
      audio.onended = () => setIsPlaying(false);
      audio.play();
    } catch(err) {
      alert(err.message);
      setIsPlaying(false);
    }
  };

  const handleSendEmail = async (e) => {
    e.preventDefault();
    setEmailStatus('Sending...');
    try {
      const res = await fetch('/send_email_ses', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ recipient, letter_text: data.cover_letter })
      });
      if (!res.ok) throw new Error("Email sending failed");
      await res.json();
      setEmailStatus('Sent Successfully!');
    } catch(err) {
      setEmailStatus('Error: ' + err.message);
    }
  }

  const handleCopy = () => {
    navigator.clipboard.writeText(data?.cover_letter || '');
  };

  const handleDownload = () => {
    const element = document.createElement("a");
    const file = new Blob([data?.cover_letter], {type: 'text/plain'});
    element.href = URL.createObjectURL(file);
    element.download = "cover_letter.txt";
    document.body.appendChild(element); // Required for this to work in FireFox
    element.click();
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-gray-900/40 backdrop-blur-sm p-4">
      <div className="bg-white rounded-2xl shadow-xl w-full max-w-5xl max-h-[90vh] flex flex-col overflow-hidden relative animation-fade-in">
        
        {/* Header */}
        <div className="flex items-center justify-between px-6 py-4 border-b border-gray-100">
          <div>
            <h2 className="text-xl font-bold text-gray-900">Cover Letter Generation</h2>
            <p className="text-sm text-gray-500">For {job.title} at {job.company}</p>
          </div>
          <button onClick={onClose} className="p-2 hover:bg-gray-100 rounded-full transition-colors">
            <X className="w-5 h-5 text-gray-500" />
          </button>
        </div>

        <div className="flex-1 overflow-auto bg-gray-50/50">
          {loading && (
            <div className="h-full flex flex-col items-center justify-center p-12 text-gray-500">
               <svg className="animate-spin h-8 w-8 text-primary mb-4" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24"><circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle><path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path></svg>
               <p>Orchestrating Probabilistic Graphical Models...</p>
            </div>
          )}

          {error && (
             <div className="p-6">
               <div className="bg-red-50 text-red-700 p-4 rounded-lg font-medium">Error: {error}</div>
             </div>
          )}

          {data && (
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6 p-6 h-full">
               {/* Left: Logic Pane */}
               <div className="col-span-1 border-r border-gray-200 pr-6">
                 <h3 className="text-sm font-semibold text-gray-900 uppercase tracking-wider mb-4">PGM Inference Trace</h3>
                 <div className="space-y-4">
                   <div className="p-3 bg-white border border-gray-200 rounded-lg shadow-sm">
                      <p className="text-xs text-gray-500 mb-1">Skills Weight Trace</p>
                      <p className="font-semibold text-primary">{data.pgm_reasoning.weights.skills}</p>
                   </div>
                   <div className="p-3 bg-white border border-gray-200 rounded-lg shadow-sm">
                      <p className="text-xs text-gray-500 mb-1">Experience Injection</p>
                      <p className="font-semibold text-primary">{data.pgm_reasoning.weights.experience}</p>
                   </div>
                   <div className="p-3 bg-white border border-gray-200 rounded-lg shadow-sm">
                      <p className="text-xs text-gray-500 mb-1">Education Bias</p>
                      <p className="font-semibold text-primary">{data.pgm_reasoning.weights.education}</p>
                   </div>
                 </div>
               </div>

               {/* Right: The actual letter */}
               <div className="col-span-2 flex flex-col h-full bg-white border border-gray-200 rounded-xl shadow-sm overflow-hidden text-sm">
                 <div className="flex-1 p-6 overflow-y-auto font-sans whitespace-pre-wrap leading-relaxed text-gray-800">
                    {data.cover_letter}
                 </div>
                 
                 {/* Footer Actions */}
                 <div className="bg-gray-50 flex flex-col border-t border-gray-200">
                    {/* Email Form Dropdown conditionally placed above buttons */}
                    {emailOpen && (
                      <form onSubmit={handleSendEmail} className="p-4 bg-white border-b border-gray-200 flex flex-wrap items-end gap-3 shadow-[inset_0_-2px_4px_rgba(0,0,0,0.02)]">
                        <div className="flex-1 min-w-[200px]">
                          <label className="text-xs font-semibold text-gray-500 mb-1 block">Recipient Address</label>
                          <input type="email" required className="input w-full py-1.5" value={recipient} onChange={(e) => setRecipient(e.target.value)} placeholder="hiring_manager@company.com" />
                        </div>
                        <button type="submit" className="btn-primary bg-success hover:bg-green-600 border-none shadow-none text-white py-1.5 px-4 h-[38px]">Send SES</button>
                        {emailStatus && <span className="text-sm font-medium text-gray-700 w-full mt-1.5">{emailStatus}</span>}
                      </form>
                    )}

                    <div className="p-4 flex items-center justify-between">
                       <div className="flex gap-2">
                          <button onClick={handleCopy} className="p-2 text-gray-600 hover:text-gray-900 hover:bg-gray-200 rounded-lg transition" title="Copy to Clipboard">
                            <Copy className="w-5 h-5" />
                          </button>
                          <button onClick={handleDownload} className="p-2 text-gray-600 hover:text-gray-900 hover:bg-gray-200 rounded-lg transition" title="Download .txt">
                            <Download className="w-5 h-5" />
                          </button>
                       </div>

                       <div className="flex gap-2">
                          <button onClick={handleSynthesize} disabled={isPlaying} className="btn-secondary py-1.5 px-3">
                            {isPlaying ? <span className="animate-pulse">Playing...</span> : <><Play className="w-4 h-4 text-primary" /> Listen</>}
                          </button>
                          <button onClick={() => setEmailOpen(!emailOpen)} className="btn-primary py-1.5 px-3">
                            <Mail className="w-4 h-4" /> Email
                          </button>
                       </div>
                    </div>
                 </div>
               </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default CoverLetterModal;
