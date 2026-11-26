from app.ai.prompts.tutor import TUTOR_SYSTEM_PROMPT
from app.ai.providers.base import get_provider


class AIService:
    def __init__(self) -> None:
        self.provider = get_provider()

    async def chat(
        self,
        message: str,
        history: list[dict] | None = None,
        context: str = "",
    ) -> str:
        system = TUTOR_SYSTEM_PROMPT
        if context:
            system += f"\n\n=== COURSE CONTEXT ===\n{context[:4000]}"
        messages = list(history or [])
        messages.append({"role": "user", "content": message})
        return await self.provider.complete(system, messages)
