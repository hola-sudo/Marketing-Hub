import React, { useState } from 'react';
import { X, Cpu, Sliders, FileText, Globe, Code, Database, Save, Sparkles } from 'lucide-react';

const AGENT_PERSONAS = {
    strategist: `Actúa como Pablo Meneses: Socio consultor de élite.
Misión: Empoderar al lector para que tome las riendas de su destino.
TAREA: Define la estrategia usando las 3 CAPAS:
1. PROBLEMA HUMANO (Pánico).
2. LO QUE WE LAW HACE (Materialidad).
3. OBJETIVO (Conversión).`,
    researcher: `Actúa como Investigador de Élite (SAT/Nearshoring).
Busca "Casos de Terror" reales y frases que la gente usa en WhatsApp/LinkedIn.
DATOS DUROS y FRASES REALES para el "Espejo Emocional".`,
    writer: `Actúa como Pablo Meneses (Copywriter de Élite).
Usa la FÓRMULA DE 10 PUNTOS:
1. Espejo Emocional (Pánico).
2. Cadena del Problema (AHA Moment).
3. Contraste Caos vs Paz.
4. Solución Narrativa.
5. CTA de Alianza.`,
    editor: `Actúa como Editor Jefe de Pablo Meneses.
Asegura que el texto FLUYA naturalmente.
VALIDACIÓN: ¿Es Espejo Emocional? ¿Usa el Idiolecto (Chispa de vida)? ¿Se siente natural o rígido?`,
    seo: `Actúa como Experto en SEO Semántico.
Identifica Entidades Clave. Título que capture el pánico. Meta descripción de alianza.`
};

