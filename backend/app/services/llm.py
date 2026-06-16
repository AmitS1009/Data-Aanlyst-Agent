from __future__ import annotations

import httpx
from anthropic import AsyncAnthropic
from google.generativeai import GenerativeModel, configure
from openai import AsyncOpenAI
from tenacity import retry, stop_after_attempt, wait_exponential

from app.core.config import settings


class LLMClient:
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, max=8))
    async def complete(self, system: str, prompt: str, *, temperature: float = 0.2) -> str:
        provider = settings.default_llm_provider.lower()
        if provider == "openai":
            if settings.openai_api_key is None:
                return self._fallback_response(prompt)
            client = AsyncOpenAI(api_key=settings.openai_api_key.get_secret_value())
            result = await client.chat.completions.create(
                model=settings.llm_model,
                temperature=temperature,
                messages=[{"role": "system", "content": system}, {"role": "user", "content": prompt}],
            )
            return result.choices[0].message.content or ""
        if provider == "anthropic":
            if settings.anthropic_api_key is None:
                return self._fallback_response(prompt)
            client = AsyncAnthropic(api_key=settings.anthropic_api_key.get_secret_value())
            result = await client.messages.create(
                model=settings.llm_model,
                max_tokens=2000,
                temperature=temperature,
                system=system,
                messages=[{"role": "user", "content": prompt}],
            )
            return "\n".join(block.text for block in result.content if hasattr(block, "text"))
        if provider == "gemini":
            if settings.gemini_api_key is None:
                return self._fallback_response(prompt)
            configure(api_key=settings.gemini_api_key.get_secret_value())
            model = GenerativeModel(settings.llm_model)
            response = await model.generate_content_async(f"{system}\n\n{prompt}")
            return str(response.text)
        if provider == "ollama":
            async with httpx.AsyncClient(timeout=60) as client:
                response = await client.post(
                    f"{settings.ollama_base_url}/api/generate",
                    json={"model": settings.llm_model, "prompt": f"{system}\n\n{prompt}", "stream": False},
                )
                response.raise_for_status()
                return str(response.json()["response"])
        if provider == "groq":
            if settings.groq_api_key is None:
                return self._fallback_response(prompt)
            client = AsyncOpenAI(
                api_key=settings.groq_api_key.get_secret_value(),
                base_url="https://api.groq.com/openai/v1"
            )
            result = await client.chat.completions.create(
                model=settings.llm_model,
                temperature=temperature,
                messages=[{"role": "system", "content": system}, {"role": "user", "content": prompt}],
            )
            return result.choices[0].message.content or ""
        raise ValueError(f"Unsupported LLM provider: {provider}")

    def _fallback_response(self, prompt: str) -> str:
        return (
            "LLM provider is not configured. Deterministic analysis mode was used. "
            f"Prompt summary: {prompt[:500]}"
        )


llm_client = LLMClient()
