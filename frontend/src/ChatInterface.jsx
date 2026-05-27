import { useState, useEffect, useRef } from "react";
import { createConversation, getHistory, sendMessageStream } from "./api";

export default function ChatInterface() {
    const [conversationId, setConversationId] = useState(null);
    const [messages, setMessages] = useState([]);
    const [input, setInput] = useState("");
    const [isLoading, setIsLoading] = useState(false);
    const messagesEndRef = useRef(null);

    // Auto-scroll to bottom
    const scrollToBottom = () => {
        messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
    };
    useEffect(() => {
        scrollToBottom();
    }, [messages]);

    // Initial Setup: Create a new conversation on load (for now)
    useEffect(() => {
        async function init() {
            try {
                const conv = await createConversation("New Session");
                setConversationId(conv.id);
                console.log("Created Conversation:", conv.id);
            } catch (err) {
                console.error("Failed to init conversation", err);
            }
        }
        init();
    }, []);

    const handleSubmit = async (e) => {
        e.preventDefault();
        if (!input.trim() || !conversationId) return;

        const userContent = input;
        setInput("");
        setIsLoading(true);

        // 1. Optimistic Update (User Message)
        const userMsg = { role: "user", content: userContent };
        setMessages((prev) => [...prev, userMsg]);

        try {
            // 2. Start Stream Request
            const response = await sendMessageStream(conversationId, userContent);

            if (!response.ok) throw new Error("Stream failed");

            // 3. Prepare for AI Response
            // Add empty assistant message to act as a buffer for the stream
            setMessages((prev) => [...prev, { role: "assistant", content: "" }]);

            const reader = response.body.getReader();
            const decoder = new TextDecoder();
            let done = false;

            while (!done) {
                const { value, done: Done } = await reader.read();
                done = Done;
                if (value) {
                    const chunk = decoder.decode(value, { stream: true });
                    // 4. Update the LAST message (which is the assistant's placeholder)
                    setMessages((prev) => {
                        const newMsgs = [...prev];
                        const lastMsg = newMsgs[newMsgs.length - 1];
                        // Ensure we are appending to an assistant message
                        if (lastMsg.role === "assistant") {
                            lastMsg.content += chunk;
                        }
                        return newMsgs;
                    });
                }
            }
        } catch (err) {
            console.error("Chat Error Detail:", err);
            setMessages((prev) => [
                ...prev,
                { role: "assistant", content: `[Error: ${err.message}]` },
            ]);
        } finally {
            setIsLoading(false);
        }
    };

    return (
        <div className="flex flex-col h-screen bg-gray-900 text-gray-100 font-sans">
            {/* Header */}
            <header className="p-4 border-b border-gray-700 bg-gray-800">
                <h1 className="text-xl font-bold text-blue-400">AI Portfolio System</h1>
                <div className="text-xs text-gray-400">
                    Conv ID: {conversationId || "Initializing..."}
                </div>
            </header>

            {/* Messages Area */}
            <main className="flex-1 overflow-y-auto p-4 space-y-4">
                {messages.map((msg, index) => (
                    <div
                        key={index}
                        className={`flex ${msg.role === "user" ? "justify-end" : "justify-start"
                            }`}
                    >
                        <div
                            className={`max-w-[80%] rounded-lg p-3 ${msg.role === "user"
                                ? "bg-blue-600 text-white"
                                : "bg-gray-700 text-gray-200"
                                }`}
                        >
                            <div className="text-xs opacity-50 mb-1 capitalize">
                                {msg.role}
                            </div>
                            <div className="whitespace-pre-wrap">{msg.content}</div>
                        </div>
                    </div>
                ))}
                {isLoading && messages[messages.length - 1]?.role === "user" && (
                    <div className="text-gray-500 text-sm animate-pulse">Thinking...</div>
                )}
                <div ref={messagesEndRef} />
            </main>

            {/* Input Area */}
            <footer className="p-4 border-t border-gray-700 bg-gray-800">
                <form onSubmit={handleSubmit} className="flex gap-2">
                    <input
                        type="text"
                        className="flex-1 p-2 rounded bg-gray-700 border border-gray-600 focus:outline-none focus:border-blue-500 text-white"
                        placeholder="Type a message..."
                        value={input}
                        onChange={(e) => setInput(e.target.value)}
                        disabled={isLoading || !conversationId}
                    />
                    <button
                        type="submit"
                        disabled={isLoading || !conversationId}
                        className="px-4 py-2 bg-blue-600 hover:bg-blue-500 rounded font-semibold disabled:opacity-50 disabled:cursor-not-allowed"
                    >
                        Send
                    </button>
                </form>
            </footer>
        </div>
    );
}
