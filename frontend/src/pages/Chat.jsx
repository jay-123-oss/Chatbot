import { useEffect, useState } from "react";

import Sidebar from "../components/Sidebar";
import ChatWindow from "../components/ChatWindow";
import ChatInput from "../components/ChatInput";
import Header from "../components/Header";
 JSON.stringify
export default function Chat() {
    const [chats, setChats] = useState([]);
    const [currentChat, setCurrentChat] = useState(null);
    const [messages, setMessages] = useState([]);
    const [loading, setLoading] = useState(false);

    // Load chat historyconst chunk
    useEffect(() => {
        const saved = localStorage.getItem("chat_history");
        if (saved) {
            setChats(JSON.parse(saved));
        }
    }, []);

    // Save chat history
    useEffect(() => {
        localStorage.setItem("chat_history", JSON.stringify(chats));
    }, [chats]);

    function createNewChat() {
        const id = Date.now();

        const newChat = {
            id,
            title: "New Conversation",
            messages: [],
        };

        setChats([newChat, ...chats]);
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

        let updated = [...messages, userMessage];

        setMessages(updated);
        setLoading(true);

        try {
            const response = await fetch("http://127.0.0.1:8000/chat/stream", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                },
                body: JSON.stringify({
                   messages: [
                        {
                            role: "user",
                            content: text
                        }
                    ]
                }),
            });

            if (!response.ok) {
                throw new Error("Request Failed");
            }

            if (!response.body) {
                throw new Error("Streaming not supported.");
            }

            const reader = response.body.getReader();
            const decoder = new TextDecoder();

            let aiText = "";

            const aiMessage = {
                id: Date.now() + 1,
                role: "assistant",
                text: "",
            };

            setMessages((prev) => [...prev, aiMessage]);

            while (true) {
                const { done, value } = await reader.read();

                if (done) break;

                const chunk = decoder.decode(value, {
                    stream: true
                });

                const cleanChunk = chunk
                    .replaceAll("data:", "")
                    .replaceAll("[DONE]", "")
                    .trim();

                if (cleanChunk) {
                    aiText += cleanChunk;
                }

                setMessages((prev) =>
                    prev.map((msg) =>
                        msg.id === aiMessage.id
                            ? {
                                  ...msg,
                                  text: aiText,
                              }
                            : msg
                    )
                );
            }

            updated = [
                ...updated,
                {
                    ...aiMessage,
                    text: aiText,
                },
            ];

            if (currentChat) {
                setChats((prev) =>
                    prev.map((chat) =>
                        chat.id === currentChat
                            ? {
                                  ...chat,
                                  messages: updated,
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
                    messages: updated,
                };

                setChats((prev) => [newChat, ...prev]);
                setCurrentChat(id);
            }
        } catch (error) {
            console.error(error);

            setMessages((prev) => [
                ...prev,
                {
                    id: Date.now() + 2,
                    role: "assistant",
                    text: "❌ Error: Unable to connect to server.",
                },
            ]);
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
                        subtitle="Powered by Multi Provider AI"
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