class CopilotService:
    """Agent assist features: suggested replies, summaries, KB retrieval."""

    async def suggest_reply(self, conversation_id: str, ticket_id: str | None = None, context_messages: int = 10) -> dict | None:
        # TODO: Fetch recent conversation messages
        # TODO: Retrieve relevant KB chunks via rag_service
        # TODO: Generate suggested reply via OpenAI
        # TODO: Return suggestion with confidence and sources
        return None

    async def summarize(self, conversation_id: str | None = None, ticket_id: str | None = None) -> dict | None:
        # TODO: Fetch conversation or ticket messages
        # TODO: Generate summary via OpenAI
        # TODO: Extract key points and sentiment
        return None

    async def retrieve_kb(self, query: str, collection_id: str | None = None, top_k: int = 5) -> list[dict]:
        # TODO: Generate query embedding
        # TODO: Search pgvector for similar chunks
        # TODO: Return ranked results with scores
        return []
