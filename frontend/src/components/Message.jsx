import { useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

export default function Message({ message }) {
    const [copied, setCopied] = useState(false);
    const isUser = message.role === "user";

    async function copyMessage() {
        if (!message.text) return;
        await navigator.clipboard.writeText(message.text);
        setCopied(true);
        setTimeout(() => {
            setCopied(false);
        }, 1500);
    }

    return (
        <div className={`message-row ${isUser ? "user" : "assistant"}`}>
            <div className="message-avatar">
                {isUser ? (
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                        <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2" />
                        <circle cx="12" cy="7" r="4" />
                    </svg>
                ) : (
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                        <circle cx="12" cy="12" r="10" />
                        <path d="M12 16v-4" />
                        <path d="M12 8h.01" />
                    </svg>
                )}
            </div>

            <div className="message-content">
                <div className="message-header">
                    <span>{isUser ? "You" : "ChatGPT"}</span>
                </div>

                <div className="message-bubble">
                    <ReactMarkdown
                        remarkPlugins={[remarkGfm]}
                        components={{
                            code({ inline, className, children, ...props }) {
                                if (inline) {
                                    return (
                                        <code className="inline-code" {...props}>
                                            {children}
                                        </code>
                                    );
                                }

                                const match = /language-(\w+)/.exec(className || "");
                                const language = match ? match[1] : "code";

                                return (
                                    <div className="code-block-wrapper">
                                        <div className="code-block-header">
                                            <span>{language}</span>
                                            <button
                                                className="action-btn"
                                                onClick={() => navigator.clipboard.writeText(String(children).replace(/\n$/, ""))}
                                                style={{ color: "#aaaaaa", padding: "2px 6px" }}
                                            >
                                                Copy code
                                            </button>
                                        </div>
                                        <pre className="code-block">
                                            <code className={className} {...props}>
                                                {children}
                                            </code>
                                        </pre>
                                    </div>
                                );
                            },
                        }}
                    >
                        {message.text || (isUser ? "" : "...")}
                    </ReactMarkdown>
                </div>

                {!isUser && message.text && (
                    <div className="message-actions">
                        <button className="action-btn" onClick={copyMessage} title="Copy response">
                            {copied ? (
                                <>
                                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                                        <polyline points="20 6 9 17 4 12" />
                                    </svg>
                                    <span>Copied</span>
                                </>
                            ) : (
                                <>
                                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                                        <rect x="9" y="9" width="13" height="13" rx="2" ry="2" />
                                        <path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1" />
                                    </svg>
                                    <span>Copy</span>
                                </>
                            )}
                        </button>
                    </div>
                )}
            </div>
        </div>
    );
}