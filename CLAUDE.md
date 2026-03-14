# CLAUDE.md — SupportIQ

> Last updated: 2026-03-14

You are the principal architect and senior software engineer for this repository.

## Project Identity

**Product Name:** SupportIQ (Euron Course Project P1)
**GitHub:** `aiagentwithdhruv/supportiq`
**Subdomain:** supportiq.aiwithdhruv.com
**Type:** AI-powered customer support SaaS platform
**MVP Goal:** Ship a functional web-based support platform with AI chatbot (RAG), smart ticketing, knowledge base, and admin panel.
**Full Vision:** 20-module omni-channel platform (chat, voice, video, email) that auto-resolves 90% of queries. See `docs/PRD.md`.
**Target Customers:** Banks, SaaS, e-commerce, healthcare, telecom.

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | Next.js 14+, TypeScript, Tailwind CSS |
| Backend | Python 3.11+, FastAPI, Pydantic v2 |
| Database | Supabase (PostgreSQL + pgvector) |
| Cache/Queue | Redis |
| AI | OpenAI API (chat completions, embeddings) |
| AI Orchestration | LangGraph (multi-agent, typed state, supervisor) — post-MVP |
| Auth | Supabase Auth + JWT, RBAC |
| Deployment | Docker, AWS (ECS Fargate, ALB, S3) |

**Cost Targets:** AI-resolved ticket < $0.05 | Haiku classification $0.001/ticket | GPT-4o reasoning $0.01-0.02/ticket

---

## MVP Scope — What to Build NOW

### INCLUDE in MVP (Phase 1)

1. **Auth & RBAC** — Login/signup, role-based access (admin, agent, customer), JWT via Supabase Auth
2. **AI Chatbot (RAG)** — Web chat widget, KB-powered responses, streamed AI replies via WebSocket, citations
3. **Knowledge Base Management** — Document upload (PDF, text), async ingestion (parse > chunk > embed > store), collections
4. **Smart Ticketing** — Auto ticket creation from conversations, status management, priority, agent assignment, basic SLA
5. **Agent Copilot** — Suggested replies, KB retrieval, ticket summarization
6. **Admin Panel** — AI config, KB management, agent management, basic monitoring
7. **User Interface** — Customer-facing chat, ticket history, help center
8. **Basic Analytics Dashboard** — Ticket counts, resolution time, open/closed metrics

### EXCLUDE from MVP (Post-launch — see docs/PRD.md for full 20 modules)

- Voice AI / Video support / Call recording
- WhatsApp, SMS, Slack, Teams channels
- Native mobile app
- CRM integrations (Salesforce, HubSpot, Zendesk, Jira)
- Advanced NLP (sentiment, intent detection, urgency classification)
- Continuous learning / model retraining
- Multi-language support
- Automation workflows (auto-close, auto-escalation, SLA breach alerts)
- Real-time call monitoring
- Webhook outbound system / SDK / Developer APIs

---

## Key Docs (Read Before Coding)

- `docs/PRD.md` — Product requirements (20 modules), user flows, milestones, pricing
- `docs/ARCHITECTURE.md` — Layers, data flow, key decisions
- `docs/API_SPEC.md` — 13 API sections, endpoints, schemas, error responses
- `docs/DB_SCHEMA.md` — 20+ tables, indexes, RLS policies, enums
- `docs/DEPLOYMENT.md` — Docker, AWS, CI/CD setup
- `docs/AI Customer Support Copilot Feature List (1).docx` — Full 20-module feature list (source of truth)
- `ENGINEERING-CONTEXT.md` — Onsite patterns, target customers, pricing, lessons learned

---

## Architecture Overview

```
Clients: Admin (web) + User UI (web)
              |
         ALB / API Gateway
              |
    +---------+---------+
    |                   |
Next.js App        FastAPI Backend
(Admin + User)     (REST + WebSocket)
    |                   |
    |          Services Layer
    |          (Chat, Tickets, RAG,
    |           Agents, KB, Auth)
    |                   |
    |          Repositories
    |                   |
    +----> Supabase (PostgreSQL + pgvector)
                        |
              Redis (cache, queues)
                        |
              OpenAI API (completions, embeddings)
```

**Two interfaces, one app:**
- **Admin routes** (`/admin/*`): KB management, agent management, AI config, analytics
- **User routes** (`/`): Chat, tickets, help center, conversation history
- Role-based access via middleware; shared component library

---

## LangGraph Agents (5) — Post-MVP

