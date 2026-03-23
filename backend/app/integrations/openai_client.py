import base64
import logging
import tempfile
import time

from openai import AsyncOpenAI

from app.core.config import get_settings

logger = logging.getLogger("app.integrations.llm")

# Default models per provider
PROVIDER_DEFAULTS = {
    "openai": {"chat": "gpt-4o-mini", "embedding": "text-embedding-3-small"},
    "euri": {"chat": "gpt-4o-mini", "embedding": "gemini-embedding-2-preview"},
    "openrouter": {"chat": "meta-llama/llama-4-scout:free", "embedding": "openai/text-embedding-3-small"},
}

# OpenRouter model catalog — preferred models for different tasks
OPENROUTER_MODELS = {
    "fast": "meta-llama/llama-4-scout:free",       # Groq-hosted, fast inference
    "reasoning": "moonshotai/kimi-k2.5",            # Kimi K2.5 — strong reasoning
    "coding": "moonshotai/kimi-k2.5",               # Kimi K2.5 — good at code
    "cheap": "meta-llama/llama-4-scout:free",        # Free tier
    "embedding": "openai/text-embedding-3-small",    # Embeddings via OpenRouter
}


class LLMClient:
    """Multi-provider LLM client (OpenAI, Euri, OpenRouter).

    All three providers use the OpenAI-compatible API format,
    so we use the same AsyncOpenAI client with different base_url and api_key.

    Provider priority: LLM_PROVIDER env var > fallback to any configured.
    """

    def __init__(self) -> None:
        settings = get_settings()
        self.provider = settings.LLM_PROVIDER
        self._clients: dict[str, AsyncOpenAI] = {}
        self._defaults = PROVIDER_DEFAULTS.get(self.provider, PROVIDER_DEFAULTS["openai"])

        # Initialize all configured providers
        if settings.OPENAI_API_KEY:
            self._clients["openai"] = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

        if settings.EURI_API_KEY:
            self._clients["euri"] = AsyncOpenAI(
                api_key=settings.EURI_API_KEY,
                base_url=settings.EURI_BASE_URL,
            )

        if settings.OPENROUTER_API_KEY:
            self._clients["openrouter"] = AsyncOpenAI(
                api_key=settings.OPENROUTER_API_KEY,
                base_url=settings.OPENROUTER_BASE_URL,
                default_headers={"HTTP-Referer": settings.FRONTEND_URL, "X-Title": "SupportIQ"},
            )

        configured = list(self._clients.keys())
        if configured:
            logger.info(f"LLM providers configured: {configured} (default: {self.provider})")
        else:
            logger.warning("No LLM provider configured (set OPENAI_API_KEY, EURI_API_KEY, or OPENROUTER_API_KEY)")

    @property
    def is_configured(self) -> bool:
        return bool(self._clients)

    def _get_client(self, provider: str | None = None) -> AsyncOpenAI | None:
        """Get client for specified provider, falling back to default then any available."""
        target = provider or self.provider
        if target in self._clients:
            return self._clients[target]
        # Fallback: try any configured provider
        if self._clients:
            fallback = next(iter(self._clients))
            logger.info(f"Provider '{target}' not configured, falling back to '{fallback}'")
            return self._clients[fallback]
        return None

    async def chat_completion(
        self,
        messages: list[dict],
        model: str | None = None,
        temperature: float = 0.3,
        max_tokens: int = 1024,
        provider: str | None = None,
    ) -> dict | None:
        """Generate a chat completion using the configured provider."""
        client = self._get_client(provider)
        if not client:
            logger.warning("No LLM client available, skipping completion")
            return None

        use_model = model or self._defaults["chat"]
        start = time.time()

        response = await client.chat.completions.create(
            model=use_model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
        )

        latency_ms = int((time.time() - start) * 1000)
        usage = response.usage

        result = {
            "content": response.choices[0].message.content,
            "model": response.model,
            "provider": provider or self.provider,
            "latency_ms": latency_ms,
            "usage": {
                "prompt_tokens": usage.prompt_tokens if usage else 0,
                "completion_tokens": usage.completion_tokens if usage else 0,
                "total_tokens": usage.total_tokens if usage else 0,
            },
        }

        logger.info(
            f"LLM completion: provider={result['provider']} model={response.model} "
            f"tokens={result['usage']['total_tokens']} latency={latency_ms}ms"
        )
        return result

    async def create_embedding(
        self,
        text: str,
        model: str | None = None,
        provider: str | None = None,
    ) -> list[float]:
        """Generate an embedding vector."""
        client = self._get_client(provider)
        if not client:
            logger.warning("No LLM client available, returning empty embedding")
            return []

        use_model = model or self._defaults["embedding"]

        kwargs: dict = {"model": use_model, "input": text}
        # Gemini Embedding 2 via Euri requires explicit dimensions
        if "gemini-embedding" in use_model:
            kwargs["dimensions"] = 768

        response = await client.embeddings.create(**kwargs)
        return response.data[0].embedding

    async def describe_image(
        self,
        image_bytes: bytes,
        filename: str,
        provider: str | None = None,
    ) -> str:
        """Use GPT-4o-mini vision to generate a text description of an image."""
        client = self._get_client(provider)
        if not client:
            logger.warning("No LLM client available for vision")
            return ""

        b64 = base64.b64encode(image_bytes).decode("utf-8")
        ext = filename.rsplit(".", 1)[-1].lower()
        mime = {"png": "image/png", "jpg": "image/jpeg", "jpeg": "image/jpeg", "gif": "image/gif"}.get(ext, "image/png")

        response = await client.chat.completions.create(
            model=self._defaults["chat"],
            messages=[
                {
                    "role": "system",
                    "content": "Describe this image in detail: what is shown, objects, text, colors, layout, and any notable elements. Be thorough but concise.",
                },
                {
                    "role": "user",
                    "content": [
                        {"type": "image_url", "image_url": {"url": f"data:{mime};base64,{b64}"}},
                        {"type": "text", "text": f"Describe this image ({filename}) in detail."},
                    ],
                },
            ],
            max_tokens=512,
            temperature=0.2,
        )
        description = response.choices[0].message.content or ""
        logger.info(f"Vision described image '{filename}': {len(description)} chars")
        return f"[Image: {filename}] {description}"

    async def transcribe_audio(
        self,
        audio_bytes: bytes,
        filename: str,
        provider: str | None = None,
    ) -> str:
        """Transcribe audio using Whisper via the configured provider."""
        client = self._get_client(provider)
        if not client:
            logger.warning("No LLM client available for transcription")
            return ""

        ext = filename.rsplit(".", 1)[-1].lower()
        suffix = f".{ext}" if ext in ("mp3", "wav", "m4a", "webm", "ogg") else ".mp3"

        with tempfile.NamedTemporaryFile(suffix=suffix, delete=True) as tmp:
            tmp.write(audio_bytes)
            tmp.flush()
            with open(tmp.name, "rb") as f:
                response = await client.audio.transcriptions.create(
                    model="whisper-1",
                    file=f,
                )

        transcript = response.text or ""
        logger.info(f"Whisper transcribed '{filename}': {len(transcript)} chars")
        return f"[Audio: {filename}] {transcript}"

    async def chat_completion_stream(
        self,
        messages: list[dict],
        model: str | None = None,
        temperature: float = 0.3,
        max_tokens: int = 1024,
        provider: str | None = None,
    ):
        """Stream a chat completion (yields content chunks)."""
        client = self._get_client(provider)
        if not client:
            logger.warning("No LLM client available, skipping stream")
            return

        use_model = model or self._defaults["chat"]

        stream = await client.chat.completions.create(
            model=use_model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            stream=True,
        )

        async for chunk in stream:
            if chunk.choices and chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content


# Singleton
_llm_client: LLMClient | None = None


def get_llm_client() -> LLMClient:
    global _llm_client
    if _llm_client is None:
        _llm_client = LLMClient()
    return _llm_client


# Backward compatibility
def get_openai_client() -> LLMClient:
    return get_llm_client()
