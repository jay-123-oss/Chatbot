import { useEffect, useRef } from "react";
import Message from "./Message";

export default function ChatWindow({ messages, loading }) {
    const bottomRef = useRef(null);

    useEffect(() => {
        bottomRef.current?.scrollIntoView({ behavior: "smooth" });
    }, [messages, loading]);

    return (
        <section className="chat-window">
            <div className="chat-window-inner">
                {messages.length === 0 ? (
                    <div className="chat-empty">
                        <div className="empty-icon">⚡</div>
                        <h3>How can I help you today?</h3>
                        <p>Ask anything — powered by ultra-fast Groq & multi-provider fallback intelligence.</p>
                    </div>
                ) : (
                    messages.map((message) => (
                        <Message key={message.id} message={message} />
                    ))
                )}

                {loading && (
                    <div className="message-row assistant">
                        <div className="message-avatar">⚡</div>
                        <div className="assistant-loading">
                            <div className="dots-container">
                                <span className="assistant-dot" />
                                <span className="assistant-dot" />
                                <span className="assistant-dot" />
                            </div>
                            <span>Generating response...</span>
                        </div>
                    </div>
                )}

                <div ref={bottomRef} />
            </div>
        </section>
    );
}
