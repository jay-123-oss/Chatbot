const BASE_URL = import.meta.env.VITE_API_URL ?? "http://127.0.0.1:8000";

async function request(path, init = {}) {
    const response = await fetch(`${BASE_URL}${path}`, {
        headers: {
            "Content-Type": "application/json",
        },
        ...init,
    });

    if (!response.ok) {
        const body = await response.text();
        throw new Error(body || `Request failed with ${response.status}`);
    }

    return response.json();
}

export function listProviders() {
    return request("/providers");
}

export function chat(messages, provider) {
    return request("/chat", {
        method: "POST",
        body: JSON.stringify({ messages, provider }),
    });
}

export async function chatStream(messages, provider, onChunk) {
    const response = await fetch(`${BASE_URL}/chat/stream`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
        },
        body: JSON.stringify({ messages, provider }),
    });

    if (!response.ok) {
        const body = await response.text();
        throw new Error(body || `Streaming request failed with ${response.status}`);
    }

    const reader = response.body.getReader();
    const decoder = new TextDecoder();
    let buffer = "";

    while (true) {
        const { value, done } = await reader.read();
        if (done) {
            break;
        }

        buffer += decoder.decode(value, { stream: true });
        const parts = buffer.split("\n\n");
        buffer = parts.pop();

        for (const part of parts) {
            const line = part.trim();
            if (!line) continue;
            if (line.startsWith("data:")) {
                const chunk = line.slice(5).trim();
                if (chunk && chunk !== "[DONE]") {
                    onChunk(chunk);
                }
            }
        }
    }
}
