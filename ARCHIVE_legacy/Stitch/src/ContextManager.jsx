import React from 'react';
import { Upload, Link as LinkIcon, File, X } from 'lucide-react';

const ContextManager = () => {
    const contexts = [
        { id: 1, name: 'Metodología Pablo Meneses.pdf', type: 'file', size: '1.2 MB' },
        { id: 2, name: 'Topic Clusters 2025.md', type: 'file', size: '45 KB' },
        { id: 3, name: 'https://welaw.mx/blog-rules', type: 'url' }
    ];

    return (
        <div className="space-y-6">
            <div className="grid grid-cols-2 gap-4">
                <button className="flex flex-col items-center justify-center p-6 rounded-2xl border-2 border-dashed border-white/5 hover:border-indigo-500/30 hover:bg-indigo-500/5 transition-all group">
                    <Upload className="w-6 h-6 text-slate-500 group-hover:text-indigo-400 mb-2" />
                    <span className="text-xs font-semibold text-slate-400 group-hover:text-slate-200">Upload PDF</span>
                </button>
                <button className="flex flex-col items-center justify-center p-6 rounded-2xl border-2 border-dashed border-white/5 hover:border-indigo-500/30 hover:bg-indigo-500/5 transition-all group">
                    <LinkIcon className="w-6 h-6 text-slate-500 group-hover:text-indigo-400 mb-2" />
                    <span className="text-xs font-semibold text-slate-400 group-hover:text-slate-200">Add URL</span>
                </button>
            </div>

            <div className="space-y-2">
                <h4 className="text-[10px] font-bold text-slate-500 uppercase tracking-widest px-1">Active Context</h4>
                <div className="space-y-2">
                    {contexts.map((ctx) => (
                        <div key={ctx.id} className="flex items-center justify-between p-3 rounded-xl bg-white/5 border border-white/5 group hover:border-white/10 transition-all">
                            <div className="flex items-center gap-3">
                                <div className="p-2 rounded-lg bg-white/5">
                                    {ctx.type === 'file' ? <File className="w-4 h-4 text-indigo-400" /> : <LinkIcon className="w-4 h-4 text-violet-400" />}
                                </div>
                                <div>
                                    <p className="text-xs font-medium text-slate-200 truncate max-w-[180px]">{ctx.name}</p>
                                    {ctx.size && <p className="text-[10px] text-slate-500">{ctx.size}</p>}
                                </div>
                            </div>
                            <button className="p-1 opacity-0 group-hover:opacity-100 hover:bg-white/10 rounded transition-all">
                                <X className="w-3 h-3 text-slate-500" />
                            </button>
                        </div>
                    ))}
                </div>
            </div>
        </div>
    );
};

export default ContextManager;
