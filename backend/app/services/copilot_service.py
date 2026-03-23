import logging

from app.integrations.openai_client import get_llm_client
from app.repositories.message_repo import MessageRepository
from app.services.rag_service import RAGService

logger = logging.getLogger("app.services.copilot")

rag_service = RAGService()
message_repo = MessageRepository()


class CopilotService:
    """Agent assist features: suggested replies, summaries, KB retrieval."""

    async def suggest_reply(
        self,
        conversation_id: str,
        tenant_id: str,
        ticket_id: str | None = None,
        context_messages: int = 10,
    ) -> dict:
        # Get recent messages for context
        messages = await message_repo.get_latest(conversation_id, limit=context_messages)
        if not messages:
            return {"suggested_reply": "No conversation context found.", "confidence": 0.0, "sources": []}

        # Build the last customer message for RAG query
        customer_messages = [m for m in messages if m.get("role") in ("user", "customer")]
        last_query = customer_messages[-1]["content"] if customer_messages else messages[-1].get("content", "")

        # Retrieve KB context
        chunks = await rag_service.retrieve_chunks(last_query, tenant_id=tenant_id, top_k=5)
        context = rag_service.assemble_context(chunks)
        sources = [f"{c.get('document_id', 'unknown')} (chunk {c.get('chunk_index', '?')})" for c in chunks]

        # Build conversation history string
        history = "\n".join([
            f"{'Customer' if m.get('role') in ('user', 'customer') else 'Agent'}: {m.get('content', '')}"
            for m in messages[-6:]
        ])

        # Generate suggested reply via LLM
        client = get_llm_client()
        if not client.is_configured:
            return {"suggested_reply": "LLM not configured. Cannot generate suggestion.", "confidence": 0.0, "sources": sources}

        system_prompt = (
            "You are an AI copilot for customer support agents. "
            "Based on the conversation history and knowledge base context, "
            "generate a professional, helpful reply the agent can send to the customer.\n\n"
            "Be specific, empathetic, and actionable. Keep the reply concise (2-4 sentences).\n\n"
        )
        if context:
            system_prompt += f"Knowledge Base Context:\n{context}\n\n"
        system_prompt += f"Conversation History:\n{history}"

        result = await client.chat_completion(
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": "Generate a suggested reply for the agent to send."},
            ],
            max_tokens=300,
        )

        confidence = 0.85 if chunks else 0.5
        return {
            "suggested_reply": result.get("content", "Unable to generate suggestion."),
            "confidence": confidence,
            "sources": sources,
        }

    async def summarize(
        self,
        conversation_id: str | None = None,
        tenant_id: str | None = None,
    ) -> dict:
        if not conversation_id:
            return {"summary": "No conversation provided.", "key_points": [], "sentiment": None}

        messages = await message_repo.get_latest(conversation_id, limit=20)
        if not messages:
            return {"summary": "No messages found.", "key_points": [], "sentiment": None}

        history = "\n".join([
            f"{'Customer' if m.get('role') in ('user', 'customer') else 'Agent/AI'}: {m.get('content', '')}"
            for m in messages
        ])

        client = get_llm_client()
        if not client.is_configured:
            return {"summary": "LLM not configured.", "key_points": [], "sentiment": None}

        result = await client.chat_completion(
            messages=[
                {
                    "role": "system",
                    "content": (
                        "Summarize this customer support conversation concisely. "
                        "Return EXACTLY this JSON format (no markdown, no code blocks):\n"
                        '{"summary": "...", "key_points": ["point1", "point2"], "sentiment": "positive|neutral|frustrated|angry"}'
                    ),
                },
                {"role": "user", "content": history},
            ],
            max_tokens=300,
        )

        content = result.get("content", "")
        # Try to parse JSON response
        import json
        try:
            parsed = json.loads(content)
            return {
                "summary": parsed.get("summary", content),
                "key_points": parsed.get("key_points", []),
                "sentiment": parsed.get("sentiment"),
            }
        except json.JSONDecodeError:
            return {"summary": content, "key_points": [], "sentiment": None}

    async def retrieve_kb(
        self,
        query: str,
        tenant_id: str,
        top_k: int = 5,
    ) -> list[dict]:
        chunks = await rag_service.retrieve_chunks(query, tenant_id=tenant_id, top_k=top_k)
        return [
            {
                "chunk_id": c.get("id", ""),
                "content": c.get("content", ""),
                "score": c.get("similarity", 0.0),
                "document_id": c.get("document_id", ""),
                "document_name": c.get("document_id", ""),  # TODO: join document title
            }
            for c in chunks
        ]
