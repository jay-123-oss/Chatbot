import Message from "./Message";

export default function ChatWindow({ messages, loading }) {
    return (
        <section className="chat-window">
            <div className="chat-window-inner">
                {messages.length === 0 ? (
                    <div className="chat-empty">
                        Start your first conversation with the assistant.
                    </div>
                ) : (
                    messages.map((message) => (
                        <Message key={message.id} message={message} />
                    ))
                )}

                {loading && (
                    <div className="assistant-loading">
                        <span className="assistant-dot" />
                        <span className="assistant-dot" />
                        <span className="assistant-dot" />
                        Typing a response...
                    </div>
                )}
            </div>
        </section>
    );
}
