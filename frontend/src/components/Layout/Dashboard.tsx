import { useState, useEffect } from 'react';
import { ChatInterface } from '../Chat/ChatInterface';
import { DocumentManager } from '../KnowledgeBase/DocumentManager';

interface Message {
    role: 'user' | 'assistant';
    content: string;
    status?: string;
    sources?: { tool: string, content: string }[];
}

interface Session {
    thread_id: string;
    title: string;
    updated_at: string;
}

export const Dashboard = () => {
    const [activeTab, setActiveTab] = useState<'chat' | 'docs'>('chat');
    const [messages, setMessages] = useState<Message[]>([]);
    const [sessions, setSessions] = useState<Session[]>([]);
    const [currentThreadId, setCurrentThreadId] = useState<string>(crypto.randomUUID());

    useEffect(() => {
        fetchSessions();
    }, []); // Only fetch once on mount

    const fetchSessions = async () => {
        try {
            const res = await fetch('http://localhost:8000/api/v1/chat/sessions?tenant_id=default-tenant');
            const data = await res.json();
            setSessions(data);
        } catch (err) {
            console.error("Failed to fetch sessions", err);
        }
    };

    const loadSession = async (threadId: string) => {
        try {
            const res = await fetch(`http://localhost:8000/api/v1/chat/sessions/${threadId}`);
            const data = await res.json();
            setMessages(data.messages);
            setCurrentThreadId(threadId);
            setActiveTab('chat');
        } catch (err) {
            console.error("Failed to load session", err);
        }
    };

    const startNewChat = () => {
        setMessages([]);
        setCurrentThreadId(crypto.randomUUID());
        setActiveTab('chat');
    };

    return (
        <div className="app-layout">
            <div className="app-mesh" />

            <aside className="sidebar">
                <div style={{ padding: '0 8px', marginBottom: '24px' }}>
                    <h2 className="text-gradient" style={{ fontSize: '1.4rem' }}>Enterprise RAG</h2>
                    <span className="badge badge-violet" style={{ marginTop: '4px' }}>Pro Edition</span>
                </div>

                <nav className="nav-group">
                    <div
                        className={`nav-item ${activeTab === 'chat' ? 'active' : ''}`}
                        onClick={() => setActiveTab('chat')}
                    >
                        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"></path></svg>
                        AI Assistant
                    </div>
                    <div
                        className={`nav-item ${activeTab === 'docs' ? 'active' : ''}`}
                        onClick={() => setActiveTab('docs')}
                    >
                        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path><polyline points="14 2 14 8 20 8"></polyline><line x1="16" y1="13" x2="8" y2="13"></line><line x1="16" y1="17" x2="8" y2="17"></line><polyline points="10 9 9 9 8 9"></polyline></svg>
                        Knowledge Vault
                    </div>
                </nav>

                <div style={{ marginTop: '32px' }}>
                    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '0 16px', marginBottom: '16px' }}>
                        <span style={{ fontSize: '0.7rem', fontWeight: 700, color: 'var(--text-dim)', textTransform: 'uppercase' }}>Recent History</span>
                        <button onClick={startNewChat} style={{ background: 'transparent', border: 'none', color: 'var(--primary)', cursor: 'pointer', fontSize: '0.75rem', fontWeight: 600 }}>+ New</button>
                    </div>
                    <div className="nav-group" style={{ marginTop: 0, gap: '4px' }}>
                        {sessions.length === 0 ? (
                            <div style={{ padding: '8px 16px', fontSize: '0.75rem', color: 'var(--text-dim)' }}>
                                No recent history found
                            </div>
                        ) : (
                            sessions.map(s => (
                                <div
                                    key={s.thread_id}
                                    className={`nav-item ${currentThreadId === s.thread_id ? 'active' : ''}`}
                                    style={{ fontSize: '0.8rem', padding: '8px 16px' }}
                                    onClick={() => loadSession(s.thread_id)}
                                >
                                    <span style={{ whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
                                        {s.title || "Untitled Session"}
                                    </span>
                                </div>
                            ))
                        )}
                    </div>
                </div>

                <div style={{ marginTop: 'auto', padding: '16px 8px', opacity: 0.6 }}>
                    <div className="subtitle" style={{ fontSize: '0.75rem' }}>
                        Connected to Qdrant Node
                        <br />
                        Tenant: Default-α
                    </div>
                </div>
            </aside>

            <main className="main-stage">
                <header className="top-bar">
                    <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                        <h3 style={{ fontSize: '1rem', fontWeight: 500 }}>
                            {activeTab === 'chat' ? 'Neural Workspace' : 'Document Ingestion'}
                        </h3>
                    </div>
                    <div className="btn-action glass-card" style={{ padding: '6px 12px', fontSize: '0.8rem', borderRadius: '8px' }}>
                        <div style={{ width: '8px', height: '8px', borderRadius: '50%', background: '#10b981' }} />
                        System Active
                    </div>
                </header>

                <div style={{ flex: 1, overflow: 'hidden', display: 'flex', flexDirection: 'column' }}>
                    {activeTab === 'chat' ? (
                        <ChatInterface
                            messages={messages}
                            setMessages={setMessages}
                            threadId={currentThreadId}
                            onCompletion={fetchSessions}
                        />
                    ) : (
                        <DocumentManager />
                    )}
                </div>

                <footer className="subtitle" style={{ padding: '16px 32px', fontSize: '0.75rem', borderTop: '1px solid var(--border)' }}>
                    &copy; 2026 Enterprise RAG System • Secured by Multi-tenant Isolation Architecture
                </footer>
            </main>
        </div>
    );
};
