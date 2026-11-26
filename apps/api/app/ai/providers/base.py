from abc import ABC, abstractmethod


class AIProvider(ABC):
    @abstractmethod
    async def complete(self, system: str, messages: list[dict]) -> str: ...


class MockProvider(AIProvider):
    async def complete(self, system: str, messages: list[dict]) -> str:
        last = messages[-1]["content"] if messages else ""
        return (
            f"[mock-tutor] You said: '{last[:300]}'. "
            "Set AI_PROVIDER=openai and a real AI_API_KEY in .env to enable real answers."
        )


class OpenAIProvider(AIProvider):
    def __init__(self, api_key: str, model: str = "gpt-4o-mini") -> None:
        from openai import AsyncOpenAI  # lazy import
        self.client = AsyncOpenAI(api_key=api_key)
        self.model = model

    async def complete(self, system: str, messages: list[dict]) -> str:
        resp = await self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "system", "content": system}, *messages],
        )
        return resp.choices[0].message.content or ""


def _read_settings():
    """Your project exposes get_settings() — support both shapes."""
    from app.core import config as cfg
    if hasattr(cfg, "settings"):
        return cfg.settings
    if hasattr(cfg, "get_settings"):
        return cfg.get_settings()
    raise RuntimeError("No settings object in app.core.config")


def get_provider() -> AIProvider:
    s = _read_settings()
    provider = getattr(s, "ai_provider", "mock")
    key = getattr(s, "ai_api_key", "") or ""
    model = getattr(s, "ai_model", "gpt-4o-mini")
    if provider == "openai" and key and not key.startswith("sk-YOUR-"):
        try:
            return OpenAIProvider(key, model)
        except ImportError:
            pass
    return MockProvider()
