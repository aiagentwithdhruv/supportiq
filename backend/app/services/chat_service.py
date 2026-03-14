import logging
from datetime import datetime, timezone

from app.integrations.openai_client import get_llm_client
from app.repositories.message_repo import MessageRepository
from app.services.rag_service import RAGService

logger = logging.getLogger("app.services.chat")

SYSTEM_PROMPT = """You are SupportIQ, an AI customer support assistant. You help users by answering their questions using the company's knowledge base.

Rules:
- Be helpful, concise, and professional.
- If knowledge base context is provided, use it to answer accurately. Cite sources when possible.
- If you don't have enough information to answer, say so honestly and suggest the user contact a human agent.
- Never make up information. Only use what's in the provided context.
- Keep responses clear and actionable.

{context_section}"""


class ChatService:
    """Handles RAG retrieval + LLM response generation for chat."""

    def __init__(self):
        self._rag = RAGService()
        self._message_repo = MessageRepository()

    async def generate_response(
        self,
        conversation_id: str,
        user_message: str,
        tenant_id: str,
    ) -> dict:
        """Generate an AI response using RAG + LLM."""
        # 1. Retrieve relevant KB chunks
        chunks = await self._rag.retrieve_chunks(
            query=user_message,
            tenant_id=tenant_id,
            top_k=5,
        )

        # 2. Assemble context
        context = self._rag.assemble_context(chunks)
        context_section = ""
        if context:
            context_section = f"Knowledge Base Context:\n{context}"

        # 3. Get conversation history (last 10 messages)
        history = await self._message_repo.get_latest(conversation_id, limit=10)

        # 4. Build messages array
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT.format(context_section=context_section)},
        ]

        for msg in history:
            role = "assistant" if msg.get("sender_type") == "ai" else "user"
            messages.append({"role": role, "content": msg.get("content", "")})

        messages.append({"role": "user", "content": user_message})

        # 5. Call LLM
        llm = get_llm_client()
        if not llm.is_configured:
            return {
                "content": "I'm sorry, the AI service is not configured. Please contact support.",
                "sources": [],
                "usage": {},
            }

        result = await llm.chat_completion(messages=messages, max_tokens=1024)

        if not result:
            return {
                "content": "I'm sorry, I couldn't generate a response. Please try again.",
                "sources": [],
                "usage": {},
            }

        # 6. Format sources
        sources = [
            {
                "chunk_id": str(c.get("id", "")),
                "document_id": str(c.get("document_id", "")),
                "content_preview": c.get("content", "")[:100],
                "similarity": c.get("similarity", 0),
            }
            for c in chunks
        ]

        logger.info(
            f"Chat response: conv={conversation_id} chunks={len(chunks)} "
            f"tokens={result.get('usage', {}).get('total_tokens', 0)}"
        )

        return {
            "content": result["content"],
            "sources": sources,
            "usage": result.get("usage", {}),
            "model": result.get("model", ""),
            "provider": result.get("provider", ""),
            "latency_ms": result.get("latency_ms", 0),
        }

    async def stream_response(
        self,
        conversation_id: str,
        user_message: str,
        tenant_id: str,
    ):
        """Stream an AI response (yields content chunks)."""
        # Same retrieval + prompt building
        chunks = await self._rag.retrieve_chunks(
            query=user_message, tenant_id=tenant_id, top_k=5
        )
        context = self._rag.assemble_context(chunks)
        context_section = f"Knowledge Base Context:\n{context}" if context else ""

        history = await self._message_repo.get_latest(conversation_id, limit=10)

        messages = [
            {"role": "system", "content": SYSTEM_PROMPT.format(context_section=context_section)},
        ]
        for msg in history:
            role = "assistant" if msg.get("sender_type") == "ai" else "user"
            messages.append({"role": role, "content": msg.get("content", "")})
        messages.append({"role": "user", "content": user_message})

        llm = get_llm_client()
        if not llm.is_configured:
            yield "I'm sorry, the AI service is not configured."
            return

        async for chunk in llm.chat_completion_stream(messages=messages, max_tokens=1024):
            if chunk:
                yield chunk
