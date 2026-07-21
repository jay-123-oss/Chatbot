import { useRef, useState } from "react";

export default function ChatInput({ onSend, disabled }) {
    const [value, setValue] = useState("");
    const textareaRef = useRef(null);

    function resizeTextarea() {
        const textarea = textareaRef.current;
        if (textarea) {
            textarea.style.height = "auto";
            textarea.style.height = `${Math.min(textarea.scrollHeight, 200)}px`;
        }
    }

    function handleChange(e) {
        setValue(e.target.value);
        resizeTextarea();
    }

    function submitMessage() {
        if (!value.trim() || disabled) return;
        onSend(value.trim());
        setValue("");
        if (textareaRef.current) {
            textareaRef.current.style.height = "auto";
        }
    }

    function handleSubmit(e) {
        e.preventDefault();
        submitMessage();
    }

    function handleKeyDown(e) {
        if (e.key === "Enter" && !e.shiftKey) {
            e.preventDefault();
            submitMessage();
        }
    }

    return (
        <div className="input-wrapper">
            <form className="chat-input-form" onSubmit={handleSubmit}>
                <textarea
                    ref={textareaRef}
                    className="chat-input"
                    value={value}
                    onChange={handleChange}
                    onKeyDown={handleKeyDown}
                    placeholder="Message AI Assistant..."
                    rows={1}
                    disabled={disabled}
                />

                <button
                    type="submit"
                    className="send-btn"
                    disabled={disabled || !value.trim()}
                    title="Send Message"
                >
                    ↑
                </button>
            </form>
        </div>
    );
}