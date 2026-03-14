from pydantic import BaseModel


class SuggestReplyRequest(BaseModel):
    conversation_id: str
    ticket_id: str | None = None
    context_messages: int = 10


class SuggestReplyResponse(BaseModel):
    suggested_reply: str
    confidence: float
    sources: list[str] = []


class SummarizeRequest(BaseModel):
    conversation_id: str | None = None
    ticket_id: str | None = None


class SummarizeResponse(BaseModel):
    summary: str
    key_points: list[str] = []
    sentiment: str | None = None


class RetrieveKBRequest(BaseModel):
    query: str
    collection_id: str | None = None
    top_k: int = 5


class KBResult(BaseModel):
    chunk_id: str
    content: str
    score: float
    document_id: str
    document_name: str


class RetrieveKBResponse(BaseModel):
    results: list[KBResult] = []
