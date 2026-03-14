class AnalyticsService:
    """Aggregation and computation for dashboard metrics."""

    async def get_dashboard_metrics(self, tenant_id: str, period: str = "last_30_days") -> dict | None:
        # TODO: Query ticket aggregates (open, in_progress, resolved, closed)
        # TODO: Query conversation aggregates (ai_resolved vs human)
        # TODO: Calculate performance metrics (avg resolution time, CSAT)
        # TODO: Query AI usage stats (tokens, cost)
        # TODO: Query KB stats (document count, avg retrieval score)
        return None

    async def get_ticket_trends(self, tenant_id: str, days: int = 30) -> list[dict]:
        # TODO: Return daily ticket creation/resolution counts
        return []

    async def get_agent_performance(self, tenant_id: str) -> list[dict]:
        # TODO: Return per-agent metrics (tickets resolved, avg time, CSAT)
        return []
