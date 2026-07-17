import { useCallback, useEffect, useRef, useState } from "react";
import { chat, chatStream, listProviders } from "../services/api";

const ROLE_USER = "user";
const ROLE_ASSISTANT = "assistant";

export default function useChat() {
    const [providers, setProviders] = useState([]);
    const [activeProvider, setActiveProvider] = useState(null);
    const [messages, setMessages] = useState([]);
    const [loading, setLoading] = useState(false);
    const [streaming, setStreaming] = useState(false);
    const [error, setError] = useState(null);
    const messagesRef = useRef(messages);

    useEffect(() => {
        messagesRef.current = messages;
    }, [messages]);

    useEffect(() => {
        async function load() {
            try {
                const data = await listProviders();
                setProviders(data);
                if (data.length > 0) {
                    setActiveProvider(data[0].name);
                }
            } catch (err) {
                setError(err.message || "Unable to load providers.");
            }
        }

        load();
    }, []);

    const selectProvider = useCallback((providerName) => {
        setActiveProvider(providerName);
    }, []);

    const sendMessage = useCallback(
        async (text, useStreaming = true) => {
            if (!text.trim()) {
                return;
            }

            const userMessage = {
                id: Date.now(),
                role: ROLE_USER,
                text,
            };

            setMessages((prev) => [...prev, userMessage]);
            setError(null);

            const conversation = [...messagesRef.current, userMessage].map((msg) => ({ role: msg.role, content: msg.text }));
            const assistantId = Date.now() + 1;
            setMessages((prev) => [...prev, { id: assistantId, role: ROLE_ASSISTANT, text: "" }]);

            if (useStreaming) {
                setStreaming(true);
                try {
                    await chatStream(conversation, activeProvider, (chunk) => {
                        setMessages((prev) => {
                            const last = prev[prev.length - 1];
                            if (last && last.id === assistantId) {
                                return [
                                    ...prev.slice(0, -1),
                                    { ...last, text: `${last.text}${chunk}` },
                                ];
                            }
                            return [...prev, { id: assistantId, role: ROLE_ASSISTANT, text: chunk }];
                        });
                    });
                } catch (err) {
                    setError(err.message || "Streaming failed.");
                } finally {
                    setStreaming(false);
                }
            } else {
                setLoading(true);
                try {
                    const response = await chat(conversation, activeProvider);
                    setMessages((prev) => [
                        ...prev.slice(0, -1),
                        { id: assistantId, role: ROLE_ASSISTANT, text: response.text },
                    ]);
                } catch (err) {
                    setError(err.message || "Chat request failed.");
                } finally {
                    setLoading(false);
                }
            }
        },
        [activeProvider]
    );

    const clearConversation = useCallback(() => {
        setMessages([]);
        setError(null);
    }, []);

    const regenerateLastResponse = useCallback(async () => {
        const currentMessages = messagesRef.current;
        if (streaming || loading) {
            return;
        }

        const lastUserMessage = [...currentMessages].reverse().find((msg) => msg.role === ROLE_USER);
        if (!lastUserMessage) {
            return;
        }

        const conversation = currentMessages.filter((msg) => msg.role !== ROLE_ASSISTANT || msg.id !== currentMessages[currentMessages.length - 1].id);
        setMessages(conversation);
        await sendMessage(lastUserMessage.text, true);
    }, [loading, sendMessage, streaming]);

    const canRegenerate = messages.some((msg) => msg.role === ROLE_USER) && !loading && !streaming;

    return {
        providers,
        activeProvider,
        messages,
        loading,
        streaming,
        error,
        selectProvider,
        sendMessage,
        clearConversation,
        regenerateLastResponse,
        canRegenerate,
    };
}
