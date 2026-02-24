import { useState } from 'react';

export const DocumentManager = () => {
    const [files, setFiles] = useState<File[]>([]);
    const [uploading, setUploading] = useState(false);

    const handleUpload = async () => {
        if (files.length === 0) return;
        setUploading(true);

        const formData = new FormData();
        formData.append('file', files[0]);

        try {
            const response = await fetch(`http://localhost:8000/api/v1/documents/upload?tenant_id=default-tenant`, {
                method: 'POST',
                body: formData,
            });
            const data = await response.json();
            alert(`Document uploaded and indexed: ${data.id}`);
            setFiles([]);
        } catch (error) {
            console.error('Upload error:', error);
        } finally {
            setUploading(false);
        }
    };

    return (
        <div style={{ flex: 1, overflowY: 'auto', padding: '40px' }}>
            <div className="max-width-wrapper" style={{ maxWidth: '900px' }}>
                <div style={{ marginBottom: '32px' }}>
                    <h1 className="text-gradient" style={{ fontSize: '2.5rem', marginBottom: '8px' }}>Knowledge Vault</h1>
                    <p className="subtitle">Securely ingest and index enterprise documents into your neural network.</p>
                </div>

                <div className="glass-card" style={{ padding: '48px', textAlign: 'center' }}>
                    <div className="dropzone"
                        style={{ borderStyle: 'solid', borderWidth: '1px', background: 'rgba(255,255,255,0.02)' }}
                        onClick={() => document.getElementById('fileInput')?.click()}>
                        <input
                            id="fileInput"
                            type="file"
                            className="hidden"
                            style={{ display: 'none' }}
                            onChange={(e) => e.target.files && setFiles(Array.from(e.target.files))}
                        />
                        <div style={{ width: '64px', height: '64px', background: 'rgba(139, 92, 246, 0.1)', borderRadius: '16px', display: 'flex', alignItems: 'center', justifyContent: 'center', margin: '0 auto 24px auto' }}>
                            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="var(--primary)" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path><polyline points="17 8 12 3 7 8"></polyline><line x1="12" y1="3" x2="12" y2="15"></line></svg>
                        </div>
                        <h3 style={{ marginBottom: '8px' }}>
                            {files.length > 0 ? files[0].name : "Upload Document"}
                        </h3>
                        <p className="subtitle">Drag and drop or click to browse files</p>

                        {uploading && (
                            <div className="upload-progress" style={{ margin: '24px auto 0 auto', maxWidth: '300px' }}>
                                <div className="progress-bar animate"></div>
                            </div>
                        )}
                    </div>

                    <div style={{ marginTop: '32px', display: 'flex', gap: '16px', justifyContent: 'center' }}>
                        <button
                            disabled={files.length === 0 || uploading}
                            className="btn-action btn-primary"
                            style={{ padding: '12px 32px' }}
                            onClick={handleUpload}
                        >
                            {uploading ? 'Neural Processing...' : 'Ingest to Vault'}
                        </button>
                    </div>
                </div>

                <div className="vault-grid" style={{ padding: '32px 0' }}>
                    <div className="glass-card vault-card">
                        <div className="badge badge-violet" style={{ width: 'fit-content' }}>System Capability</div>
                        <h4 style={{ margin: '8px 0' }}>Auto-Chunking</h4>
                        <p className="subtitle" style={{ fontSize: '0.85rem' }}>Recursive character splitting with 10% overlap for context retention.</p>
                    </div>
                    <div className="glass-card vault-card">
                        <div className="badge badge-violet" style={{ width: 'fit-content' }}>Secure Pipeline</div>
                        <h4 style={{ margin: '8px 0' }}>Tenant Isolation</h4>
                        <p className="subtitle" style={{ fontSize: '0.85rem' }}>Full isolation at the vector level using Qdrant metadata filters.</p>
                    </div>
                </div>
            </div>
        </div>
    );
};
