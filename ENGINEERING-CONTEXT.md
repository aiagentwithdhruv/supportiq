# AI Customer Support Copilot — Engineering Context

> Real SaaS patterns from Onsite Sales Intelligence + ai-coding-rules applied to this project.
> This is what separates a tutorial from a production system.

---

## Engineering Rules (from aiagentwithdhruv/ai-coding-rules)

**Install:** `curl -fsSL https://raw.githubusercontent.com/aiagentwithdhruv/ai-coding-rules/main/install.sh | bash`

**15 Rules Applied to This Project:**

| Rule | File | How It Applies |
|------|------|---------------|
| 00-global-architect | Architecture-first thinking | Every feature starts from ARCHITECTURE.md, not code |
| 10-backend-fastapi | Thin routes, services, repos | FastAPI routes call services → services call repos → repos call DB |
| 20-frontend-nextjs | TypeScript, modular components | React chat widget, admin dashboard, agent console |
| 30-database-postgres | Migrations, indexes, FKs | Supabase Postgres with RLS + pgvector |
| 35-api-contracts | Versioned, typed schemas | /api/v1/tickets, /api/v1/chat, /api/v1/agents |
| 40-cache-redis | Intentional TTLs, wrapped access | Cache FAQ answers, rate limit customers |
| 45-environment-config | .env validation at startup | 12+ secrets (OpenAI, Pinecone, Twilio, etc.) |
| 50-rag-system | Separate ingestion from generation | Knowledge base ingestion pipeline + chat retrieval pipeline |
| 55-data-model-versioning | Versioned datasets, checkpoints | Track which KB version answered which query |
| 60-agents | Tool schemas, supervisor pattern | 5 LangGraph agents with typed state |
| 70-security | No hardcoded secrets, prompt injection | Banking data = highest security bar |
| 80-testing-quality | Critical path tests | Test ticket routing, escalation, auth flows |
| 85-error-observability | Structured errors, tracing | Sentry + request IDs + AI decision audit log |
| 90-devops-deployment | Docker, AWS, Vercel, CI/CD | Docker Compose local → Railway/ECS production |
| 99-response-style | Minimal changes, production code | No prototypes — everything ships |

**9 Doc Templates to Create:**

| Template | Status | Purpose |
|----------|--------|---------|
| PRD.md | DONE (updated Mar 14 — 20 modules, v1/v2 scoping) | Product requirements, user flows, milestones |
| ARCHITECTURE.md | DONE | Layers, data flow, key decisions |
| API_SPEC.md | DONE (updated Mar 14 — 13 sections, NLP/automation/learning/monitoring) | Endpoints, schemas, error responses |
| DB_SCHEMA.md | DONE (updated Mar 14 — 20+ tables, NLP/automation/feedback/AI logs) | Tables, indexes, RLS policies |
| DEPLOYMENT.md | DONE | Docker, AWS, CI/CD setup |
| SKILLS.md | TODO (class will guide) | Reusable automation patterns |
| AGENTS.md | TODO (5 LangGraph agents specced in CLAUDE.md, full doc pending) | 5 LangGraph agent specs |
| LOADOUT.md | TODO (class will guide) | Project manifest |
| MCP.md | TODO (class will guide) | External tool integrations |
| CLAUDE.md | DONE (updated Mar 14 — 20-module table, agents, tech stack, cost targets) | Project rules (all 15 rules baked in) |
| Feature List (docx) | DONE (source doc from Euron class) | 20-module feature breakdown |

**Architecture Pattern (from ai-coding-rules):**
```
┌─────────────────────────────────┐
│     Frontend (React/Next.js)     │
├─────────────────────────────────┤
│    API Routes / Controllers      │  ← HTTP only, no logic
├─────────────────────────────────┤
│           Services               │  ← Business logic lives here
├─────────────────────────────────┤
│         Repositories             │  ← DB access only
├─────────────────────────────────┤
│    Database (Supabase/Postgres)  │
├─────────────────────────────────┤
│ AI Orchestration (RAG + Agents)  │  ← Separate from business layer
├─────────────────────────────────┤
│      Infrastructure              │  ← Docker, AWS, CI/CD
└─────────────────────────────────┘
```

---

## Why We Have an Edge

**Onsite, and companies like it, ARE the target customers for this product.**

Onsite is a SaaS platform with 500+ leads/day, 20 sales reps, and a growing customer base. They need a support platform. So do banks, e-commerce companies, healthcare providers, telecom — everyone.

**We're not just learning. We're building a product we can sell.**

### Target Customers for This Support Copilot

| Customer Type | Their Problem | Our Solution |
|--------------|--------------|-------------|
| **Onsite (SaaS)** | Growing customer base, no support automation | AI support for their end customers |
| **Banks** | Millions of daily requests (card block, statements, loans) | AI replaces 90% of IVR + human agents |
| **E-commerce** | Order tracking, returns, refunds at scale | AI auto-resolves + escalates |
| **Healthcare** | Appointment booking, prescription queries | AI handles routine, humans handle complex |
| **Telecom** | Plan changes, billing, network complaints | AI classifies + routes + resolves |
| **Any SaaS** | Feature questions, onboarding, billing support | White-label AI support widget |

