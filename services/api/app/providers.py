from __future__ import annotations

import logging
from dataclasses import dataclass

import httpx

from .config import Settings
from .models import MemoryRecord

logger = logging.getLogger("starkx.providers")


@dataclass(frozen=True)
class ProviderResult:
    text: str
    route: str
    confidence: float
    warnings: list[str]


class LocalStubProvider:
    route = "local_stub"

    async def generate(self, message: str, memories: list[MemoryRecord]) -> ProviderResult:
        memory_hint = ""
        if memories:
            memory_hint = " I found relevant approved memory and will use it as context in future model-backed responses."
        return ProviderResult(
            text=(
                "STARK X V0.1 is online. I can already use safe tools, store/search approved memory, "
                "and request confirmation for risky actions. No cloud LLM key is configured, so this is the "
                f"local fallback response to: '{message}'." + memory_hint
            ),
            route=self.route,
            confidence=0.62,
            warnings=["No configured cloud model was used; response came from local fallback."],
        )


class OpenAIResponsesProvider:
    route = "openai.responses"

    def __init__(self, settings: Settings):
        self.settings = settings

    async def generate(self, message: str, memories: list[MemoryRecord]) -> ProviderResult:
        if not self.settings.openai_api_key:
            return await LocalStubProvider().generate(message, memories)

        memory_context = "\n".join(f"- {m.content}" for m in memories[:5]) or "(none)"
        prompt = (
            "You are STARK X V0.1, a secure personal AI operating system prototype. "
            "Be concise, truthful, and never claim actions were completed unless tool logs confirm them.\n\n"
            f"Approved memory context:\n{memory_context}\n\nUser: {message}"
        )
        try:
            async with httpx.AsyncClient(timeout=20.0) as client:
                response = await client.post(
                    "https://api.openai.com/v1/responses",
                    headers={
                        "Authorization": f"Bearer {self.settings.openai_api_key}",
                        "Content-Type": "application/json",
                    },
                    json={"model": self.settings.openai_text_model, "input": prompt},
                )
                response.raise_for_status()
                data = response.json()
                text = data.get("output_text")
                if not text:
                    # Basic fallback parser for Responses API event/object shapes.
                    output = data.get("output", [])
                    parts: list[str] = []
                    for item in output:
                        for content in item.get("content", []) if isinstance(item, dict) else []:
                            if content.get("type") in {"output_text", "text"}:
                                parts.append(content.get("text", ""))
                    text = "\n".join(part for part in parts if part).strip()
                if not text:
                    raise ValueError("OpenAI response did not contain output_text")
                return ProviderResult(text=text, route=self.route, confidence=0.82, warnings=[])
        except Exception as exc:  # noqa: BLE001 - provider fallback must catch all provider failures
            logger.warning("OpenAI provider failed; using local fallback: %s", exc, extra={"trace_id": "-"})
            fallback = await LocalStubProvider().generate(message, memories)
            return ProviderResult(
                text=fallback.text,
                route="local_stub_after_openai_failure",
                confidence=0.55,
                warnings=[f"OpenAI provider failed and local fallback was used: {type(exc).__name__}"],
            )
