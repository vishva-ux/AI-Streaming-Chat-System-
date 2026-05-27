const API_BASE_URL = "http://127.0.0.1:8000/api/v1";

export async function createConversation(title) {
    const response = await fetch(`${API_BASE_URL}/conversations/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ title: title || "New Chat" }),
    });
    return response.json();
}

export async function getConversations() {
    const response = await fetch(`${API_BASE_URL}/conversations/`);
    return response.json();
}

export async function getHistory(conversationId) {
    const response = await fetch(`${API_BASE_URL}/conversations/${conversationId}`);
    return response.json();
}

/**
 * Sends a message and returns the response object for streaming.
 */
export async function sendMessageStream(conversationId, content) {
    return fetch(`${API_BASE_URL}/conversations/${conversationId}/messages`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ role: "user", content }),
    });
}
