export default function Sidebar({
    chats,
    currentChat,
    onNewChat,
    onSelectChat,
}) {
    return (
        <aside className="sidebar">

            <div className="sidebar-logo">
                <div className="logo-icon">
                    🤖
                </div>
                <h2>AI Assistant</h2>
            </div>


            <button
                className="new-chat-button"
                onClick={onNewChat}
            >
                + New Chat
            </button>


            <div className="chat-history">

                <p className="history-title">
                    Recent Chats
                </p>


                {
                    chats.length === 0 ? (
                        <p className="empty-history">
                            No recent chats
                        </p>
                    )
                    :
                    (
                        chats.map((chat)=>(
                            <button
                                key={chat.id}
                                className={
                                    currentChat === chat.id
                                    ?
                                    "history-item active"
                                    :
                                    "history-item"
                                }
                                onClick={() =>
                                    onSelectChat(chat.id)
                                }
                            >

                                <span>
                                    💬
                                </span>

                                <p>
                                    {chat.title}
                                </p>

                            </button>
                        ))
                    )
                }

            </div>


            <div className="sidebar-bottom">

                <button className="side-option">
                    ⚙ Settings
                </button>


                <button className="side-option">
                    👤 Profile
                </button>

            </div>


        </aside>
    );
}