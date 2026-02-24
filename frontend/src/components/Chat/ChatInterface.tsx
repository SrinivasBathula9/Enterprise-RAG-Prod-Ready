import { useState } from 'react';

interface Message {
    role: 'user' | 'assistant';
    content: string;
    status?: string;
    sources?: { tool: string, content: string }[];
}

interface ChatInterfaceProps {
    messages: Message[];
    setMessages: React.Dispatch<React.SetStateAction<Message[]>>;
    threadId: string;
    onCompletion?: () => void;
}

// Lightweight Markdown → HTML converter (zero external dependencies)
function renderMarkdown(text: string): string {
    let html = text
        // Escape HTML entities first for safety
        .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
        // Code blocks (before other processing)
        .replace(/```[\s\S]*?```/g, (m) => `<pre class="md-pre"><code>${m.slice(3, -3).trim()}</code></pre>`)
        // Headers
        .replace(/^### (.+)$/gm, '<h3 class="md-h3">$1</h3>')
        .replace(/^## (.+)$/gm, '<h2 class="md-h2">$1</h2>')
        .replace(/^# (.+)$/gm, '<h1 class="md-h1">$1</h1>')
        // Bold
        .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
        // Italic
        .replace(/\*(.+?)\*/g, '<em>$1</em>')
        // Inline code
        .replace(/`(.+?)`/g, '<code class="md-code">$1</code>')
        // Bullet points
        .replace(/^[\-\*] (.+)$/gm, '<li class="md-li">$1</li>')
        // Numbered list
        .replace(/^\d+\. (.+)$/gm, '<li class="md-li md-num">$1</li>')
        // Wrap consecutive <li> in <ul>
        .replace(/(<li[^>]*>[\s\S]*?<\/li>\n?)+/g, (m) => `<ul class="md-ul">${m}</ul>`)
        // Paragraphs from double newlines
        .replace(/\n\n/g, '</p><p class="md-p">')
        // Single line breaks
        .replace(/\n/g, '<br/>');
    // Wrap whole thing in a paragraph if not starting with block element
    if (!html.startsWith('<h') && !html.startsWith('<ul') && !html.startsWith('<pre')) {
        html = `<p class="md-p">${html}</p>`;
    }
    return html;
}

export const ChatInterface = ({ messages, setMessages, threadId, onCompletion }: ChatInterfaceProps) => {
    const [input, setInput] = useState('');
    const [loading, setLoading] = useState(false);

    const sendMessage = async () => {
        if (!input.trim()) return;

        const userMsg: Message = { role: 'user', content: input };
        setMessages(prev => [...prev, userMsg]);
        setInput('');
        setLoading(true);

        try {
            const response = await fetch('http://localhost:8000/api/v1/chat/', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    message: input,
                    tenant_id: 'default-tenant',
                    user_id: 'default-user',
                    thread_id: threadId,
                    stream: true
                }),
            });

            if (!response.body) return;
            const reader = response.body.getReader();
            const decoder = new TextDecoder();

            let currentAssistantMsg: Message = {
                role: 'assistant',
                content: '',
                status: 'Initializing neural link...',
                sources: []
            };
            setMessages(prev => [...prev, currentAssistantMsg]);
            setLoading(false);

            while (true) {
                const { value, done } = await reader.read();
                if (done) break;

                const chunk = decoder.decode(value);
                const lines = chunk.split('\n');

                for (const line of lines) {
                    if (line.trim().startsWith('data: ')) {
                        try {
                            const data = JSON.parse(line.trim().slice(6));
                            if (data.type === 'token') {
                                currentAssistantMsg.content += data.content;
                                currentAssistantMsg.status = undefined;
                                setMessages(prev => {
                                    const newMsgs = [...prev];
                                    newMsgs[newMsgs.length - 1] = { ...currentAssistantMsg };
                                    return newMsgs;
                                });
                            } else if (data.type === 'source_data') {
                                if (!currentAssistantMsg.sources) currentAssistantMsg.sources = [];
                                currentAssistantMsg.sources.push(data.source);
                                setMessages(prev => {
                                    const newMsgs = [...prev];
                                    newMsgs[newMsgs.length - 1] = { ...currentAssistantMsg };
                                    return newMsgs;
                                });
                            } else if (data.type === 'tool_start') {
                                currentAssistantMsg.status = `Accessing knowledge node: ${data.tool}...`;
                                setMessages(prev => {
                                    const newMsgs = [...prev];
                                    newMsgs[newMsgs.length - 1] = { ...currentAssistantMsg };
                                    return newMsgs;
                                });
                            } else if (data.type === 'tool_end') {
                                currentAssistantMsg.status = undefined;
                                setMessages(prev => {
                                    const newMsgs = [...prev];
                                    newMsgs[newMsgs.length - 1] = { ...currentAssistantMsg };
                                    return newMsgs;
                                });
                            }
                            if (data.type === 'final') {
                                if (onCompletion) onCompletion();
                            }
                        } catch (e) {
                            console.error("Error parsing stream chunk", e);
                        }
                    }
                }
            }
        } catch (error) {
            console.error('Chat error:', error);
            setLoading(false);
        }
    };

    return (
        <div style={{ flex: 1, display: 'flex', flexDirection: 'column', height: '100%', position: 'relative' }}>
            <div className="chat-viewport">
                {messages.length === 0 && (
                    <div className="animate-fade" style={{ textAlign: 'center', margin: 'auto', maxWidth: '400px' }}>
                        <div className="glass-card" style={{ padding: '40px' }}>
                            <div style={{ fontSize: '2rem', marginBottom: '16px' }}>⚡</div>
                            <h2 className="text-gradient">Welcome, Architect.</h2>
                            <p className="subtitle" style={{ marginTop: '12px' }}>
                                I am your cross-tenant RAG agent. Query your indexed knowledge or upload new documents to get started.
                            </p>
                        </div>
                    </div>
                )}

                {messages.map((m, i) => (
                    <div key={i} className={`chat-bubble`}>
                        <div className={`message ${m.role === 'user' ? 'user' : 'ai'}`}>
                            <div className={`avatar ${m.role === 'user' ? 'user' : 'ai'}`}>
                                {m.role === 'user' ? 'US' : 'AI'}
                            </div>
                            <div className="message-content">
                                <div style={{ fontSize: '0.75rem', fontWeight: 600, color: 'var(--text-dim)', marginBottom: '8px', textTransform: 'uppercase' }}>
                                    {m.role === 'user' ? 'Direct Query' : 'RAG Agent Response'}
                                </div>
                                {m.role === 'assistant' && m.content ? (
                                    <div
                                        className="md-body"
                                        dangerouslySetInnerHTML={{ __html: renderMarkdown(m.content) }}
                                    />
                                ) : (
                                    <div style={{ whiteSpace: 'pre-wrap' }}>{m.content}</div>
                                )}
                                {m.status && (
                                    <div className="status-indicator animate-pulse" style={{ marginTop: '12px', fontSize: '0.8rem', color: 'var(--accent-primary)', display: 'flex', alignItems: 'center', gap: '8px' }}>
                                        <div className="spinner-small"></div>
                                        {m.status}
                                    </div>
                                )}

                                {m.sources && m.sources.length > 0 && (
                                    <div style={{ marginTop: '20px', borderTop: '1px solid var(--border)', paddingTop: '16px' }}>
                                        <div style={{ fontSize: '0.7rem', fontWeight: 700, color: 'var(--text-dim)', marginBottom: '12px', textTransform: 'uppercase', letterSpacing: '0.05em' }}>
                                            Neural Source Vault ({m.sources.length})
                                        </div>
                                        <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
                                            {m.sources.map((s, si) => (
                                                <div key={si} className="source-card">
                                                    <div className="source-header">
                                                        <span className="source-tag">{s.tool}</span>
                                                    </div>
                                                    <div className="source-snippet">{s.content}</div>
                                                </div>
                                            ))}
                                        </div>
                                    </div>
                                )}
                            </div>
                        </div>
                    </div>
                ))}

                {loading && (
                    <div className="chat-bubble">
                        <div className="message ai">
                            <div className="avatar ai">AI</div>
                            <div className="message-content">
                                <div className="loading-pulse">
                                    <div className="dot"></div>
                                    <div className="dot"></div>
                                    <div className="dot"></div>
                                </div>
                                <span className="subtitle" style={{ fontSize: '0.8rem' }}>Reasoning across knowledge nodes...</span>
                            </div>
                        </div>
                    </div>
                )}
            </div>

            <div className="command-center">
                <input
                    className="command-input"
                    value={input}
                    onChange={(e) => setInput(e.target.value)}
                    onKeyPress={(e) => e.key === 'Enter' && sendMessage()}
                    placeholder="Search neural knowledge or ask a question..."
                />
                <button className="btn-action btn-primary" onClick={sendMessage}>
                    <span>Process</span>
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round"><polyline points="9 18 15 12 9 6"></polyline></svg>
                </button>
            </div>
        </div>
    );
};