### Sell It As

| Package | Price | What They Get |
|---------|-------|--------------|
| Starter | $500/mo | Chat widget + RAG knowledge base + auto-replies |
| Pro | $2K/mo | + Voice channel + analytics dashboard + escalation routing |
| Enterprise | $5K+ setup + $2K/mo | + Video support + CRM integration + custom agents + SLA management |

---

## Architecture (From Onsite, Adapted for Support)

```
                    CUSTOMER CHANNELS
          +------+--------+--------+--------+
          | Chat | Voice  | Video  | Email  |
          | (Web,| (Phone,| (KYC,  | (Async)|
          | WhatsApp) IVR) | complex)|       |
          +------+--------+--------+--------+
                        |
                   API GATEWAY
              (FastAPI + WebSockets)
                        |
          +-------------+-------------+
          |             |             |
    INTENT AGENT   AUTH AGENT   KNOWLEDGE AGENT
    (LangGraph)    (LangGraph)   (LangGraph)
          |             |             |
    Classify:      Verify:       Search:
    - Category     - OTP/PIN     - RAG pipeline
    - Urgency      - Biometric   - Past tickets
    - Sentiment    - Account     - Policy docs
    - Language       lookup      - Product FAQs
          |             |             |
          +------+------+------+------+
                 |             |
          ROUTING AGENT    RESOLUTION AGENT
          (LangGraph)      (LangGraph)
                 |             |
          Assign to:      Execute:
          - Auto-resolve   - Block card (API)
          - Specialist     - Generate statement
          - Human agent    - Update account
          - Escalate       - Create ticket
                                |
                    +-----------+-----------+
                    |                       |
              AUTO-RESOLVED           ESCALATED
              (90% target)          (10% → human)
                    |               with full context
              Close + Survey        handoff summary
```

---

## Onsite Patterns → Support Copilot Mapping

### 1. LangGraph State Management

**Onsite pattern:** Each agent has a typed StateGraph with 8+ nodes.

```python
# From Onsite's Daily Pipeline Agent → adapted for Ticket Routing
class TicketState(TypedDict):
    ticket_id: str
    customer_id: str
    channel: str                    # chat | voice | video | email
    raw_message: str
    intent: str                     # card_block | statement | loan | general
    urgency: str                    # critical | high | medium | low
    sentiment: float                # -1.0 to 1.0
    auth_verified: bool
    assigned_team: str
    resolution: Optional[str]
    escalation_needed: bool
    similar_tickets: List[dict]     # from vector search
    ai_cost_usd: float             # track every LLM call
    errors: List[str]
```

### 2. Dual-LLM Cost Optimization

**Onsite pattern:** Haiku for bulk scoring ($0.01/batch), Sonnet for complex reasoning.

| Task | Model | Why | Est. Cost |
|------|-------|-----|-----------|
| Intent classification | Haiku 4.5 | Fast, cheap, 30-50 tickets/batch | $0.001/ticket |
| Sentiment analysis | Haiku 4.5 | Simple classification | $0.001/ticket |
| Complex case analysis | Claude Sonnet | Reasoning about edge cases | $0.02/ticket |
| Resolution generation | GPT-4o | Structured API calls | $0.01/ticket |
| Fallback | GPT-4o | If Claude fails (15s timeout) | Same |

**Rule:** Never use Sonnet/GPT-4o for what Haiku can do. At 10K tickets/day, this saves $150+/day.

### 3. Pre-Compute, Don't Duplicate (Data Architecture)

**Onsite lesson:** Storing 300K raw leads in Supabase hit the 500MB free tier limit. Solution: store only pre-computed analytics.

**For Support Copilot:**
```
DON'T store:
  - Full customer history (stays in bank's core system)
  - Complete transaction logs (stays in banking DB)
  - Raw call recordings (stays in S3, reference by URL)

DO store (pre-computed):
  - Customer sentiment trend (30-day rolling avg)
  - Resolution rate by category (updated hourly)
  - Agent performance metrics (updated daily)
  - FAQ effectiveness scores (which answers actually resolve?)
  - Escalation patterns (which intents always need humans?)
```

### 4. Delta Sync Pattern

**Onsite pattern:** Sync only changed records, respect API rate limits.

```python
# Onsite syncs Zoho every 2 hours. Support Copilot syncs tickets similarly.
async def delta_sync_tickets():
    last_sync = await db.get_last_sync_time("tickets")
    new_tickets = await bank_api.fetch_tickets(
        modified_after=last_sync,
        page_size=200  # respect rate limits
    )
    for ticket in new_tickets:
        await db.upsert(
            table="tickets",
            data=ticket,
            conflict_key="ticket_id"  # idempotent
        )
    await db.update_last_sync_time("tickets", now())
```

### 5. Alert Routing (Multi-Channel)

**Onsite pattern:** 10 rule-based triggers, route to best channel per urgency.

