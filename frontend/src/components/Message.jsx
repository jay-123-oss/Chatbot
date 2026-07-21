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
                {isUser ? "👤" : "⚡"}
            </div>

            <div className="message-content">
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
                        <button className="action-btn" onClick={copyMessage}>
                            {copied ? "✓ Copied" : "📋 Copy"}
                        </button>
                    </div>
                )}
            </div>
        </div>
    );
}