| Agent | Role | Model | Triggers |
|-------|------|-------|----------|
| Intent Agent | Classify intent, urgency, sentiment, language | Haiku | Every new message |
| Auth Agent | Verify identity (OTP, account lookup, biometric) | Haiku | Auth-required intents |
| Knowledge Agent | RAG search: KB, past tickets, policy docs | Sonnet/GPT-4o | After intent classification |
| Routing Agent | Decide: auto-resolve, specialist, human, escalate | Haiku | After knowledge retrieval |
| Resolution Agent | Execute: block card, generate statement, create ticket | GPT-4o | After routing decision |

**State:** `TicketState(TypedDict)` — ticket_id, customer_id, channel, intent, urgency, sentiment, auth_verified, assigned_team, resolution, escalation_needed, similar_tickets, ai_cost_usd, errors.

**Key Patterns:**
1. **Dual-LLM Cost Optimization** — Haiku for bulk, Sonnet/GPT-4o for reasoning
2. **Pre-Compute, Don't Duplicate** — Store aggregates, not raw external data
3. **Audit Every AI Decision** — Log model, tokens, cost, latency, decision, confidence
4. **Webhook + Scheduled Hybrid** — Real-time for events, scheduled for batch

---

## Project Structure

### Backend (`/backend`)

```
backend/
  app/
    main.py                 # FastAPI app entry
    core/
      config.py             # Settings via env vars (pydantic-settings)
      security.py           # Auth, JWT validation, RBAC
      middleware.py          # CORS, logging, tenant context
      exceptions.py         # Centralized error handling
    routes/
      auth.py               # Login, signup, token refresh
      chat.py               # WebSocket chat, completions
      tickets.py            # CRUD, assignment, status
      conversations.py      # Conversation management
      knowledge.py          # Document upload, collections
      copilot.py            # Suggested replies, summarize, KB retrieval
      admin.py              # Agent mgmt, AI config, API keys
      analytics.py          # Dashboard metrics
      health.py             # Health check endpoint
    services/
      chat_service.py       # RAG retrieval + LLM response
      ticket_service.py     # Ticket logic, auto-creation, routing
      conversation_service.py
      knowledge_service.py  # Ingestion pipeline
      copilot_service.py    # Agent assist features
      rag_service.py        # Embedding, retrieval, context assembly
      analytics_service.py
    repositories/
      user_repo.py
      ticket_repo.py
      conversation_repo.py
      message_repo.py
      knowledge_repo.py
      agent_repo.py
    models/                 # SQLAlchemy / Supabase models
    schemas/                # Pydantic request/response schemas
    integrations/
      openai_client.py      # OpenAI API wrapper
      supabase_client.py    # Supabase client init
      redis_client.py       # Redis connection
    workers/
      ingestion_worker.py   # Async doc processing
    tests/
  requirements.txt
  Dockerfile
```

### Frontend (`/frontend`)

```
frontend/
  app/
    layout.tsx              # Root layout
    page.tsx                # Landing / redirect
    (auth)/
      login/page.tsx
      signup/page.tsx
    (user)/
      chat/page.tsx         # Live chat interface
      tickets/page.tsx      # Ticket list
      tickets/[id]/page.tsx # Ticket detail
      help/page.tsx         # Help center / KB articles
    (admin)/
      dashboard/page.tsx    # Analytics overview
      knowledge/page.tsx    # KB document management
      agents/page.tsx       # Agent management
      settings/page.tsx     # AI config, system settings
  components/
    ui/                     # Design system primitives (Button, Card, Input, etc.)
    layout/                 # Sidebar, Header, Footer
    chat/                   # ChatWindow, MessageBubble, ChatInput
    tickets/                # TicketCard, TicketList, TicketDetail
    knowledge/              # DocumentUploader, CollectionList
    admin/                  # AgentTable, ConfigPanel
  hooks/
    useWebSocket.ts         # Chat WebSocket hook
    useAuth.ts              # Auth state
    useTickets.ts           # Ticket data fetching
  lib/
    api.ts                  # API client (fetch wrapper)
    constants.ts
    utils.ts
  services/
    auth.ts
    chat.ts
    tickets.ts
    knowledge.ts
  types/
    index.ts                # Shared TypeScript types
  public/
  tailwind.config.ts
  next.config.ts
  tsconfig.json
  package.json
  Dockerfile
```

---

## Design System — "Euron" (Strict)

All UI must follow this system. No deviations.

### Color Palette