```python
ALERT_RULES = {
    # Critical → immediate multi-channel
    "card_stolen": {
        "channels": ["sms", "whatsapp", "email"],
        "sla_minutes": 5,
        "auto_block": True
    },
    # High → fast response
    "suspicious_transaction": {
        "channels": ["sms", "push"],
        "sla_minutes": 15,
        "auto_flag": True
    },
    # Medium → standard
    "statement_request": {
        "channels": ["email", "in_app"],
        "sla_minutes": 60,
        "auto_resolve": True
    },
    # Low → async
    "general_inquiry": {
        "channels": ["in_app"],
        "sla_minutes": 240,
        "auto_resolve": True
    }
}
```

### 6. Role-Based Access Control

**Onsite pattern:** 5-level hierarchy with Supabase RLS policies.

```
Support Agent   → own assigned tickets only
Team Lead       → their team's tickets + metrics
Manager         → all teams + escalation queue
Director        → everything + cost analytics + SLA reports
Admin           → full access + system config + model management
```

### 7. Audit Logging (Every AI Decision)

**Onsite pattern:** Log every AI call for compliance and debugging.

```python
# Critical for banking — every AI decision must be auditable
await log_ai_decision({
    "ticket_id": "T-1234",
    "customer_id": "C-5678",
    "agent_type": "intent_classification",
    "model": "haiku-4-5",
    "input_tokens": 150,
    "output_tokens": 30,
    "decision": {
        "intent": "card_block",
        "urgency": "critical",
        "confidence": 0.97
    },
    "cost_usd": 0.001,
    "duration_ms": 245,
    "success": True,
    "timestamp": "2026-03-08T14:23:45Z"
})
```

### 8. Webhook + Scheduled Hybrid

**Onsite pattern:** Webhooks for real-time + scheduled jobs for batch.

| Trigger | Type | What Happens |
|---------|------|-------------|
| New ticket created | Webhook | Instant classification + routing |
| Customer message | WebSocket | Real-time AI response |
| Hourly | Scheduled | SLA breach detection + alerts |
| Daily 7:30 AM | Scheduled | Agent performance reports |
| Weekly Monday | Scheduled | Manager dashboard + trends |

---

## Lessons Learned from Onsite (Don't Repeat These)

| Mistake | What Happened | Fix |
|---------|--------------|-----|
| No rate limiting on external API | Hit Zoho's 5000 req/day limit day 1 | Exponential backoff + delta sync |
| OAuth token not auto-refreshed | Silent failures after 1 hour | Refresh 5 min before expiry |
| Stored raw data in Supabase | Hit 500MB free tier in 2 weeks | Pre-compute aggregates only |
| No dedup logic on sync | 2-hour sync created duplicate records | Upsert on unique ID |
| Missing DB indexes | Dashboard slow with 500+ records x 20 users | Index all foreign keys + hot columns |
| 6-week timeline for 4 agents | Unrealistic for solo dev | Revised to 10 weeks, ship MVP first |
| No cost tracking per AI call | Surprise $50 bill in first week | Log usage_metadata on every call |

---

## Cross-Reference with Existing Skills

| Skill | How It Helps |
|-------|-------------|
| `whisper-voice` | Local STT for voice channel (no API cost) |
| `gmail-inbox` | Email channel integration |
| `classify-leads` | Same NLP classification pattern for ticket routing |
| `instantly-autoreply` | Auto-reply patterns for common queries |
| `generate-report` | Weekly performance report generation |

---

## Onsite Source Files to Reference

| Pattern | File |
|---------|------|
| System Design v2 | `Onsite/docs/design/01-SYSTEM-DESIGN-UPDATED.md` |
| LangGraph Agent Specs | `Onsite/docs/design/04-LANGGRAPH-AGENTS-SPEC.md` |
| Database Schema + RLS | `Onsite/docs/design/03-DATABASE-SCHEMA.md` |
| Support Automation Skill | `Onsite/departments/support/SKILL.md` |
| Build Plan (realistic timeline) | `Onsite/docs/design/05-BUILD-PLAN-REVISED.md` |
| BOQ Fix Skill (data cleaning) | `Onsite/knowledge/boq-fix/SKILL.md` |

---

## Banking-Specific Considerations

### Compliance Requirements
- PCI DSS for card data handling
- GDPR/DPDPA for customer data storage
- RBI guidelines for automated financial transactions (India)
- Call recording consent and retention policies
- AI decision explainability (why was this ticket classified as X?)

### Banking API Integrations
```
Core Banking System (CBS)  → Account balance, statements, transaction history
Card Management System     → Block/unblock, set limits, report stolen
Loan Management System     → Eligibility, EMI calculator, status
Investment/D-Mat System    → Portfolio view, trade status, NAV
KYC System                 → Identity verification, document verification
Fraud Detection System     → Flag suspicious activity, hold transactions
```

### SLA Tiers for Banking
| Category | SLA | Auto-Resolve Target |
|----------|-----|-------------------|
| Card stolen/fraud | 5 minutes | Block immediately, report filed |
| Transaction dispute | 4 hours | Acknowledge, assign investigator |
| Account statement | 1 hour | Auto-generate and send |
| Loan inquiry | 24 hours | Auto-qualify, schedule callback |
| General query | 48 hours | RAG-powered FAQ response |
