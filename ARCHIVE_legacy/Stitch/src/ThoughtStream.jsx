import React from 'react';

const ThoughtStream = ({ logs }) => {
    const getLogColor = (type) => {
        switch (type) {
            case 'system': return 'text-indigo-400';
            case 'error': return 'text-red-400';
            case 'strategy': return 'text-blue-400';
            case 'research': return 'text-purple-400';
            case 'production': return 'text-pink-400';
            case 'seo': return 'text-amber-400';
            default: return 'text-slate-400';
        }
    };

    return (
        <div className="space-y-1 font-mono text-[11px]">
            {logs.map((log, i) => (
                <div key={i} className="flex gap-3 py-0.5 group">
                    <span className="text-slate-600 flex-shrink-0">[{new Date().toLocaleTimeString()}]</span>
                    <span className={`flex-shrink-0 font-bold ${getLogColor(log.type)}`}>
                        {(log.type || 'SYSTEM').toUpperCase()}
                    </span>
                    <span className={`transition-colors ${log.message.includes('[Methodology]')
                        ? 'text-indigo-300 font-semibold'
                        : 'text-slate-400 group-hover:text-slate-200'
                        }`}>
                        {log.message}
                    </span>
                </div>
            ))}
        </div>
    );
};

export default ThoughtStream;
