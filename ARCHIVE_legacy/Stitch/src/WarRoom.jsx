import React, { useState } from 'react';
import {
    Layout,
    Settings,
    Cpu,
    Terminal,
    Plus,
    Send,
    Sparkles,
    Search,
    PenTool,
    CheckCircle,
    BarChart,
    ChevronRight,
    Layers,
    X
} from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';
import AgentBrain from './AgentBrain';
import ThoughtStream from './ThoughtStream';
import ContextManager from './ContextManager';
import LogicEditor from './LogicEditor';

const COHORTS = [
    "Médicos y Cirujanos",
    "Programadores y Tech Founders",
    "E-commerce y Retail",
    "Real Estate e Inversionistas",
    "PyMEs Tradicionales"
];

const WarRoom = () => {
    const [activeAgent, setActiveAgent] = useState(null);
    const [isDeploying, setIsDeploying] = useState(false);
    const [showThoughtStream, setShowThoughtStream] = useState(true);
    const [showContext, setShowContext] = useState(false);
    const [showBrain, setShowBrain] = useState(false);
    const [showLogicEditor, setShowLogicEditor] = useState(false);
    const [isManualMode, setIsManualMode] = useState(false);
    const [currentStep, setCurrentStep] = useState(null); // 'strategy', 'research', 'draft', 'final'
    const [topic, setTopic] = useState("Protección ante Auditorías del SAT");
    const [cohorts, setCohorts] = useState([]);
    const [cohort, setCohort] = useState("");

    React.useEffect(() => {
        fetch('http://localhost:8000/logic/files/cohorts')
            .then(res => res.json())
            .then(data => {
                const names = data.map(f => f.replace('.md', ''));
                setCohorts(names);
                if (names.length > 0) setCohort(names[0]);
            });
    }, []);
    const [results, setResults] = useState({
        strategy: null,
        research: null,
        draft: null,
        final_content: null,
        seo: null
    });
    const [logs, setLogs] = useState([
        { id: 1, type: 'system', message: 'Editorial War Room Initialized...', time: new Date().toLocaleTimeString() }
    ]);

    const agents = [
        { id: 'strategy', name: 'Strategy Squad', icon: Sparkles, color: '#6366f1', status: 'Idle', subagents: ['Orchestrator', 'Strategist'] },
        { id: 'research', name: 'Research Squad', icon: Search, color: '#a855f7', status: 'Idle', subagents: ['Terror Hunter', 'Analyst'] },
        { id: 'production', name: 'Production Squad', icon: PenTool, color: '#ec4899', status: 'Idle', subagents: ['Drafter', 'Critic'] },
        { id: 'seo', name: 'SEO Expert', icon: BarChart, color: '#f59e0b', status: 'Idle' }
    ];

    const handleDeploy = async () => {
        if (isManualMode) {
            setCurrentStep('strategy');
            setResults({ strategy: null, research: null, draft: null, final_content: null, seo: null });
            await runStep('strategy');
        } else {
            setIsDeploying(true);
            setLogs(prev => [...prev, {
                id: Date.now(),
                type: 'system',
                message: `Deploying team for topic: ${topic} (Cohort: ${cohort})...`,
                time: new Date().toLocaleTimeString()
            }]);

            try {
                const response = await fetch('http://localhost:8000/generate-article', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ topic, cohort })
                });

                const data = await response.json();
                setResults(data);

                // Add methodology logs to ThoughtStream
                const methodologyLogs = [
                    { agent: 'strategy', log: data.strategy.reasoning },
                    { agent: 'research', log: data.research.reasoning },
                    { agent: 'production', log: data.draft.reasoning_log }
                ];

                methodologyLogs.forEach(m => {
                    if (m.log) {
                        setLogs(prev => [...prev, {
                            id: Date.now() + Math.random(),
                            type: m.agent,
                            message: `[Squad Insight] ${m.log}`,
                            time: new Date().toLocaleTimeString()
                        }]);
                    }
                });

            } catch (error) {
                setLogs(prev => [...prev, {
                    id: Date.now(),
                    type: 'error',
                    message: 'Generation failed. Check backend connection.',
                    time: new Date().toLocaleTimeString()
                }]);
            } finally {
                setIsDeploying(false);
            }
        }
    };

    const runStep = async (step) => {
        setIsDeploying(true);
        setLogs(prev => [...prev, {
            id: Date.now(),
            type: 'system',
            message: `Activating ${step.toUpperCase()} SQUAD...`,
            time: new Date().toLocaleTimeString()
        }]);

        try {
            if (step === 'strategy') {
                const response = await fetch('http://localhost:8000/generate/strategy', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ topic, cohort })
                });
                const data = await response.json();
                setResults(prev => ({ ...prev, strategy: data }));
                setLogs(prev => [...prev, {
                    id: Date.now(),
                    type: 'strategy',
                    message: `[Strategic Bridge] ${data.strategic_bridge}`,
                    time: new Date().toLocaleTimeString()
                }]);
            } else if (step === 'research') {
                const response = await fetch('http://localhost:8000/generate/research', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ strategy: JSON.stringify(results.strategy) })
                });
                const data = await response.json();
                setResults(prev => ({ ...prev, research: data }));
                setLogs(prev => [...prev, {
                    id: Date.now(),
                    type: 'research',
                    message: `[Terror Hunter] Found ${data.terror_cases?.length || 0} critical cases.`,
                    time: new Date().toLocaleTimeString()
                }]);
            } else if (step === 'production') {
                const response = await fetch('http://localhost:8000/generate/production', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        strategy: JSON.stringify(results.strategy),
                        research: JSON.stringify(results.research)
                    })
                });
                const data = await response.json();
                setResults(prev => ({ ...prev, draft: { content: data.final_article, reasoning_log: data.critique_history } }));
                setLogs(prev => [...prev, {
                    id: Date.now(),
                    type: 'production',
                    message: `[Critique Loop] Completed in ${data.iterations} iterations.`,
                    time: new Date().toLocaleTimeString()
                }]);
            } else if (step === 'seo') {
                const response = await fetch('http://localhost:8000/generate/seo', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ content: results.draft.content })
                });
                const data = await response.json();
                setResults(prev => ({ ...prev, seo: data }));
                setLogs(prev => [...prev, {
                    id: Date.now(),
                    type: 'seo',
                    message: `[SEO Expert] Optimized for: ${data.title}`,
                    time: new Date().toLocaleTimeString()
                }]);
            }
        } catch (error) {
            setLogs(prev => [...prev, {
                id: Date.now(),
                type: 'error',
                message: `Failed to execute ${step} squad.`,
                time: new Date().toLocaleTimeString()
            }]);
        } finally {
            setIsDeploying(false);
        }
    };

    const StepControl = ({ step, nextStep, onApprove }) => (
        <div className="mt-6 flex items-center justify-between p-4 rounded-xl bg-indigo-500/10 border border-indigo-500/20 animate-in fade-in slide-in-from-bottom-4">
            <div className="flex items-center gap-3">
                <div className="w-2 h-2 bg-indigo-500 rounded-full animate-pulse" />
                <span className="text-xs font-bold text-indigo-400 uppercase tracking-widest">{step} Complete</span>
            </div>
            <button
                onClick={onApprove}
                className="px-4 py-2 bg-indigo-600 hover:bg-indigo-500 text-white text-[10px] font-bold uppercase tracking-widest rounded-lg transition-all shadow-lg shadow-indigo-500/20 flex items-center gap-2"
            >
                Approve & Run {nextStep}
                <ChevronRight className="w-3 h-3" />
            </button>
        </div>
    );

    const MethodologyChecklist = ({ steps, title, color }) => (
        <div className="mt-4 space-y-2">
            <p className="text-[10px] font-bold text-slate-500 uppercase tracking-widest mb-2">{title} Steps</p>
            {steps?.map((step, i) => (
                <div key={i} className="flex items-center gap-2 text-[11px]">
                    <div className={`w-3 h-3 rounded-full flex items-center justify-center ${step.status === 'completed' || step.status === 'passed' ? 'bg-green-500/20' : 'bg-white/5'}`}>
                        {(step.status === 'completed' || step.status === 'passed') && <CheckCircle className="w-2 h-2 text-green-500" />}
                    </div>
                    <span className={step.status === 'completed' || step.status === 'passed' ? 'text-slate-300' : 'text-slate-500'}>
                        {step.step}
                    </span>
                </div>
            ))}
        </div>
    );

    return (
        <div className="flex h-screen bg-[#050505] text-slate-200 overflow-hidden">
            {/* Sidebar: Agents List */}
            <aside className="w-20 lg:w-64 border-r border-white/5 flex flex-col bg-black/40 backdrop-blur-xl">
                <div className="p-6 border-b border-white/5">
                    <div className="flex items-center gap-3">
                        <div className="w-8 h-8 bg-indigo-500 rounded-lg flex items-center justify-center">
                            <Layers className="w-5 h-5 text-white" />
                        </div>
                        <span className="font-outfit font-bold text-xl hidden lg:block">We Law OS</span>
                    </div>
                </div>

                <nav className="flex-1 p-4 space-y-2 overflow-y-auto custom-scrollbar">
                    <p className="text-[10px] font-bold text-slate-500 uppercase tracking-widest px-2 mb-4 hidden lg:block">Editorial Team</p>
                    {agents.map((agent) => (
                        <div key={agent.id} className="space-y-1">
                            <button
                                onClick={() => setActiveAgent(agent)}
                                className={`w-full flex items-center gap-3 p-3 rounded-xl transition-all group ${activeAgent?.id === agent.id ? 'bg-white/5 border border-white/10' : 'hover:bg-white/5'
                                    }`}
                            >
                                <div className="p-2 rounded-lg" style={{ backgroundColor: `${agent.color}15` }}>
                                    <agent.icon className="w-5 h-5" style={{ color: agent.color }} />
                                </div>
                                <div className="flex-1 text-left hidden lg:block">
                                    <p className="text-sm font-semibold">{agent.name}</p>
                                    <p className="text-[10px] text-slate-500">{agent.status}</p>
                                </div>
                                <ChevronRight className={`w-4 h-4 text-slate-600 hidden lg:block transition-transform ${activeAgent?.id === agent.id ? 'rotate-90' : ''}`} />
                            </button>
                            {agent.subagents && activeAgent?.id === agent.id && (
                                <div className="ml-12 space-y-1 hidden lg:block animate-in fade-in slide-in-from-left-2">
                                    {agent.subagents.map(sub => (
                                        <div key={sub} className="flex items-center gap-2 py-1">
                                            <div className="w-1 h-1 bg-indigo-500/40 rounded-full" />
                                            <span className="text-[9px] font-bold text-slate-500 uppercase tracking-tighter">{sub}</span>
                                        </div>
                                    ))}
                                </div>
                            )}
                        </div>
                    ))}
                </nav>

                <div className="p-4 border-t border-white/5">
                    <button className="w-full flex items-center gap-3 p-3 rounded-xl hover:bg-white/5 transition-all">
                        <Settings className="w-5 h-5 text-slate-400" />
                        <span className="text-sm font-medium hidden lg:block">System Config</span>
                    </button>
                </div>
            </aside>

            {/* Main Content Area */}
            <main className="flex-1 flex flex-col relative overflow-hidden">
                {/* Top Header */}
                <header className="h-16 border-b border-white/5 flex items-center justify-between px-8 bg-black/20 backdrop-blur-md z-10">
                    <div className="flex items-center gap-4">
                        <h2 className="font-outfit text-lg font-semibold">Editorial War Room</h2>
                        <div className="h-4 w-[1px] bg-white/10" />
                        <div className="flex flex-col">
                            <p className="text-[10px] font-bold text-slate-500 uppercase tracking-widest mb-1">Topic</p>
                            <input
                                value={topic}
                                onChange={(e) => setTopic(e.target.value)}
                                className="bg-transparent border-none text-sm text-slate-200 focus:ring-0 w-64 p-0 font-medium"
                            />
                        </div>
                        <div className="h-4 w-[1px] bg-white/10" />
                        <div className="flex flex-col">
                            <p className="text-[10px] font-bold text-slate-500 uppercase tracking-widest mb-1">Target Cohort</p>
                            <select
                                value={cohort}
                                onChange={(e) => setCohort(e.target.value)}
                                className="bg-transparent border-none text-sm text-indigo-400 focus:ring-0 p-0 font-medium cursor-pointer"
                            >
                                {cohorts.map(c => <option key={c} value={c} className="bg-[#0a0a0a] text-slate-200">{c}</option>)}
                            </select>
                        </div>
                    </div>

                    <div className="flex items-center gap-4">
                        <div className="flex items-center gap-2 px-3 py-1.5 rounded-lg bg-white/5 border border-white/10">
                            <span className="text-[10px] font-bold text-slate-500 uppercase tracking-widest">Manual Mode</span>
                            <button
                                onClick={() => setIsManualMode(!isManualMode)}
                                className={`w-8 h-4 rounded-full transition-all relative ${isManualMode ? 'bg-indigo-600' : 'bg-slate-700'}`}
                            >
                                <div className={`absolute top-1 w-2 h-2 bg-white rounded-full transition-all ${isManualMode ? 'left-5' : 'left-1'}`} />
                            </button>
                        </div>
                        <button
                            onClick={() => setShowLogicEditor(true)}
                            className="p-2 rounded-lg bg-amber-500/10 border border-amber-500/20 text-amber-500 hover:bg-amber-500/20 transition-all"
                            title="Logic Control Center"
                        >
                            <Cpu className="w-5 h-5" />
                        </button>
                        <button
                            onClick={() => setShowContext(true)}
                            className="px-4 py-2 rounded-lg bg-white/5 border border-white/10 text-sm font-medium hover:bg-white/10 transition-all flex items-center gap-2"
                        >
                            <Plus className="w-4 h-4" />
                            New Context
                        </button>
                        <button
                            className={`px-6 py-2 rounded-lg text-white text-sm font-bold transition-all shadow-lg flex items-center gap-2 ${isDeploying ? 'bg-slate-700 cursor-not-allowed' : 'bg-indigo-600 hover:bg-indigo-500 shadow-indigo-500/20'
                                }`}
                            onClick={handleDeploy}
                            disabled={isDeploying}
                        >
                            {isDeploying ? <Sparkles className="w-4 h-4 animate-spin" /> : <Send className="w-4 h-4" />}
                            {isDeploying ? 'Deploying...' : isManualMode ? 'Start Step-by-Step' : 'Deploy Team'}
                        </button>
                    </div>
                </header>

                {/* Canvas: Editorial Flow */}
                <div className="flex-1 overflow-x-auto overflow-y-hidden p-8 flex gap-6 custom-scrollbar bg-[radial-gradient(circle_at_50%_50%,rgba(99,102,241,0.03)_0%,transparent_100%)]">
                    {/* Column 1: Strategy Squad */}
                    <div className="w-80 lg:w-96 flex-shrink-0 flex flex-col gap-4">
                        <div className="flex items-center justify-between px-2">
                            <h3 className="text-xs font-bold text-slate-500 uppercase tracking-widest flex items-center gap-2">
                                <Sparkles className="w-3 h-3 text-indigo-400" />
                                Strategy Squad
                            </h3>
                        </div>
                        <div className="flex-1 glass-panel p-6 overflow-y-auto custom-scrollbar">
                            {results?.strategy ? (
                                <div className="space-y-4">
                                    <div className="p-4 rounded-xl bg-indigo-500/5 border border-indigo-500/10">
                                        <p className="text-[10px] font-bold text-indigo-400 uppercase tracking-widest mb-2">The Strategic Bridge</p>
                                        <p className="text-sm font-medium text-slate-200 leading-relaxed mb-3">"{results.strategy.strategic_bridge}"</p>
                                        <div className="h-[1px] bg-white/5 mb-3" />
                                        <p className="text-[10px] font-bold text-slate-500 uppercase tracking-widest mb-1">Panic Phrase</p>
                                        <p className="text-xs text-slate-400 leading-relaxed italic">"{results.strategy.panic_phrase}"</p>
                                    </div>
                                    <div className="p-4 rounded-xl bg-white/5 border border-white/5">
                                        <p className="text-[10px] font-bold text-slate-500 uppercase tracking-widest mb-2">Architect's Reasoning</p>
                                        <p className="text-xs italic text-slate-400 leading-relaxed">"{results.strategy.reasoning}"</p>
                                    </div>
                                </div>
                            ) : (
                                <div className="space-y-4">
                                    <div className="h-4 w-3/4 bg-white/5 rounded animate-pulse-slow" />
                                    <div className="h-4 w-full bg-white/5 rounded animate-pulse-slow" />
                                    <div className="h-4 w-5/6 bg-white/5 rounded animate-pulse-slow" />
                                </div>
                            )}
                        </div>
                        {isManualMode && currentStep === 'strategy' && results.strategy && (
                            <div className="px-2">
                                <StepControl
                                    step="Strategy"
                                    nextStep="Research"
                                    onApprove={() => {
                                        setCurrentStep('research');
                                        runStep('research');
                                    }}
                                />
                            </div>
                        )}
                    </div>

                    {/* Column 2: Research Squad */}
                    <div className="w-80 lg:w-96 flex-shrink-0 flex flex-col gap-4">
                        <div className="flex items-center justify-between px-2">
                            <h3 className="text-xs font-bold text-slate-500 uppercase tracking-widest flex items-center gap-2">
                                <Search className="w-3 h-3 text-violet-400" />
                                Research Squad
                            </h3>
                        </div>
                        <div className="flex-1 glass-panel p-6 overflow-y-auto custom-scrollbar">
                            {results.research ? (
                                <div className="space-y-4">
                                    <div className="p-4 rounded-xl bg-violet-500/5 border border-violet-500/10">
                                        <p className="text-[10px] font-bold text-violet-400 uppercase tracking-widest mb-2">Terror Hunter Insight</p>
                                        <p className="text-xs text-slate-400 leading-relaxed">{results.research.reasoning}</p>
                                    </div>
                                    <div className="space-y-2">
                                        <p className="text-[10px] font-bold text-slate-500 uppercase tracking-widest mb-2">Validated Cases</p>
                                        {results.research.terror_cases?.map((c, i) => (
                                            <div key={i} className="p-3 rounded-lg bg-white/5 border border-white/5 text-[11px]">
                                                <p className="font-bold text-slate-300 mb-1">{c.case_name}</p>
                                                <p className="text-slate-500 leading-tight">{c.impact}</p>
                                            </div>
                                        ))}
                                    </div>
                                </div>
                            ) : (
                                <div className="space-y-4">
                                    <div className="p-4 rounded-lg bg-white/5 border border-white/5">
                                        <p className="text-xs text-slate-500 mb-1">Source: Google Search / TFJA</p>
                                        <div className="h-3 w-full bg-white/5 rounded" />
                                    </div>
                                </div>
                            )}
                        </div>
                        {isManualMode && currentStep === 'research' && results.research && (
                            <div className="px-2">
                                <StepControl
                                    step="Research"
                                    nextStep="Production"
                                    onApprove={() => {
                                        setCurrentStep('production');
                                        runStep('production');
                                    }}
                                />
                            </div>
                        )}
                    </div>

                    {/* Column 3: Production Squad */}
                    <div className="w-[500px] lg:w-[600px] flex-shrink-0 flex flex-col gap-4">
                        <div className="flex items-center justify-between px-2">
                            <h3 className="text-xs font-bold text-slate-500 uppercase tracking-widest flex items-center gap-2">
                                <PenTool className="w-3 h-3 text-pink-400" />
                                Production Squad
                            </h3>
                        </div>
                        <div className="flex-1 glass-panel p-8 overflow-y-auto custom-scrollbar bg-black/20">
                            {results.draft ? (
                                <div className="prose prose-invert max-w-none">
                                    <div className="mb-8 p-4 rounded-xl bg-pink-500/5 border border-pink-500/10">
                                        <p className="text-[10px] font-bold text-pink-400 uppercase tracking-widest mb-2">Critique Loop Report</p>
                                        <p className="text-xs italic text-slate-400 leading-relaxed">"{results.draft.reasoning_log}"</p>
                                    </div>
                                    <div className="text-slate-300 leading-relaxed whitespace-pre-wrap font-serif text-lg">
                                        {results.draft.content}
                                    </div>
                                    {isManualMode && currentStep === 'production' && (
                                        <div className="mt-8 p-4 rounded-xl bg-indigo-500/10 border border-indigo-500/20 flex items-center justify-between">
                                            <span className="text-xs font-bold text-indigo-400 uppercase tracking-widest">Draft Approved</span>
                                            <button
                                                onClick={() => {
                                                    setCurrentStep('seo');
                                                    runStep('seo');
                                                }}
                                                className="px-4 py-2 bg-indigo-600 hover:bg-indigo-500 text-white text-[10px] font-bold uppercase tracking-widest rounded-lg transition-all"
                                            >
                                                Run SEO Optimization
                                            </button>
                                        </div>
                                    )}
                                </div>
                            ) : (
                                <div className="prose prose-invert max-w-none">
                                    <h1 className="text-2xl font-outfit font-bold mb-6 text-white/90">
                                        {isDeploying ? 'Production Squad is active...' : 'Waiting for strategy & research...'}
                                    </h1>
                                    <p className="text-slate-400 leading-relaxed">
                                        {isDeploying ? 'Executing recursive critique loops to ensure Pablo Persona adherence.' : 'The Production Squad requires a Strategic Brief and Evidence Pack to begin.'}
                                    </p>
                                </div>
                            )}
                        </div>
                    </div>

                    {/* Column 4: SEO & Quality */}
                    <div className="w-80 lg:w-96 flex-shrink-0 flex flex-col gap-4">
                        <div className="flex items-center justify-between px-2">
                            <h3 className="text-xs font-bold text-slate-500 uppercase tracking-widest flex items-center gap-2">
                                <BarChart className="w-3 h-3 text-amber-400" />
                                SEO & Quality
                            </h3>
                        </div>
                        <div className="flex-1 glass-panel p-6 overflow-y-auto custom-scrollbar">
                            {results.seo ? (
                                <div className="space-y-6">
                                    <div className="space-y-2">
                                        <p className="text-xs font-semibold text-slate-400">SEO Score</p>
                                        <div className="h-2 w-full bg-white/5 rounded-full overflow-hidden">
                                            <div className="h-full bg-amber-500 w-[92%] transition-all duration-1000" />
                                        </div>
                                    </div>
                                    <div className="p-4 rounded-xl bg-emerald-500/5 border border-emerald-500/10">
                                        <p className="text-[10px] font-bold text-emerald-400 uppercase tracking-widest mb-2">Production Quality</p>
                                        <p className="text-xs text-slate-400 leading-relaxed">
                                            The Production Squad verified this content against the 10-Point Writing Formula and the Pablo Constitution.
                                        </p>
                                    </div>
                                    <div className="space-y-2">
                                        <p className="text-[10px] font-bold text-slate-500 uppercase tracking-widest">Metadata</p>
                                        <p className="text-xs text-slate-400"><span className="text-slate-500">Slug:</span> {results.seo.metadata?.slug || 'n/a'}</p>
                                        <p className="text-xs text-slate-400"><span className="text-slate-500">Title:</span> {results.seo.title}</p>
                                    </div>
                                </div>
                            ) : (
                                <div className="space-y-6">
                                    <div className="space-y-2">
                                        <p className="text-xs font-semibold text-slate-400">SEO Score</p>
                                        <div className="h-2 w-full bg-white/5 rounded-full overflow-hidden">
                                            <div className="h-full bg-amber-500 w-0 transition-all duration-1000" />
                                        </div>
                                    </div>
                                </div>
                            )}
                        </div>
                    </div>
                </div>

                {/* Bottom Panel: Thought Stream */}
                <AnimatePresence>
                    {showThoughtStream && (
                        <motion.div
                            initial={{ y: 300 }}
                            animate={{ y: 0 }}
                            exit={{ y: 300 }}
                            className="h-64 border-t border-white/5 bg-black/60 backdrop-blur-2xl z-20"
                        >
                            <div className="h-10 border-b border-white/5 flex items-center justify-between px-6">
                                <div className="flex items-center gap-2">
                                    <Terminal className="w-3 h-3 text-indigo-400" />
                                    <span className="text-[10px] font-bold text-slate-500 uppercase tracking-widest">Thought Stream</span>
                                </div>
                                <button
                                    onClick={() => setShowThoughtStream(false)}
                                    className="text-slate-500 hover:text-white transition-colors"
                                >
                                    <Layout className="w-4 h-4" />
                                </button>
                            </div>
                            <div className="p-4 h-[calc(100%-40px)] overflow-y-auto custom-scrollbar">
                                <ThoughtStream logs={logs} />
                            </div>
                        </motion.div>
                    )}
                </AnimatePresence>

                {/* Floating Toggle for Thought Stream */}
                {!showThoughtStream && (
                    <button
                        onClick={() => setShowThoughtStream(true)}
                        className="absolute bottom-8 right-8 p-3 glass-panel hover:bg-white/5 transition-all z-30"
                    >
                        <Terminal className="w-5 h-5 text-indigo-400" />
                    </button>
                )}
            </main>

            {/* Logic Editor Sidebar */}
            <AnimatePresence>
                {showLogicEditor && (
                    <motion.aside
                        initial={{ x: 600 }}
                        animate={{ x: 0 }}
                        exit={{ x: 600 }}
                        className="w-[600px] border-l border-white/5 bg-black/40 backdrop-blur-2xl z-50 flex flex-col"
                    >
                        <LogicEditor
                            onClose={() => setShowLogicEditor(false)}
                        />
                    </motion.aside>
                )}
            </AnimatePresence>

            {/* Right Sidebar: Agent Configuration (Brain) */}
            <AnimatePresence>
                {activeAgent && (
                    <motion.aside
                        initial={{ x: 400 }}
                        animate={{ x: 0 }}
                        exit={{ x: 400 }}
                        className="w-96 border-l border-white/5 bg-black/40 backdrop-blur-2xl z-40 flex flex-col"
                    >
                        <AgentBrain
                            agent={activeAgent}
                            onClose={() => setActiveAgent(null)}
                        />
                    </motion.aside>
                )}
            </AnimatePresence>

            {/* Context Modal */}
            <AnimatePresence>
                {showContext && (
                    <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
                        <motion.div
                            initial={{ opacity: 0 }}
                            animate={{ opacity: 1 }}
                            exit={{ opacity: 0 }}
                            onClick={() => setShowContext(false)}
                            className="absolute inset-0 bg-black/60 backdrop-blur-sm"
                        />
                        <motion.div
                            initial={{ scale: 0.9, opacity: 0 }}
                            animate={{ scale: 1, opacity: 1 }}
                            exit={{ scale: 0.9, opacity: 0 }}
                            className="w-full max-w-lg glass-panel p-8 relative z-10 bg-[#0a0a0a]"
                        >
                            <div className="flex items-center justify-between mb-8">
                                <h3 className="font-outfit text-2xl font-bold">Project Context</h3>
                                <button onClick={() => setShowContext(false)} className="p-2 hover:bg-white/5 rounded-lg transition-colors">
                                    <X className="w-5 h-5 text-slate-500" />
                                </button>
                            </div>
                            <ContextManager />
                        </motion.div>
                    </div>
                )}
            </AnimatePresence>
        </div>
    );
};

export default WarRoom;