| Token | Value | Usage |
|-------|-------|-------|
| `primary` | `#0A66C2` | Buttons, links, active states, brand accent |
| `primary-hover` | `#004182` | Hover/active on primary elements |
| `bg` | `#F3F6F8` | Page background |
| `surface` | `#FFFFFF` | Cards, panels, modals |
| `border` | `#E5E7EB` | Card borders, dividers, input borders |
| `text-primary` | `#111827` | Headings, body text |
| `text-muted` | `#6B7280` | Secondary text, captions, placeholders |
| `success` | `#057642` | Success states only |
| `warning` | `#B45309` | Warning states only |
| `error` | `#B91C1C` | Error states only |
| `input-border` | `#D1D5DB` | Default input borders |

Blue is the dominant color. All other colors used sparingly and functionally.

### Typography

- **Font:** Inter (import from Google Fonts)
- **Headings:** weight 600-700
- **Body:** weight 400-500

| Element | Size | Weight |
|---------|------|--------|
| Page title | 28-32px | 700 |
| Section header | 20-24px | 600 |
| Card title | 16-18px | 600 |
| Body text | 14-16px | 400 |
| Caption / meta | 12px | 400 |

Line height: 1.4-1.6 for all text.

### Cards

```css
background: #FFFFFF;
border: 1px solid #E5E7EB;
border-radius: 8px;
box-shadow: none; /* flat, stable, professional */
```

### Buttons

**Primary:** `bg: #0A66C2, color: #FFF, border-radius: 999px (pill), font-weight: 600`
**Secondary:** `bg: transparent, border: 1px solid #0A66C2, color: #0A66C2, pill`
**Tertiary:** Text only, muted gray.

### Forms & Inputs

- Height: 40-44px | Border: 1px solid #D1D5DB | Focus: border #0A66C2 + `ring-1 ring-blue-500/20`
- Labels above inputs | Placeholder in muted gray

### Icons & Motion

- Outline/stroke-based only (Lucide React or Heroicons outline)
- Hover transitions: 100-150ms ease | No bounce, no flashy animations

### Tailwind Config

```js
colors: {
  brand: { DEFAULT: '#0A66C2', hover: '#004182' },
  surface: '#FFFFFF',
  bg: '#F3F6F8',
  border: '#E5E7EB',
  'input-border': '#D1D5DB',
  'text-primary': '#111827',
  'text-muted': '#6B7280',
  success: '#057642',
  warning: '#B45309',
  error: '#B91C1C',
}
```

---

## Database Schema (MVP subset)

| Table | Purpose |
|-------|---------|
| `tenants` | Multi-tenant org isolation |
| `users` | Admin, agent, customer identity |
| `agents` | Support agent profiles, status, skills |
| `customers` | End customer records |
| `conversations` | Unified chat threads |
| `messages` | Individual messages (customer/agent/AI) |
| `tickets` | Support tickets with status, priority, SLA |
| `knowledge_documents` | Source docs for RAG |
| `knowledge_chunks` | Chunked text + pgvector embeddings |
| `api_keys` | Developer API key management |
| `audit_logs` | Action trail for compliance |

Full schema with all 20+ tables (including nlp_results, automation_rules, ai_feedback, ai_decision_logs): see `docs/DB_SCHEMA.md`.

**Conventions:** UUID PKs, timestamptz, tenant_id + RLS, enums for channels/status/priority/roles.

---

## API Endpoints (MVP subset)

**Base:** `/api/v1`

| Area | Key Endpoints |
|------|--------------|
| Auth | `POST /auth/login`, `/auth/signup`, `/auth/refresh` |
| Chat | `WebSocket /ws/chat/{conversation_id}`, `POST /chat/completions` |
| Tickets | `GET/POST /tickets`, `PATCH /tickets/{id}`, `POST /tickets/{id}/messages` |
| Knowledge | `GET/POST /knowledge/documents`, `DELETE /knowledge/documents/{id}` |
| Copilot | `POST /copilot/suggest-reply`, `/copilot/summarize`, `/copilot/retrieve-kb` |
| Admin | `GET/PATCH /admin/agents/{id}`, `GET/PATCH /admin/config/ai` |
| Analytics | `GET /analytics/dashboard` |
| Health | `GET /health` |

Full API (13 sections, 60+ endpoints): see `docs/API_SPEC.md`.

---

## Key Flows (MVP)

### 1. Customer starts a chat
```
User opens chat widget -> WebSocket /ws/chat/{conversation_id}
-> User sends message -> conversation_service creates message
-> rag_service retrieves KB chunks -> OpenAI completion with context
-> Streamed response via WebSocket -> Message stored in DB
```

