export default function Header({ title, subtitle }) {
    return (
        <header className="chat-header">
            <div className="header-model-selector">
                <span className="header-model-title">{title || "ChatGPT"}</span>
                <span className="badge-chip">Groq 70B</span>
            </div>
            <div className="header-actions">
                <button className="icon-btn-compact" title="Share">
                    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                        <path d="M4 12v8a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-8"/>
                        <polyline points="16 6 12 2 8 6"/>
                        <line x1="12" y1="2" x2="12" y2="15"/>
                    </svg>
                </button>
            </div>
        </header>
    );
}
