'use client';

import { useState, useEffect } from 'react';
import { Search, Briefcase, ExternalLink, Sparkles, X, Copy, FileText, Loader2, Filter } from 'lucide-react';

interface Job {
  title: string;
  company: string;
  link: string;
  status: string;
  source: string;
  keywords: string;
}

export default function Dashboard() {
  const [jobs, setJobs] = useState<Job[]>([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState('All');
  const [sourceFilter, setSourceFilter] = useState('All Sources');
  const [searchTerm, setSearchTerm] = useState('');
  
  // Modal State
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [selectedJob, setSelectedJob] = useState<Job | null>(null);
  const [jd, setJd] = useState('');
  const [tailoredResult, setTailoredResult] = useState('');
  const [isTailoring, setIsTailoring] = useState(false);

  useEffect(() => {
    fetch('/api/jobs')
      .then(res => res.json())
      .then(data => {
        setJobs(data);
        setLoading(false);
      })
      .catch(err => console.error(err));
  }, []);

  const sources = ['All Sources', ...Array.from(new Set(jobs.map(j => j.source)))];

  const handleTailor = async () => {
    if (!selectedJob || !jd) return;
    setIsTailoring(true);
    setTailoredResult('');
    
    try {
      const res = await fetch('/api/tailor', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          jobTitle: selectedJob.title,
          company: selectedJob.company,
          jobDescription: jd
        })
      });
      const data = await res.json();
      if (data.tailoredContent) {
        setTailoredResult(data.tailoredContent);
      } else {
        alert(data.error || 'Tailoring failed');
      }
    } catch (err) {
      console.error(err);
      alert('Error tailoring CV');
    } finally {
      setIsTailoring(false);
    }
  };

  const filteredJobs = jobs.filter(job => {
    const matchesStatus = filter === 'All' || job.status.includes(filter);
    const matchesSource = sourceFilter === 'All Sources' || job.source === sourceFilter;
    const matchesSearch = job.title.toLowerCase().includes(searchTerm.toLowerCase()) || 
                         job.company.toLowerCase().includes(searchTerm.toLowerCase());
    return matchesStatus && matchesSource && matchesSearch;
  });

  const sponsorCount = jobs.filter(j => j.status.includes('Priority')).length;

  return (
    <main className="min-h-screen bg-slate-50 text-slate-900">
      <header className="bg-white border-b border-slate-200 sticky top-0 z-10">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4 flex justify-between items-center">
          <div className="flex items-center gap-2">
            <div className="bg-blue-600 p-2 rounded-lg text-white">
              <Briefcase size={24} />
            </div>
            <h1 className="text-xl font-bold tracking-tight">HSM Job Hunter</h1>
          </div>
          <div className="text-sm font-medium bg-blue-50 text-blue-700 px-3 py-1 rounded-full border border-blue-100">
            {sponsorCount} Priority Sponsors Found
          </div>
        </div>
      </header>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="flex flex-col lg:flex-row gap-4 mb-8">
          <div className="relative flex-1">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" size={18} />
            <input 
              type="text" 
              placeholder="Search by title or company..." 
              className="w-full pl-10 pr-4 py-2 border border-slate-200 rounded-xl focus:ring-2 focus:ring-blue-500 outline-none transition-all"
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
            />
          </div>
          <div className="flex flex-wrap gap-2">
            <div className="flex gap-1 bg-white p-1 border border-slate-200 rounded-xl">
              {['All', 'Priority', 'Secondary'].map((f) => (
                <button
                  key={f}
                  onClick={() => setFilter(f)}
                  className={`px-4 py-1.5 rounded-lg text-sm font-medium transition-all ${
                    filter === f ? 'bg-blue-600 text-white shadow-md' : 'text-slate-600 hover:bg-slate-50'
                  }`}
                >
                  {f}
                </button>
              ))}
            </div>
            <select 
              value={sourceFilter}
              onChange={(e) => setSourceFilter(e.target.value)}
              className="bg-white px-4 py-2 border border-slate-200 rounded-xl text-sm font-medium outline-none focus:ring-2 focus:ring-blue-500"
            >
              {sources.map(s => <option key={s} value={s}>{s}</option>)}
            </select>
          </div>
        </div>

        {loading ? (
          <div className="flex justify-center py-20"><Loader2 className="animate-spin text-blue-600" size={40} /></div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {filteredJobs.map((job, idx) => (
              <div key={idx} className="bg-white border border-slate-200 rounded-2xl p-6 hover:shadow-xl transition-all flex flex-col justify-between group">
                <div>
                  <div className="flex justify-between items-start mb-4">
                    <span className={`text-[10px] uppercase font-bold tracking-wider px-2 py-1 rounded ${
                      job.status.includes('Priority') ? 'bg-emerald-50 text-emerald-700 border border-emerald-100' : 'bg-amber-50 text-amber-700 border border-amber-100'
                    }`}>
                      {job.status.includes('Priority') ? 'Direct Sponsor' : 'Backup'}
                    </span>
                    <span className={`text-[10px] font-bold px-2 py-1 rounded border ${
                      job.source === 'LinkedIn' ? 'bg-blue-50 text-blue-600 border-blue-100' :
                      job.source === 'Indeed NL' ? 'bg-indigo-50 text-indigo-600 border-indigo-100' :
                      job.source === 'Relocate.me' ? 'bg-purple-50 text-purple-600 border-purple-100' :
                      job.source === 'Tweakers.net' ? 'bg-orange-50 text-orange-600 border-orange-100' :
                      'bg-slate-50 text-slate-600 border-slate-100'
                    }`}>{job.source}</span>
                  </div>
                  <h3 className="font-bold text-lg mb-1 group-hover:text-blue-600 transition-colors line-clamp-2">{job.title}</h3>
                  <p className="text-slate-600 font-medium text-sm mb-4">{job.company}</p>
                </div>
                
                <div className="flex items-center gap-2 pt-4 border-t border-slate-50">
                  <a href={job.link} target="_blank" rel="noopener noreferrer" className="flex-1 flex items-center justify-center gap-2 bg-slate-900 text-white text-xs font-bold py-2.5 rounded-xl hover:bg-slate-800 transition-colors">
                    View <ExternalLink size={14} />
                  </a>
                  <button 
                    onClick={() => { setSelectedJob(job); setIsModalOpen(true); setJd(''); setTailoredResult(''); }}
                    className="flex-1 flex items-center justify-center gap-2 bg-blue-50 text-blue-700 text-xs font-bold py-2.5 rounded-xl hover:bg-blue-100 border border-blue-100"
                  >
                    Tailor <Sparkles size={14} />
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Tailor Modal */}
      {isModalOpen && selectedJob && (
        <div className="fixed inset-0 bg-slate-900/50 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="bg-white rounded-3xl w-full max-w-4xl max-h-[90vh] overflow-hidden flex flex-col shadow-2xl">
            <div className="p-6 border-b border-slate-100 flex justify-between items-center bg-slate-50/50">
              <div>
                <h2 className="text-xl font-bold flex items-center gap-2">
                  Tailor CV for <span className="text-blue-600">{selectedJob.company}</span>
                </h2>
                <p className="text-sm text-slate-500">{selectedJob.title}</p>
              </div>
              <button onClick={() => setIsModalOpen(false)} className="p-2 hover:bg-slate-200 rounded-full transition-colors"><X size={20} /></button>
            </div>
            
            <div className="flex-1 overflow-y-auto p-6 grid grid-cols-1 lg:grid-cols-2 gap-6">
              {/* Left: Input */}
              <div className="flex flex-col gap-4">
                <label className="text-sm font-bold text-slate-700">Paste Job Description</label>
                <textarea 
                  className="flex-1 min-h-[300px] w-full p-4 border border-slate-200 rounded-2xl focus:ring-2 focus:ring-blue-500 outline-none text-sm resize-none bg-slate-50/30"
                  placeholder="Paste the requirements, tech stack, and job details here..."
                  value={jd}
                  onChange={(e) => setJd(e.target.value)}
                />
                <button 
                  disabled={!jd || isTailoring}
                  onClick={handleTailor}
                  className="w-full bg-blue-600 text-white font-bold py-3 rounded-2xl hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2 shadow-lg shadow-blue-200 transition-all active:scale-[0.98]"
                >
                  {isTailoring ? <Loader2 className="animate-spin" size={20} /> : <><Sparkles size={20} /> Generate Tailored CV</>}
                </button>
              </div>

              {/* Right: Output */}
              <div className="flex flex-col gap-4">
                <div className="flex justify-between items-center">
                  <label className="text-sm font-bold text-slate-700">AI Tailored Content</label>
                  {tailoredResult && (
                    <button 
                      onClick={() => { navigator.clipboard.writeText(tailoredResult); alert('Copied to clipboard!'); }}
                      className="text-blue-600 hover:text-blue-700 flex items-center gap-1 text-xs font-bold"
                    >
                      <Copy size={14} /> Copy All
                    </button>
                  )}
                </div>
                <div className="flex-1 min-h-[300px] w-full p-4 border border-slate-200 rounded-2xl bg-slate-50 overflow-y-auto prose prose-sm max-w-none">
                  {tailoredResult ? (
                    <div className="whitespace-pre-wrap font-mono text-[13px]">{tailoredResult}</div>
                  ) : (
                    <div className="h-full flex flex-col items-center justify-center text-slate-400 text-center px-8">
                      <FileText size={48} className="mb-4 opacity-20" />
                      <p>Your tailored CV and cover letter will appear here after generation.</p>
                    </div>
                  )}
                </div>
              </div>
            </div>
          </div>
        </div>
      )}
    </main>
  );
}