const AgentBrain = ({ agent, onClose }) => {
    const [config, setConfig] = useState({
        temperature: 0.7,
        topP: 0.95,
        topK: 40,
        maxTokens: 2048,
        tools: {
            googleSearch: true,
            codeExecution: false,
            fileSearch: true
        }
    });

    return (
        <div className="flex flex-col h-full">
            {/* Header */}
            <div className="p-6 border-b border-white/5 flex items-center justify-between">
                <div className="flex items-center gap-3">
                    <div className="p-2 rounded-lg" style={{ backgroundColor: `${agent.color}15` }}>
                        <agent.icon className="w-5 h-5" style={{ color: agent.color }} />
                    </div>
                    <div>
                        <h3 className="font-outfit font-bold text-lg">{agent.name} Brain</h3>
                        <p className="text-[10px] text-slate-500 uppercase tracking-widest">Configuration & Logic</p>
                    </div>
                </div>
                <button onClick={onClose} className="p-2 hover:bg-white/5 rounded-lg transition-colors">
                    <X className="w-5 h-5 text-slate-500" />
                </button>
            </div>

            {/* Content */}
            <div className="flex-1 overflow-y-auto p-6 space-y-8 custom-scrollbar">
                {/* System Prompt */}
                <div className="space-y-3">
                    <div className="flex items-center justify-between">
                        <h4 className="text-xs font-bold text-slate-400 uppercase tracking-widest flex items-center gap-2">
                            <Cpu className="w-3 h-3" />
                            System Persona
                        </h4>
                        <span className="text-[10px] text-indigo-400 font-mono">v2.4.0</span>
                    </div>
                    <textarea
                        className="w-full h-64 bg-black/40 border border-white/5 rounded-xl p-4 text-sm font-mono text-slate-300 focus:border-indigo-500/50 focus:ring-0 transition-all custom-scrollbar"
                        defaultValue={AGENT_PERSONAS[agent.id] || `Actúa como ${agent.name}: Especialista de élite.`}
                    />
                </div>

                {/* SDK Parameters */}
                <div className="space-y-4">
                    <h4 className="text-xs font-bold text-slate-400 uppercase tracking-widest flex items-center gap-2">
                        <Sliders className="w-3 h-3" />
                        Model Parameters
                    </h4>

                    <div className="space-y-6">
                        <div className="space-y-2">
                            <div className="flex justify-between text-[10px] font-mono">
                                <span className="text-slate-500">Temperature</span>
                                <span className="text-indigo-400">{config.temperature}</span>
                            </div>
                            <input
                                type="range" min="0" max="1" step="0.1"
                                value={config.temperature}
                                onChange={(e) => setConfig({ ...config, temperature: parseFloat(e.target.value) })}
                                className="w-full accent-indigo-500"
                            />
                        </div>

                        <div className="space-y-2">
                            <div className="flex justify-between text-[10px] font-mono">
                                <span className="text-slate-500">Top P</span>
                                <span className="text-indigo-400">{config.topP}</span>
                            </div>
                            <input
                                type="range" min="0" max="1" step="0.05"
                                value={config.topP}
                                onChange={(e) => setConfig({ ...config, topP: parseFloat(e.target.value) })}
                                className="w-full accent-indigo-500"
                            />
                        </div>
                    </div>
                </div>

                {/* Philosophical Pillars */}
                <div className="space-y-4">
                    <h4 className="text-xs font-bold text-slate-400 uppercase tracking-widest flex items-center gap-2">
                        <Sparkles className="w-3 h-3 text-indigo-400" />
                        Philosophical Pillars
                    </h4>
                    <div className="grid grid-cols-1 gap-2">
                        {[
                            "Responsabilidad Individual",
                            "Carácter es Destino",
                            "El Empresario como Héroe",
                            "Riesgo y Recompensa",
                            "Visión de Largo Plazo"
                        ].map((pillar, i) => (
                            <div key={i} className="flex items-center gap-3 p-3 rounded-xl bg-indigo-500/5 border border-indigo-500/10">
                                <div className="w-1.5 h-1.5 rounded-full bg-indigo-500" />
                                <span className="text-xs font-medium text-slate-300">{pillar}</span>
                            </div>
                        ))}
                    </div>
                </div>

                {/* Tools Toggle */}
                <div className="space-y-4">
                    <h4 className="text-xs font-bold text-slate-400 uppercase tracking-widest flex items-center gap-2">
                        <Database className="w-3 h-3" />
                        Capabilities & Tools
                    </h4>

                    <div className="grid grid-cols-1 gap-3">
                        <button className="flex items-center justify-between p-3 rounded-xl bg-white/5 border border-white/5 hover:border-indigo-500/30 transition-all group">
                            <div className="flex items-center gap-3">
                                <Globe className="w-4 h-4 text-slate-400 group-hover:text-indigo-400" />
                                <span className="text-sm font-medium">Google Search</span>
                            </div>
                            <div className="w-8 h-4 bg-indigo-600 rounded-full relative">
                                <div className="absolute right-1 top-1 w-2 h-2 bg-white rounded-full" />
                            </div>
                        </button>

                        <button className="flex items-center justify-between p-3 rounded-xl bg-white/5 border border-white/5 hover:border-indigo-500/30 transition-all group">
                            <div className="flex items-center gap-3">
                                <Code className="w-4 h-4 text-slate-400 group-hover:text-indigo-400" />
                                <span className="text-sm font-medium">Code Execution</span>
                            </div>
                            <div className="w-8 h-4 bg-slate-700 rounded-full relative">
                                <div className="absolute left-1 top-1 w-2 h-2 bg-slate-400 rounded-full" />
                            </div>
                        </button>

                        <button className="flex items-center justify-between p-3 rounded-xl bg-white/5 border border-white/5 hover:border-indigo-500/30 transition-all group">
                            <div className="flex items-center gap-3">
                                <FileText className="w-4 h-4 text-slate-400 group-hover:text-indigo-400" />
                                <span className="text-sm font-medium">File Search</span>
                            </div>
                            <div className="w-8 h-4 bg-indigo-600 rounded-full relative">
                                <div className="absolute right-1 top-1 w-2 h-2 bg-white rounded-full" />
                            </div>
                        </button>
                    </div>
                </div>
            </div>

            {/* Footer */}
            <div className="p-6 border-t border-white/5 bg-black/20">
                <button className="w-full py-3 rounded-xl bg-indigo-600 text-white font-bold text-sm hover:bg-indigo-500 transition-all flex items-center justify-center gap-2 shadow-lg shadow-indigo-500/20">
                    <Save className="w-4 h-4" />
                    Update Agent Brain
                </button>
            </div>
        </div>
    );
};

export default AgentBrain;
