export default function Header({ title, subtitle }) {
    return (
        <header className="chat-header">
            <div className="chat-brand">
                <div className="brand-row">
                    <h1>{title}</h1>
                    <span className="provider-badge">Groq Active</span>
                </div>
                <p className="brand-subtitle">{subtitle}</p>
            </div>
        </header>
    );
}