### 2. Ticket creation from chat
```
Conversation reaches threshold or customer requests help
-> ticket_service auto-creates ticket -> Sets priority
-> Assigns to available agent (round-robin) -> Agent sees in dashboard
```

### 3. Knowledge base ingestion
```
Admin uploads PDF -> File stored in S3
-> Async worker: parse > chunk > embed (OpenAI) -> Store in pgvector
-> Document status: pending -> processing -> ready
```

### 4. Agent uses copilot
```
Agent views ticket -> Clicks "Suggest Reply"
-> POST /copilot/suggest-reply -> RAG + LLM generates suggestion
-> Agent reviews, edits, sends
```

---

## Build Order

### Phase 1 — Foundation
1. Project scaffolding (backend + frontend)
2. Supabase setup + migrations (core tables)
3. Auth (login/signup/JWT/RBAC)
4. Health check endpoint
5. Basic layout shell (sidebar, header, routing)

### Phase 2 — Core Features
6. Knowledge base CRUD + upload
7. Ingestion pipeline (parse > chunk > embed > store)
8. RAG retrieval service
9. Chat WebSocket + AI responses
10. Conversation + message persistence

### Phase 3 — Ticketing & Copilot
11. Ticket CRUD + status management
12. Auto ticket creation from conversations
13. Agent assignment (basic round-robin)
14. Copilot: suggest reply, summarize, KB retrieval
15. Agent dashboard view

### Phase 4 — Polish
16. Basic analytics dashboard
17. Admin: AI config, agent management
18. Error handling, loading states, empty states
19. Basic tests for services and auth
20. Docker setup + deployment config

---

## Coding Conventions

### Backend (Python/FastAPI)
- **Architecture:** Routes > Services > Repositories (clean layered)
- Routes are thin — validation + dependency injection only
- Business logic in services, DB access through repositories
- Pydantic v2 for all request/response schemas
- Async I/O for all external calls (OpenAI, Supabase, Redis)
- Error response: `{"code": "...", "message": "...", "details": ...}`
- Structured JSON logging with `request_id`, `conversation_id`, `user_id`
- Never hardcode secrets

### Frontend (Next.js/TypeScript)
- App Router (Next.js 14+), TypeScript strict mode
- Small, reusable components; separate presentation from logic
- Handle loading, error, and empty states on every page
- WebSocket for live chat via `useWebSocket` hook
- Role-based routing middleware
- API calls through centralized `lib/api.ts`

### Security
- No secrets in code, Docker layers, or client bundles
- Validate all user input server-side
- RBAC enforced at API layer
- RLS enabled on tenant-scoped tables
- Treat uploads, URLs, prompts as untrusted

### Testing
- Tests for all service methods and auth flows
- Mock external services (OpenAI, Supabase) in tests
- Cover validation, failure, and edge cases

---

## Environment Variables

```env
# Supabase
SUPABASE_URL=
SUPABASE_ANON_KEY=
SUPABASE_SERVICE_ROLE_KEY=
DATABASE_URL=

# OpenAI
OPENAI_API_KEY=

# Redis
REDIS_URL=

# AWS S3
AWS_S3_BUCKET=
AWS_ACCESS_KEY_ID=
AWS_SECRET_ACCESS_KEY=
AWS_REGION=

# App
APP_ENV=development
API_BASE_URL=http://localhost:8000
FRONTEND_URL=http://localhost:3000
JWT_SECRET=
```

---

## Development Workflow

1. **Start backend:** `cd backend && uvicorn app.main:app --reload --port 8000`
2. **Start frontend:** `cd frontend && npm run dev`
3. **Start Redis:** `docker run -p 6379:6379 redis:alpine`
4. **Run migrations:** `supabase db push`
5. **Run tests:** `cd backend && pytest` / `cd frontend && npm test`

---

## Prompt Persistence Rule

Every prompt must be saved to `prompts/prompt-history.md`:
- Format: ISO 8601 timestamp + exact prompt text
- Append only, never delete existing entries
- Never save secrets/tokens

---

## References

- PRD (20 modules): `docs/PRD.md`
- Architecture: `docs/ARCHITECTURE.md`
- API Spec (13 sections): `docs/API_SPEC.md`
- DB Schema (20+ tables): `docs/DB_SCHEMA.md`
- Deployment: `docs/DEPLOYMENT.md`
- Feature List: `docs/AI Customer Support Copilot Feature List (1).docx`
- Engineering Context: `ENGINEERING-CONTEXT.md`
- Cursor Rules: `.cursor/rules/*.mdc`
