import { useEffect, useState } from "react";
import Sidebar from "../components/Sidebar";
import ChatWindow from "../components/ChatWindow";
import ChatInput from "../components/ChatInput";
import Header from "../components/Header";

export default function Chat() {
    const [chats, setChats] = useState([]);
    const [currentChat, setCurrentChat] = useState(null);
    const [messages, setMessages] = useState([]);
    const [loading, setLoading] = useState(false);

    // Load chat history from localStorage
    useEffect(() => {
        const saved = localStorage.getItem("chat_history");
        if (saved) {
            try {
                setChats(JSON.parse(saved));
            } catch (e) {
                console.error("Failed to parse stored chat history", e);
            }
        }
    }, []);

    // Save chat history to localStorage
    useEffect(() => {
        if (chats.length > 0) {
            localStorage.setItem("chat_history", JSON.stringify(chats));
        }
    }, [chats]);

    function createNewChat() {
        const id = Date.now();
        const newChat = {
            id,
            title: "New Conversation",
            messages: [],
        };

        setChats((prev) => [newChat, ...prev]);
        setCurrentChat(id);
        setMessages([]);
    }

    function loadChat(id) {
        const chat = chats.find((item) => item.id === id);
        if (chat) {
            setCurrentChat(id);
            setMessages(chat.messages || []);
        }
    }

    async function sendMessage(text) {
        const userMessage = {
            id: Date.now(),
            role: "user",
            text,
        };

        const updatedMessages = [...messages, userMessage];
        setMessages(updatedMessages);
        setLoading(true);

        const aiMessageId = Date.now() + 1;
        const aiPlaceholder = {
            id: aiMessageId,
            role: "assistant",
            text: "",
        };

        setMessages((prev) => [...prev, aiPlaceholder]);

        try {
            const apiMessages = updatedMessages.map((m) => ({
                role: m.role,
                content: m.text,
            }));

            const response = await fetch("http://127.0.0.1:8000/chat/stream", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                },
                body: JSON.stringify({
                    messages: apiMessages,
                }),
            });

            if (!response.ok) {
                throw new Error(`Server returned status ${response.status}`);
            }

            if (!response.body) {
                throw new Error("ReadableStream not supported");
            }

            const reader = response.body.getReader();
            const decoder = new TextDecoder();
            let accumulatedText = "";
            let buffer = "";

            while (true) {
                const { done, value } = await reader.read();
                if (done) break;

                buffer += decoder.decode(value, { stream: true });
                const lines = buffer.split("\n");
                buffer = lines.pop() || "";

                for (const line of lines) {
                    const trimmedLine = line.trim();
                    if (!trimmedLine || !trimmedLine.startsWith("data:")) continue;

                    const rawData = trimmedLine.slice(5).trim();
                    if (rawData === "[DONE]") break;

                    try {
                        const parsed = JSON.parse(rawData);
                        if (typeof parsed === "string") {
                            accumulatedText += parsed;
                        } else if (parsed && parsed.error) {
                            accumulatedText += `\n\n❌ Error: ${parsed.error}`;
                        }
                    } catch (e) {
                        // Fallback for non-JSON string payloads
                        if (rawData && rawData !== "[DONE]") {
                            accumulatedText += rawData;
                        }
                    }

                    setMessages((prev) =>
                        prev.map((msg) =>
                            msg.id === aiMessageId
                                ? { ...msg, text: accumulatedText }
                                : msg
                        )
                    );
                }
            }

            // Flush remaining buffer if any
            if (buffer.trim().startsWith("data:")) {
                const rawData = buffer.trim().slice(5).trim();
                if (rawData && rawData !== "[DONE]") {
                    try {
                        const parsed = JSON.parse(rawData);
                        if (typeof parsed === "string") {
                            accumulatedText += parsed;
                        }
                    } catch (e) {
                        accumulatedText += rawData;
                    }
                    setMessages((prev) =>
                        prev.map((msg) =>
                            msg.id === aiMessageId
                                ? { ...msg, text: accumulatedText }
                                : msg
                        )
                    );
                }
            }

            const finalMessages = [
                ...updatedMessages,
                { id: aiMessageId, role: "assistant", text: accumulatedText },
            ];

            if (currentChat) {
                setChats((prev) =>
                    prev.map((chat) =>
                        chat.id === currentChat
                            ? {
                                  ...chat,
                                  messages: finalMessages,
                                  title:
                                      chat.title === "New Conversation"
                                          ? text.slice(0, 30)
                                          : chat.title,
                              }
                            : chat
                    )
                );
            } else {
                const id = Date.now();
                const newChat = {
                    id,
                    title: text.slice(0, 30),
                    messages: finalMessages,
                };
                setChats((prev) => [newChat, ...prev]);
                setCurrentChat(id);
            }
        } catch (error) {
            console.error("Error in chat streaming:", error);
            setMessages((prev) =>
                prev.map((msg) =>
                    msg.id === aiMessageId
                        ? {
                              ...msg,
                              text: `❌ Error: Unable to get response. (${error.message})`,
                          }
                        : msg
                )
            );
        } finally {
            setLoading(false);
        }
    }

    return (
        <div className="chat-page">
            <div className="chat-grid">
                <Sidebar
                    chats={chats}
                    currentChat={currentChat}
                    onNewChat={createNewChat}
                    onSelectChat={loadChat}
                />

                <main className="chat-panel">
                    <Header
                        title="AI Assistant"
                        subtitle="Powered by Groq & Multi-Provider AI Engine"
                    />

                    <ChatWindow
                        messages={messages}
                        loading={loading}
                    />

                    <ChatInput
                        onSend={sendMessage}
                        disabled={loading}
                    />
                </main>
            </div>
        </div>
    );
}