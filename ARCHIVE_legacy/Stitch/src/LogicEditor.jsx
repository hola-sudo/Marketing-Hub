import React, { useState, useEffect } from 'react';
import { Save, FileText, Cpu, X, Check, Plus, Trash2, ChevronRight, Folder } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';

const LogicEditor = ({ onClose }) => {
    const [categories, setCategories] = useState(['cohorts', 'instructions', 'examples']);
    const [selectedCategory, setSelectedCategory] = useState('cohorts');
    const [files, setFiles] = useState([]);
    const [selectedFile, setSelectedFile] = useState(null);
    const [content, setContent] = useState('');
    const [isSaving, setIsSaving] = useState(false);
    const [saveStatus, setSaveStatus] = useState(null);
    const [isAddingFile, setIsAddingFile] = useState(false);
    const [newFileName, setNewFileName] = useState('');

    useEffect(() => {
        fetchFiles(selectedCategory);
    }, [selectedCategory]);

    const fetchFiles = async (category) => {
        try {
            const res = await fetch(`http://localhost:8000/logic/files/${category}`);
            const data = await res.json();
            setFiles(data);
            if (data.length > 0 && !selectedFile) {
                handleFileSelect(category, data[0]);
            }
        } catch (error) {
            console.error("Error fetching files:", error);
        }
    };

    const handleFileSelect = async (category, filename) => {
        setSelectedFile(filename);
        try {
            const res = await fetch(`http://localhost:8000/logic/file/${category}/${filename}`);
            const data = await res.json();
            setContent(data.content);
        } catch (error) {
            console.error("Error fetching file content:", error);
        }
    };

    const handleSave = async () => {
        if (!selectedFile) return;
        setIsSaving(true);
        try {
            const res = await fetch(`http://localhost:8000/logic/file/${selectedCategory}/${selectedFile}`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ content })
            });
            if (res.ok) {
                setSaveStatus('success');
                setTimeout(() => setSaveStatus(null), 3000);
            }
        } catch (error) {
            setSaveStatus('error');
        } finally {
            setIsSaving(false);
        }
    };

    const handleAddFile = async () => {
        if (!newFileName) return;
        const filename = newFileName.endsWith('.md') ? newFileName : `${newFileName}.md`;
        try {
            await fetch(`http://localhost:8000/logic/file/${selectedCategory}/${filename}`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ content: '# New File\n\nStart writing here...' })
            });
            setNewFileName('');
            setIsAddingFile(false);
            fetchFiles(selectedCategory);
            handleFileSelect(selectedCategory, filename);
        } catch (error) {
            console.error("Error adding file:", error);
        }
    };

    const handleDeleteFile = async (filename) => {
        if (!window.confirm(`Are you sure you want to delete ${filename}?`)) return;
        try {
            await fetch(`http://localhost:8000/logic/file/${selectedCategory}/${filename}`, {
                method: 'DELETE'
            });
            if (selectedFile === filename) {
                setSelectedFile(null);
                setContent('');
            }
            fetchFiles(selectedCategory);
        } catch (error) {
            console.error("Error deleting file:", error);
        }
    };

    return (
        <div className="flex flex-col h-full bg-[#0a0a0a] border-l border-white/5 w-[900px]">
            {/* Header */}
            <div className="p-6 border-b border-white/5 flex items-center justify-between bg-black/40">
                <div className="flex items-center gap-3">
                    <div className="w-8 h-8 bg-amber-500/20 rounded-lg flex items-center justify-center">
                        <Cpu className="w-5 h-5 text-amber-500" />
                    </div>
                    <div>
                        <h3 className="font-outfit font-bold text-lg">Logic Control Center</h3>
                        <p className="text-[10px] text-slate-500 uppercase tracking-widest">Strategic Brain Management</p>
                    </div>
                </div>
                <button onClick={onClose} className="p-2 hover:bg-white/5 rounded-lg transition-colors">
                    <X className="w-5 h-5 text-slate-500" />
                </button>
            </div>

            <div className="flex-1 flex overflow-hidden">
                {/* Categories Sidebar */}
                <div className="w-48 border-r border-white/5 bg-black/20 p-4 space-y-2">
                    <p className="text-[10px] font-bold text-slate-500 uppercase tracking-widest mb-4 px-2">Categories</p>
                    {categories.map(cat => (
                        <button
                            key={cat}
                            onClick={() => {
                                setSelectedCategory(cat);
                                setSelectedFile(null);
                            }}
                            className={`w-full flex items-center gap-2 px-3 py-2 rounded-lg text-xs font-medium transition-all ${selectedCategory === cat ? 'bg-indigo-600/20 text-indigo-400 border border-indigo-500/20' : 'text-slate-400 hover:bg-white/5'}`}
                        >
                            <Folder className="w-3 h-3" />
                            <span className="capitalize">{cat}</span>
                        </button>
                    ))}
                </div>

                {/* Files Sidebar */}
                <div className="w-64 border-r border-white/5 bg-black/10 p-4 flex flex-col">
                    <div className="flex items-center justify-between mb-4 px-2">
                        <p className="text-[10px] font-bold text-slate-500 uppercase tracking-widest">Files</p>
                        <button
                            onClick={() => setIsAddingFile(true)}
                            className="p-1 hover:bg-white/5 rounded text-indigo-400 transition-colors"
                        >
                            <Plus className="w-3 h-3" />
                        </button>
                    </div>

                    <div className="flex-1 overflow-y-auto custom-scrollbar space-y-1">
                        <AnimatePresence>
                            {isAddingFile && (
                                <motion.div
                                    initial={{ opacity: 0, y: -10 }}
                                    animate={{ opacity: 1, y: 0 }}
                                    className="px-2 py-2"
                                >
                                    <input
                                        autoFocus
                                        value={newFileName}
                                        onChange={(e) => setNewFileName(e.target.value)}
                                        onKeyDown={(e) => e.key === 'Enter' && handleAddFile()}
                                        onBlur={() => !newFileName && setIsAddingFile(false)}
                                        placeholder="filename.md"
                                        className="w-full bg-white/5 border border-indigo-500/30 rounded px-2 py-1 text-xs text-slate-200 outline-none"
                                    />
                                </motion.div>
                            )}
                        </AnimatePresence>

                        {files.map(file => (
                            <div key={file} className="group flex items-center gap-1">
                                <button
                                    onClick={() => handleFileSelect(selectedCategory, file)}
                                    className={`flex-1 flex items-center gap-2 px-3 py-2 rounded-lg text-xs transition-all ${selectedFile === file ? 'bg-white/10 text-white' : 'text-slate-400 hover:bg-white/5'}`}
                                >
                                    <FileText className="w-3 h-3" />
                                    <span className="truncate">{file}</span>
                                </button>
                                <button
                                    onClick={() => handleDeleteFile(file)}
                                    className="p-2 opacity-0 group-hover:opacity-100 hover:text-red-400 transition-all"
                                >
                                    <Trash2 className="w-3 h-3" />
                                </button>
                            </div>
                        ))}
                    </div>
                </div>

                {/* Editor Area */}
                <div className="flex-1 flex flex-col bg-black/40">
                    {selectedFile ? (
                        <>
                            <div className="p-4 border-b border-white/5 flex items-center justify-between">
                                <div className="flex items-center gap-2">
                                    <FileText className="w-4 h-4 text-indigo-400" />
                                    <span className="text-sm font-medium text-slate-200">{selectedFile}</span>
                                </div>
                                <button
                                    onClick={handleSave}
                                    disabled={isSaving}
                                    className={`flex items-center gap-2 px-4 py-1.5 rounded-lg text-xs font-bold transition-all ${saveStatus === 'success' ? 'bg-green-500 text-white' : 'bg-indigo-600 hover:bg-indigo-500 text-white'}`}
                                >
                                    {isSaving ? <Cpu className="w-3 h-3 animate-spin" /> : saveStatus === 'success' ? <Check className="w-3 h-3" /> : <Save className="w-3 h-3" />}
                                    {saveStatus === 'success' ? 'Saved!' : 'Save Changes'}
                                </button>
                                <button
                                    onClick={async () => {
                                        await fetch('http://localhost:8000/logic/reload', { method: 'POST' });
                                        alert('Brain reloaded! Agents are now using the latest logic.');
                                    }}
                                    className="flex items-center gap-2 px-4 py-1.5 rounded-lg text-xs font-bold bg-amber-600/20 text-amber-500 border border-amber-500/20 hover:bg-amber-600/30 transition-all"
                                >
                                    <Cpu className="w-3 h-3" />
                                    Reload Brain
                                </button>
                            </div>
                            <textarea
                                value={content}
                                onChange={(e) => setContent(e.target.value)}
                                className="flex-1 bg-transparent p-6 text-sm text-slate-300 font-mono focus:outline-none resize-none custom-scrollbar leading-relaxed"
                                placeholder="Start writing..."
                            />
                        </>
                    ) : (
                        <div className="flex-1 flex flex-col items-center justify-center text-slate-500 space-y-4">
                            <div className="w-16 h-16 bg-white/5 rounded-full flex items-center justify-center">
                                <FileText className="w-8 h-8 opacity-20" />
                            </div>
                            <p className="text-sm">Select a file to edit its logic</p>
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
};

export default LogicEditor;
