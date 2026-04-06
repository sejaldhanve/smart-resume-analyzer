import { useState, useEffect } from 'react';
import { Cloud, Download, FileText } from 'lucide-react';

const CloudHistory = () => {
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchHistory = async () => {
      try {
        const response = await fetch('/cloud_history');
        if (!response.ok) throw new Error("Failed to fetch Amazon DynamoDB History");
        const json = await response.json();
        setHistory(json.history || []);
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    };
    fetchHistory();
  }, []);

  return (
    <div className="max-w-5xl mx-auto py-8 px-6">
      <div className="mb-8 flex items-center gap-3 border-b border-gray-200 pb-6">
        <div className="p-3 bg-gray-900 text-white rounded-lg">
          <Cloud className="w-6 h-6" />
        </div>
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Cloud History Tracker</h1>
          <p className="text-gray-500">Review past uploaded candidate profiles directly from Amazon DynamoDB/S3.</p>
        </div>
      </div>

      <div className="card">
        {loading ? (
           <div className="text-center py-10 text-gray-500 flex flex-col items-center">
             <Cloud className="w-8 h-8 text-gray-300 animate-pulse mb-3" />
             Retrieving distributed history profiles...
           </div>
        ) : error ? (
           <div className="bg-red-50 text-red-700 p-4 rounded-lg font-medium">Error: {error}</div>
        ) : history.length === 0 ? (
           <div className="text-center py-10 text-gray-500">
             No historical candidate data found. Start by uploading a resume.
           </div>
        ) : (
           <div className="overflow-x-auto">
             <table className="w-full text-left border-collapse">
               <thead>
                 <tr className="border-b border-gray-200">
                   <th className="py-3 px-4 font-semibold text-gray-600 text-sm uppercase tracking-wider">Candidate Profile ID</th>
                   <th className="py-3 px-4 font-semibold text-gray-600 text-sm uppercase tracking-wider">Computed Role</th>
                   <th className="py-3 px-4 font-semibold text-gray-600 text-sm uppercase tracking-wider">Score Index</th>
                   <th className="py-3 px-4 font-semibold text-gray-600 text-sm uppercase tracking-wider text-right">Actions</th>
                 </tr>
               </thead>
               <tbody>
                 {history.map((record, index) => (
                   <tr key={index} className="border-b border-gray-100 hover:bg-gray-50 transition-colors">
                     <td className="py-3 px-4">
                       <span className="font-mono text-sm text-gray-900 bg-gray-100 px-2 py-1 rounded">
                         {record.id || 'N/A'}
                       </span>
                     </td>
                     <td className="py-3 px-4 text-gray-800 font-medium">
                       {record.features?.suggested_job_title || 'Unknown Role'}
                     </td>
                     <td className="py-3 px-4">
                       <span className="px-2 py-1 bg-green-50 text-green-700 font-semibold text-xs border border-green-200 rounded">
                         {(record.features?.domain_match * 100).toFixed(0)}% Baseline
                       </span>
                     </td>
                     <td className="py-3 px-4 text-right">
                       <a href={record.download_url} target="_blank" rel="noreferrer" className="inline-flex items-center gap-1 px-3 py-1.5 text-sm font-medium text-primary bg-indigo-50 hover:bg-indigo-100 rounded-lg transition-colors">
                         <Download className="w-4 h-4" /> Original Resume
                       </a>
                     </td>
                   </tr>
                 ))}
               </tbody>
             </table>
           </div>
        )}
      </div>
    </div>
  );
};

export default CloudHistory;
