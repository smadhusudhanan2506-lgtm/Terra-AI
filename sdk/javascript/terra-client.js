/**
 * TERRA AI - Official JavaScript / TypeScript SDK
 * Universal client for Web browsers, Node.js, and Mobile (React Native / Electron).
 * 
 * Usage:
 * const terra = new TerraClient({ baseURL: "http://localhost:8000" });
 * const response = await terra.chat({ message: "Hello Terra!" });
 * console.log(response);
 */

class TerraClient {
  constructor(options = {}) {
    this.baseURL = (options.baseURL || "http://localhost:8000").replace(/\/$/, "");
    this.apiKey = options.apiKey || null;
    this.headers = {
      "Content-Type": "application/json",
    };
    if (this.apiKey) {
      this.headers["Authorization"] = `Bearer ${this.apiKey}`;
    }
  }

  /**
   * Send a chat message and receive the text response.
   * @param {Object} params - { message, sessionId, voice, model }
   * @returns {Promise<string>}
   */
  async chat({ message, sessionId = "default_session", voice = false, model = null }) {
    const url = `${this.baseURL}/api/chat`;
    const response = await fetch(url, {
      method: "POST",
      headers: this.headers,
      body: JSON.stringify({
        message,
        session_id: sessionId,
        voice,
        model,
      }),
    });

    if (!response.ok) {
      const err = await response.text();
      throw new Error(`TERRA API Error (${response.status}): ${err}`);
    }

    const data = await response.json();
    return data.response;
  }

  /**
   * Stream tokens in real time via Server-Sent Events (SSE).
   * @param {Object} params - { message, sessionId, onToken, onComplete, onError }
   */
  async chatStream({ message, sessionId = "default_session", onToken, onComplete, onError }) {
    const url = `${this.baseURL}/api/chat/stream`;
    try {
      const response = await fetch(url, {
        method: "POST",
        headers: this.headers,
        body: JSON.stringify({
          message,
          session_id: sessionId,
        }),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const reader = response.body.getReader();
      const decoder = new TextDecoder();
      let buffer = "";

      while (true) {
        const { value, done } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split("\n\n");
        buffer = lines.pop(); // keep last incomplete chunk

        for (const line of lines) {
          if (line.startsWith("data: ")) {
            const jsonStr = line.replace("data: ", "").trim();
            if (jsonStr) {
              try {
                const chunk = JSON.parse(jsonStr);
                if (chunk.token && onToken) {
                  onToken(chunk.token, chunk);
                }
                if (chunk.done && onComplete) {
                  onComplete(chunk);
                }
              } catch (e) {
                // Ignore parse errors on keepalive
              }
            }
          }
        }
      }
    } catch (err) {
      if (onError) onError(err);
      else throw err;
    }
  }

  /**
   * Retrieve all memories/preferences.
   */
  async getMemories(category = null) {
    const url = category ? `${this.baseURL}/api/memory?category=${category}` : `${this.baseURL}/api/memory`;
    const res = await fetch(url, { headers: this.headers });
    return await res.json();
  }

  /**
   * Set or update a persistent memory fact.
   */
  async saveMemory({ key, value, category = "preference" }) {
    const res = await fetch(`${this.baseURL}/api/memory`, {
      method: "POST",
      headers: this.headers,
      body: JSON.stringify({ key, value, category }),
    });
    return await res.json();
  }

  /**
   * Delete a memory item.
   */
  async deleteMemory(memoryId) {
    const res = await fetch(`${this.baseURL}/api/memory/${memoryId}`, {
      method: "DELETE",
      headers: this.headers,
    });
    return res.ok;
  }

  /**
   * Semantic search across RAG knowledge documents.
   */
  async searchKnowledge({ query, topK = 3 }) {
    const res = await fetch(`${this.baseURL}/api/knowledge/search`, {
      method: "POST",
      headers: this.headers,
      body: JSON.stringify({ query, top_k: topK }),
    });
    const data = await res.json();
    return data.results || [];
  }

  /**
   * Check system health and connection to local model.
   */
  async health() {
    const res = await fetch(`${this.baseURL}/api/health`, { headers: this.headers });
    return await res.json();
  }

  /**
   * Get telemetry and resource metrics.
   */
  async getModelStatus() {
    const res = await fetch(`${this.baseURL}/api/model/status`, { headers: this.headers });
    return await res.json();
  }
}

// Support both CommonJS and ES Modules
if (typeof module !== "undefined" && module.exports) {
  module.exports = { TerraClient };
}

