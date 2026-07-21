export default function Sidebar({
    chats,
    currentChat,
    onNewChat,
    onSelectChat,
}) {
    return (
        <aside className="sidebar">
            <div className="sidebar-logo">
                <div className="logo-badge">⚡</div>
                <h2>Groq AI Assistant</h2>
            </div>

            <button className="new-chat-button" onClick={onNewChat}>
                <span>+</span> New Chat
            </button>

            <div className="chat-history">
                <p className="history-title">Recent Chats</p>

                {chats.length === 0 ? (
                    <p className="empty-history">No recent chats</p>
                ) : (
                    chats.map((chat) => (
                        <button
                            key={chat.id}
                            className={`history-item ${currentChat === chat.id ? "active" : ""}`}
                            onClick={() => onSelectChat(chat.id)}
                        >
                            <span>💬</span>
                            <p>{chat.title}</p>
                        </button>
                    ))
                )}
            </div>

            <div className="sidebar-bottom">
                <div className="side-option">
                    <span>⚙️</span> Settings
                </div>
            </div>
        </aside>
    );
}