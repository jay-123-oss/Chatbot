export default function Header({ title, subtitle }) {
    return (
        <header className="chat-header">
            <div className="chat-brand">
                <p className="brand-label">Live conversation</p>
                <h1>{title}</h1>
                <p className="brand-subtitle">{subtitle}</p>
            </div>
        </header>
    );
}
