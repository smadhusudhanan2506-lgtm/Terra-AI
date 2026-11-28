"""
TERRA AI - Official Python SDK
Simple, robust client for integrating TERRA AI into any Python application,
robotics hardware (AIRO), IoT, or backend service.
"""

from typing import Dict, Any, Optional, Generator, List
import json
import httpx

class TerraClient:
    """
    Official Python Client for TERRA AI.
    
    Usage:
    >>> from terra_ai import TerraClient
    >>> terra = TerraClient(base_url="http://localhost:8000")
    >>> response = terra.chat(message="Hello Terra!")
    >>> print(response)
    """

    def __init__(self, base_url: str = "http://localhost:8000", api_key: Optional[str] = None, timeout: float = 60.0):
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.timeout = timeout
        self.headers = {"Content-Type": "application/json"}
        if self.api_key:
            self.headers["Authorization"] = f"Bearer {self.api_key}"
        self.client = httpx.Client(timeout=self.timeout, headers=self.headers)

    def chat(
        self, 
        message: str, 
        session_id: str = "default_session",
        voice: bool = False,
        model: Optional[str] = None
    ) -> str:
        """
        Send a chat message to TERRA AI and receive the text response.
        """
        url = f"{self.base_url}/api/chat"
        payload = {
            "message": message,
            "session_id": session_id,
            "voice": voice,
            "model": model
        }
        resp = self.client.post(url, json=payload)
        resp.raise_for_status()
        data = resp.json()
        return data.get("response", "")

    def chat_detailed(
        self, 
        message: str, 
        session_id: str = "default_session",
        voice: bool = False,
        model: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Send a chat message and receive response along with speed, latency, and context metadata.
        """
        url = f"{self.base_url}/api/chat"
        payload = {
            "message": message,
            "session_id": session_id,
            "voice": voice,
            "model": model
        }
        resp = self.client.post(url, json=payload)
        resp.raise_for_status()
        return resp.json()

    def chat_stream(
        self, 
        message: str, 
        session_id: str = "default_session",
        voice: bool = False,
        model: Optional[str] = None
    ) -> Generator[Dict[str, Any], None, None]:
        """
        Stream tokens from TERRA AI in real time via Server-Sent Events.
        """
        url = f"{self.base_url}/api/chat/stream"
        payload = {
            "message": message,
            "session_id": session_id,
            "voice": voice,
            "model": model
        }
        with self.client.stream("POST", url, json=payload, timeout=120.0) as resp:
            resp.raise_for_status()
            for line in resp.iter_lines():
                if line.startswith("data: "):
                    raw_data = line[6:].strip()
                    if raw_data:
                        try:
                            yield json.loads(raw_data)
                        except Exception:
                            pass

    # Memory Methods
    def get_memories(self, category: Optional[str] = None) -> List[Dict[str, Any]]:
        params = {"category": category} if category else {}
        resp = self.client.get(f"{self.base_url}/api/memory", params=params)
        resp.raise_for_status()
        return resp.json()

    def save_memory(self, key: str, value: str, category: str = "preference") -> Dict[str, Any]:
        payload = {"key": key, "value": value, "category": category}
        resp = self.client.post(f"{self.base_url}/api/memory", json=payload)
        resp.raise_for_status()
        return resp.json()

    def delete_memory(self, memory_id: int) -> bool:
        resp = self.client.delete(f"{self.base_url}/api/memory/{memory_id}")
        return resp.status_code == 200

    # Knowledge (RAG) Methods
    def upload_knowledge(self, file_path: str) -> Dict[str, Any]:
        url = f"{self.base_url}/api/knowledge/upload"
        with open(file_path, "rb") as f:
            files = {"file": (Path(file_path).name, f)}
            resp = self.client.post(url, files=files)
            resp.raise_for_status()
            return resp.json()

    def search_knowledge(self, query: str, top_k: int = 3) -> List[Dict[str, Any]]:
        url = f"{self.base_url}/api/knowledge/search"
        resp = self.client.post(url, json={"query": query, "top_k": top_k})
        resp.raise_for_status()
        return resp.json().get("results", [])

    # Health & Telemetry
    def health(self) -> Dict[str, Any]:
        resp = self.client.get(f"{self.base_url}/api/health")
        resp.raise_for_status()
        return resp.json()

    def get_model_status(self) -> Dict[str, Any]:
        resp = self.client.get(f"{self.base_url}/api/model/status")
        resp.raise_for_status()
        return resp.json()

