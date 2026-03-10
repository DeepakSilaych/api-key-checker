import time
from abc import ABC, abstractmethod

import httpx

from llm_checker.models import HealthResult

TEST_PROMPT = "Say hello in one word"


class BaseChecker(ABC):
    def __init__(self, api_key: str):
        self.api_key = api_key

    @abstractmethod
    def _provider_name(self) -> str: ...

    @abstractmethod
    def _list_models_request(self) -> httpx.Request: ...

    @abstractmethod
    def _parse_models(self, data: dict) -> list[str]: ...

    @abstractmethod
    def _chat_request(self, model: str, prompt: str) -> httpx.Request: ...

    @abstractmethod
    def _parse_chat_response(self, data: dict) -> str: ...

    @abstractmethod
    def _default_model(self) -> str: ...

    def check(self) -> HealthResult:
        result = HealthResult(provider=self._provider_name())
        client = httpx.Client(timeout=30.0)

        # 1. Connectivity + latency + model listing
        try:
            req = self._list_models_request()
            start = time.perf_counter()
            resp = client.send(req)
            result.latency_ms = (time.perf_counter() - start) * 1000
            resp.raise_for_status()
            result.connected = True
            result.models = self._parse_models(resp.json())[:5]
        except httpx.HTTPStatusError as e:
            result.error = f"HTTP {e.response.status_code}: {e.response.text[:200]}"
            return result
        except Exception as e:
            result.error = str(e)[:200]
            return result

        # 2. Test prompt
        model = self._default_model()
        result.default_model = model
        try:
            req = self._chat_request(model, TEST_PROMPT)
            resp = client.send(req)
            resp.raise_for_status()
            result.test_response = self._parse_chat_response(resp.json())[:100]
        except httpx.HTTPStatusError as e:
            result.error = f"Chat HTTP {e.response.status_code}: {e.response.text[:200]}"
        except Exception as e:
            result.error = f"Chat error: {str(e)[:200]}"

        client.close()
        return result


class OpenAIChecker(BaseChecker):
    BASE = "https://api.openai.com/v1"

    def _provider_name(self) -> str:
        return "OpenAI"

    def _default_model(self) -> str:
        return "gpt-4o-mini"

    def _list_models_request(self) -> httpx.Request:
        return httpx.Request(
            "GET",
            f"{self.BASE}/models",
            headers={"Authorization": f"Bearer {self.api_key}"},
        )

    def _parse_models(self, data: dict) -> list[str]:
        return sorted(m["id"] for m in data.get("data", []))

    def _chat_request(self, model: str, prompt: str) -> httpx.Request:
        return httpx.Request(
            "POST",
            f"{self.BASE}/chat/completions",
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": model,
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": 20,
            },
        )

    def _parse_chat_response(self, data: dict) -> str:
        return data["choices"][0]["message"]["content"].strip()


class AnthropicChecker(BaseChecker):
    BASE = "https://api.anthropic.com/v1"

    def _provider_name(self) -> str:
        return "Anthropic"

    def _default_model(self) -> str:
        return "claude-sonnet-4-5-20250929"

    def _list_models_request(self) -> httpx.Request:
        return httpx.Request(
            "GET",
            f"{self.BASE}/models",
            headers={
                "x-api-key": self.api_key,
                "anthropic-version": "2023-06-01",
            },
        )

    def _parse_models(self, data: dict) -> list[str]:
        return [m["id"] for m in data.get("data", [])]

    def _chat_request(self, model: str, prompt: str) -> httpx.Request:
        return httpx.Request(
            "POST",
            f"{self.BASE}/messages",
            headers={
                "x-api-key": self.api_key,
                "anthropic-version": "2023-06-01",
                "Content-Type": "application/json",
            },
            json={
                "model": model,
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": 20,
            },
        )

    def _parse_chat_response(self, data: dict) -> str:
        return data["content"][0]["text"].strip()


class GeminiChecker(BaseChecker):
    BASE = "https://generativelanguage.googleapis.com/v1beta"

    def _provider_name(self) -> str:
        return "Gemini"

    def _default_model(self) -> str:
        return "gemini-2.0-flash"

    def _list_models_request(self) -> httpx.Request:
        return httpx.Request(
            "GET",
            f"{self.BASE}/models",
            params={"key": self.api_key},
        )

    def _parse_models(self, data: dict) -> list[str]:
        return [m["name"].removeprefix("models/") for m in data.get("models", [])]

    def _chat_request(self, model: str, prompt: str) -> httpx.Request:
        return httpx.Request(
            "POST",
            f"{self.BASE}/models/{model}:generateContent",
            params={"key": self.api_key},
            headers={"Content-Type": "application/json"},
            json={
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {"maxOutputTokens": 20},
            },
        )

    def _parse_chat_response(self, data: dict) -> str:
        return data["candidates"][0]["content"]["parts"][0]["text"].strip()


class GroqChecker(BaseChecker):
    BASE = "https://api.groq.com/openai/v1"

    def _provider_name(self) -> str:
        return "Groq"

    def _default_model(self) -> str:
        return "llama-3.3-70b-versatile"

    def _list_models_request(self) -> httpx.Request:
        return httpx.Request(
            "GET",
            f"{self.BASE}/models",
            headers={"Authorization": f"Bearer {self.api_key}"},
        )

    def _parse_models(self, data: dict) -> list[str]:
        return sorted(m["id"] for m in data.get("data", []))

    def _chat_request(self, model: str, prompt: str) -> httpx.Request:
        return httpx.Request(
            "POST",
            f"{self.BASE}/chat/completions",
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": model,
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": 20,
            },
        )

    def _parse_chat_response(self, data: dict) -> str:
        return data["choices"][0]["message"]["content"].strip()
