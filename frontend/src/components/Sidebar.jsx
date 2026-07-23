export default function Sidebar({
    chats,
    currentChat,
    onNewChat,
    onSelectChat,
}) {
    return (
        <aside className="sidebar">
            <div className="sidebar-header">
                <div className="sidebar-brand">
                    <div className="brand-icon">
                        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                            <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z" />
                        </svg>
                    </div>
                    <span>ChatGPT</span>
                </div>
                <button
                    className="icon-btn-compact"
                    onClick={onNewChat}
                    title="New Chat"
                >
                    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                        <line x1="12" y1="5" x2="12" y2="19" />
                        <line x1="5" y1="12" x2="19" y2="12" />
                    </svg>
                </button>
            </div>

            <button className="new-chat-button" onClick={onNewChat}>
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                    <line x1="12" y1="5" x2="12" y2="19" />
                    <line x1="5" y1="12" x2="19" y2="12" />
                </svg>
                <span>New chat</span>
            </button>

            <div className="chat-history">
                <p className="history-section-label">Recent</p>

                {chats.length === 0 ? (
                    <p className="empty-history">No recent conversations</p>
                ) : (
                    chats.map((chat) => (
                        <button
                            key={chat.id}
                            className={`history-item ${currentChat === chat.id ? "active" : ""}`}
                            onClick={() => onSelectChat(chat.id)}
                        >
                            <span className="history-item-text">{chat.title}</span>
                        </button>
                    ))
                )}
            </div>

            <div className="sidebar-footer">
                <button className="btn-pill-primary">
                    <span>Log in</span>
                </button>
                <div className="helper-text-block">
                    Save your chat history, share chats, and personalize your experience.
                </div>
            </div>
        </aside>
    );
}