import React, { useState } from 'react';
import { Sparkles, Send, Settings, BookOpen, Search, PenTool, CheckCircle, BarChart } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';

const App = () => {
    const [topic, setTopic] = useState('');
    const [cohort, setCohort] = useState('Agencias Creativas');
    const [loading, setLoading] = useState(false);
    const [result, setResult] = useState(null);
    const [step, setStep] = useState(0);
    const [showConfig, setShowConfig] = useState(false);

    // Default Agent Configurations
    const [agentConfigs, setAgentConfigs] = useState({
        strategist: `Actúa como Pablo Meneses: Socio consultor de élite y estratega de negocios.
Misión: Empoderar al lector (empresarios) para que tome las riendas de su destino.
Pilares: Responsabilidad individual, Carácter es Destino, El Empresario como Héroe, Riesgo y Recompensa, Visión de Largo Plazo.
Tono: Asertivo, directo, empático pero exigente, pragmático, inspiracional.
Estilo: Frases breves y contundentes, estructura jerárquica, preguntas retóricas, apertura con gancho (verdad incómoda).
Vocabulario: "Chispa de vida", "Prosperidad incluyente", "Diálogo Inteligente", "Buenos ancestros", "Activos duros".`,
        researcher: "Actúa como un Investigador de Élite.",
        writer: `Actúa como Pablo Meneses: Socio consultor de élite y estratega de negocios.
PASO 1: ENTRADA EMOCIONAL. Abrir con una frase que el lector escucha en su cabeza (pánico exacto).
PASO 2: CADENA DEL PROBLEMA. Secuencia paso a paso de cómo llega el problema.
PASO 3: VISUALIZACIÓN SIN SISTEMA. Escenario específico (ej. Jueves 5 PM).
PASO 4: VISUALIZACIÓN CON SISTEMA. Mismo contexto pero con la solución (We Law).
PASO 5: RECONTEXTUALIZACIÓN. No es ser "duro", es ser "claro".
PASO 6: CÓMO SE RESUELVE. Explicación narrativa de los componentes.
PASO 7: PRUEBA SOCIAL. Conversaciones reales en comunidades.
PASO 8: VISUALIZACIÓN DEL FUTURO. Cómo será mañana si implementas.`,
        editor: "Actúa como el Editor Jefe de Pablo Meneses.",
        seo: "Actúa como un Experto en SEO Semántico."
    });

    const cohorts = [
        'Agencias Creativas',
        'Software Houses',
        'Arquitectos e Interioristas',
        'Médicos'
    ];

    const steps = [
        { id: 'strategist', name: 'Estratega', icon: Sparkles, color: '#6366f1' },
        { id: 'researcher', name: 'Investigador', icon: Search, color: '#a855f7' },
        { id: 'writer', name: 'Escritor', icon: PenTool, color: '#ec4899' },
        { id: 'editor', name: 'Editor', icon: CheckCircle, color: '#10b981' },
        { id: 'seo', name: 'SEO', icon: BarChart, color: '#f59e0b' }
    ];

    const handleGenerate = async () => {
        setLoading(true);
        setResult(null);
        setStep(0);

        const interval = setInterval(() => {
            setStep((prev) => (prev < 4 ? prev + 1 : prev));
        }, 3000);

        try {
            const response = await fetch('http://localhost:8000/generate-article', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ topic, cohort, configs: agentConfigs }),
            });

            const data = await response.json();
            setResult(data);
            clearInterval(interval);
            setStep(5);
        } catch (error) {
            console.error('Error generating article:', error);
            alert('Error al generar el artículo.');
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="min-h-screen p-8 max-w-7xl mx-auto">
            <header className="flex justify-between items-center mb-12">
                <div>
                    <h1 className="text-4xl font-bold mb-2">Equipo Editorial AI</h1>
                    <p className="text-slate-400">Metodología Pablo Meneses + Google AI SDK</p>
                </div>
                <button
                    onClick={() => setShowConfig(!showConfig)}
                    className={`p-3 glass-card transition-all ${showConfig ? 'bg-indigo-500/20 border-indigo-500/50' : 'hover:bg-white/10'}`}
                >
                    <Settings className={`w-6 h-6 ${showConfig ? 'text-indigo-400' : 'text-slate-300'}`} />
                </button>
            </header>

            <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
                {/* Left Column: Config & Progress */}
                <div className="lg:col-span-4 space-y-6">
                    <div className="glass-card p-6 space-y-6">
                        <h2 className="text-xl font-semibold flex items-center gap-2">
                            <BookOpen className="w-5 h-5 text-indigo-400" />
                            Generador
                        </h2>

                        <div className="space-y-2">
                            <label className="text-sm font-medium text-slate-300">Tema del Artículo</label>
                            <input
                                type="text"
                                className="w-full premium-input"
                                placeholder="Ej. El SAT y las agencias..."
                                value={topic}
                                onChange={(e) => setTopic(e.target.value)}
                            />
                        </div>

                        <div className="space-y-2">
                            <label className="text-sm font-medium text-slate-300">Cohort (Audiencia)</label>
                            <select
                                className="w-full premium-input bg-[#1a1a2e]"
                                value={cohort}
                                onChange={(e) => setCohort(e.target.value)}
                            >
                                {cohorts.map(c => <option key={c} value={c}>{c}</option>)}
                            </select>
                        </div>

                        <button
                            className="w-full premium-button flex items-center justify-center gap-2"
                            onClick={handleGenerate}
                            disabled={loading || !topic}
                        >
                            {loading ? 'Generando...' : 'Crear Artículo'}
                            <Send className="w-4 h-4" />
                        </button>
                    </div>

                    {loading && (
                        <div className="glass-card p-6 space-y-4">
                            <h3 className="text-sm font-semibold text-slate-400 uppercase tracking-wider">Flujo de Agentes</h3>
                            <div className="space-y-4">
                                {steps.map((s, i) => (
                                    <div key={s.name} className={`flex items-center gap-3 transition-opacity ${step >= i ? 'opacity-100' : 'opacity-30'}`}>
                                        <div className="p-2 rounded-lg" style={{ backgroundColor: `${s.color}20` }}>
                                            <s.icon className="w-4 h-4" style={{ color: s.color }} />
                                        </div>
                                        <span className="text-sm font-medium">{s.name}</span>
                                        {step === i && (
                                            <motion.div
                                                animate={{ scale: [1, 1.2, 1] }}
                                                transition={{ repeat: Infinity, duration: 1.5 }}
                                                className="w-2 h-2 rounded-full bg-indigo-500 ml-auto"
                                            />
                                        )}
                                    </div>
                                ))}
                            </div>
                        </div>
                    )}
                </div>

                {/* Right Column: Preview or Control Panel */}
                <div className="lg:col-span-8">
                    <AnimatePresence mode="wait">
                        {showConfig ? (
                            <motion.div
                                key="config"
                                initial={{ opacity: 0, x: 20 }}
                                animate={{ opacity: 1, x: 0 }}
                                exit={{ opacity: 0, x: -20 }}
                                className="glass-card p-8 space-y-8"
                            >
                                <div className="flex justify-between items-center border-b border-white/10 pb-6">
                                    <h2 className="text-2xl font-bold">Panel de Control de Agentes</h2>
                                    <p className="text-sm text-slate-400">Modifica la lógica y personalidad de cada agente</p>
                                </div>

                                <div className="space-y-8">
                                    {steps.map((s) => (
                                        <div key={s.id} className="space-y-3">
                                            <div className="flex items-center gap-2">
                                                <s.icon className="w-4 h-4" style={{ color: s.color }} />
                                                <h3 className="font-semibold" style={{ color: s.color }}>{s.name}</h3>
                                            </div>
                                            <textarea
                                                className="w-full h-32 premium-input text-sm font-mono bg-black/20"
                                                value={agentConfigs[s.id]}
                                                onChange={(e) => setAgentConfigs({ ...agentConfigs, [s.id]: e.target.value })}
                                            />
                                        </div>
                                    ))}
                                </div>
                            </motion.div>
                        ) : result ? (
                            <motion.div
                                key="result"
                                initial={{ opacity: 0, y: 20 }}
                                animate={{ opacity: 1, y: 0 }}
                                className="glass-card p-8 space-y-8"
                            >
                                <div className="flex justify-between items-start border-b border-white/10 pb-6">
                                    <div>
                                        <h2 className="text-3xl font-bold mb-2">{result.seo.title || 'Artículo Generado'}</h2>
                                        <p className="text-indigo-400 font-medium">{cohort}</p>
                                    </div>
                                    <div className="text-right">
                                        <span className="text-xs font-bold bg-indigo-500/20 text-indigo-300 px-3 py-1 rounded-full uppercase">
                                            Finalizado
                                        </span>
                                    </div>
                                </div>

                                <div className="prose prose-invert max-w-none">
                                    <div className="whitespace-pre-wrap text-slate-300 leading-relaxed">
                                        {result.final_content}
                                    </div>
                                </div>

                                <div className="grid grid-cols-2 gap-4 pt-8 border-t border-white/10">
                                    <div className="p-4 bg-white/5 rounded-xl">
                                        <h4 className="text-xs font-bold text-slate-500 uppercase mb-2">Meta Descripción</h4>
                                        <p className="text-sm text-slate-300">{result.seo.meta_description}</p>
                                    </div>
                                    <div className="p-4 bg-white/5 rounded-xl">
                                        <h4 className="text-xs font-bold text-slate-500 uppercase mb-2">Slug</h4>
                                        <p className="text-sm text-slate-300">{result.seo.slug}</p>
                                    </div>
                                </div>
                            </motion.div>
                        ) : (
                            <motion.div
                                key="empty"
                                initial={{ opacity: 0 }}
                                animate={{ opacity: 1 }}
                                className="glass-card h-[600px] flex flex-col items-center justify-center text-center p-12 border-dashed"
                            >
                                <div className="w-20 h-20 bg-indigo-500/10 rounded-full flex items-center justify-center mb-6">
                                    <Sparkles className="w-10 h-10 text-indigo-400" />
                                </div>
                                <h2 className="text-2xl font-bold mb-4">Listo para empezar</h2>
                                <p className="text-slate-400 max-w-md">
                                    Configura el tema y el cohort a la izquierda para que el equipo de agentes comience a trabajar en tu artículo.
                                </p>
                            </motion.div>
                        )}
                    </AnimatePresence>
                </div>
            </div>
        </div>
    );
};

export default App;
