from fastapi import APIRouter

from app.schemas.common import BaseResponse

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/dashboard", response_model=BaseResponse)
async def dashboard() -> BaseResponse:
    """Get analytics dashboard metrics."""
    return BaseResponse(
        data={
            "tickets": {
                "total": 156,
                "open": 23,
                "in_progress": 18,
                "resolved": 98,
                "closed": 17,
            },
            "conversations": {
                "total": 312,
                "active": 14,
                "ai_resolved": 247,
                "human_resolved": 51,
            },
            "performance": {
                "avg_resolution_time_minutes": 45,
                "avg_first_response_time_seconds": 8,
                "ai_resolution_rate": 0.79,
                "customer_satisfaction_score": 4.2,
            },
            "ai_usage": {
                "total_completions": 1_420,
                "total_tokens": 856_000,
                "estimated_cost_usd": 12.84,
                "avg_confidence": 0.85,
            },
            "knowledge_base": {
                "total_documents": 24,
                "total_chunks": 1_890,
                "avg_retrieval_score": 0.88,
            },
            "period": "last_30_days",
        },
    )
