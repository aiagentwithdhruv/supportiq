# Product Requirements Document — AI Customer Support Copilot

## Product Name
AI Customer Support Copilot

## Problem
Banks, SaaS companies, and enterprises handle millions of support requests daily. Current solutions rely on IVR trees ("press 1 for billing, press 2 for...") and large human agent teams. 90% of queries are repetitive and can be auto-resolved by AI. Companies waste $15-50 per human-handled ticket when AI could resolve it for $0.01-0.05.

## Core Users

| User | Role |
|------|------|
| End Customer | Asks questions via chat, voice, video, email |
| Support Agent | Handles escalated tickets, reviews AI decisions |
| Team Lead | Monitors team performance, manages routing rules |
| Manager | Views analytics, SLA compliance, cost metrics |
| Admin | Configures system, manages knowledge base, sets up integrations |

## Core Modules (20 Feature Areas)

### 1. Omni-Channel Communication
- Live website chat support (embeddable widget)
- Voice call support (phone, IVR replacement)
- Video support (KYC, complex issues) — **v2**
- Email ticket ingestion (async support)
- WhatsApp / SMS support (Twilio)
- Slack / Teams integration
- Mobile app support (native iOS/Android) — **v2**
- Social media support — **v2 (optional)**
- **Capabilities:** Unified conversation thread across channels, history sync, channel switching without losing context

### 2. AI Chatbot (GenAI + RAG)
- Knowledge-base powered chatbot
- Retrieval Augmented Generation (RAG) pipeline
- Multi-document search across sources
- Context-aware conversation with follow-up understanding
- Multi-language responses — **v2**
- Auto-generated responses with source citations
- AI suggestions for human agents
- **Data Sources:** Help center articles, product docs, FAQ, past support tickets, internal wiki

### 3. Voice AI Support
- Speech-to-text live transcription (Deepgram)
- AI voice agent responses (ElevenLabs TTS)
- Call recording and storage (S3)
- Voice tone analysis
- Real-time call assistance
- Voice bot answering FAQs
- Voice call summarization

### 4. Video Support System — **v2**
- Video call support (WebRTC)
- Screen sharing
- File sharing during calls
- Chat inside video calls
- AI transcript generation
- Call summary generation

### 5. NLP Intelligence Layer
- Intent detection (classify what the customer wants)
- Sentiment analysis (real-time, -1.0 to 1.0)
- Urgency classification (critical/high/medium/low)
- Topic clustering (group similar issues)
- Complaint detection
- Escalation detection (when AI should hand off)
- Language detection
- **Implementation:** Dual-LLM — Haiku for classification (batch, $0.001/ticket), Sonnet/GPT-4o for complex reasoning ($0.02/ticket)

### 6. Smart Ticketing System
- Automatic ticket creation from any channel
- Auto ticket categorization (AI-powered)
- Priority detection (critical/high/medium/low)
- Smart ticket routing (AI → right agent/team)
- SLA prediction and breach alerts
- Duplicate ticket detection
- Ticket summarization (AI-generated)

### 7. Agent Copilot (AI Assistant for Support Teams)
- Suggested replies for agents (context-aware)
- Knowledge base retrieval for agent queries
- Ticket summary generation
- Recommended troubleshooting steps
- AI-powered conversation drafting
- One-click response generation
- Auto email drafting
- Handoff from AI with full conversation context

### 8. Real-Time Call Monitoring
- Live call transcription
- Real-time sentiment detection during calls
- Agent performance monitoring
- AI intervention suggestions
- Escalation alerts
- Compliance monitoring (banking, PCI DSS)

### 9. Conversation Analytics Dashboard
- Customer satisfaction scoring (CSAT, target > 4.2/5)
- Sentiment analytics (trends, per-agent, per-category)
- Support resolution time (avg, p50, p95)
- First response time
- Call quality score
- Agent performance metrics
- AI vs Human resolution rate
- Cost per ticket (AI vs human)
- SLA compliance tracking

### 10. Continuous Learning System
- Learning from resolved tickets (feedback loop)
- Knowledge base auto-updates (from new resolutions)
- Feedback loop for model improvement
- Reinforcement learning from agent corrections
- Model retraining pipeline — **v2**
- Escalation pattern analysis (which intents always need humans?)

### 11. Knowledge Base Management
- Document upload (PDF, DOCX, TXT)
- PDF ingestion with parsing
- Website scraping for docs/FAQ
- Auto-chunking (configurable strategies)
- Embedding generation (OpenAI / Gemini Embedding 2)
- Version control (which KB version answered which query)
- Effectiveness scoring (did this answer resolve the issue?)

### 12. Real-Time Infrastructure
- WebSocket-based streaming (live chat, AI responses)
- Event streaming with Kafka / SQS (decoupled, scalable)
- Low-latency responses (< 30s auto-resolve target)
- Scalable microservices architecture
- Async task processing (ingestion, summarization, notifications)
- Distributed system support

### 13. Customer Context Engine
- Customer history lookup (past conversations, tickets)
- Previous ticket access with resolution details
- Account information retrieval (from CRM/core systems)
- Purchase history integration — **v2**
- Personalization engine (tailor responses based on context)

### 14. Security & Compliance
- PII detection and data masking
- Secure API authentication (JWT + API keys)
- Role-based access control (5-level hierarchy)
- Audit logs (every AI decision logged for compliance)
- GDPR / DPDPA compliance
- PCI DSS compliance for card data handling (banking)
- AI decision explainability (why was this classified as X?)

### 15. Integrations
- CRM integration (Salesforce, HubSpot) — **v2**
- Zendesk integration — **v2**
- Jira integration — **v2**
- Slack integration (notifications, agent workflows)
- Payment system integration — **v2**
- ERP integration — **v2**
- **v1:** Slack, email, Twilio (WhatsApp/SMS). Other integrations via webhook config.

### 16. Automation Features
- Auto reply generation (for common queries)
- Auto ticket closing (after resolution + feedback)
- Auto escalation (confidence threshold / SLA breach)
- Workflow automation (routing rules, SLA policies)
- SLA breach alerts (multi-channel notification)

### 17. Multi-Language Support — **v2**
- Automatic language detection
- AI translation (real-time)
- Cross-language support (customer in Hindi, agent sees English)

### 18. Admin Panel
- AI model configuration (model selection, temperature, limits)
- Knowledge base management (upload, version, effectiveness)
- Agent management (roles, skills, availability, teams)
- System monitoring (health, usage, latency)
- API key management (create, revoke, scope)
- Routing rules editor
- Escalation policies
- Channel configuration

### 19. Observability & Monitoring
- System logs (structured JSON, request_id tracing)
- AI response monitoring (accuracy, hallucination rate, confidence)
- Latency monitoring (p50, p95, p99)
- Error tracking (Sentry integration)
- Usage analytics (tokens, requests, cost per tenant)
- Health endpoints for every service

### 20. Developer APIs
- Support API (tickets, conversations, customer context)
- Chat API (widget chat, agent copilot)
- Voice API (transcribe, synthesize, calls)
- Knowledge Base API (documents, chunks, search)
- Webhook support (outbound events, inbound integrations)
- SDK support — **v2**

## Success Criteria
- 90% of routine queries auto-resolved by AI
- Average resolution time < 30 seconds for auto-resolved tickets
- Cost per ticket < $0.05 for AI-resolved (vs $15-50 for human)
- CSAT score > 4.2/5 for AI interactions
- Zero data leakage between tenants
- 99.9% uptime

## Scope: v1 vs v2

### v1 (MVP — 12 weeks)
Modules 1-3, 5-11, 13-16, 18-20 (core features within each). Channels: chat, email, WhatsApp/SMS, Slack, voice.

### v2 (Post-launch)
- Video support system (module 4)
- Multi-language support (module 17)
- Mobile native app (iOS/Android)
- Social media channel support
- CRM integrations (Salesforce, HubSpot, Zendesk, Jira)
- Payment/ERP integrations
- Purchase history in customer context
- Custom ML model training per tenant
- Model retraining pipeline
- On-premise deployment option
- Developer SDK

## User Flows

### Customer Support Flow
1. Customer opens chat widget / calls / sends email
2. AI detects intent and urgency
3. If auth required: verify identity (OTP, account lookup)
4. AI searches knowledge base for answer
5. AI responds with grounded answer + sources
6. If confidence < threshold: escalate to human with full context
7. After resolution: collect feedback, update analytics

### Agent Escalation Flow
1. AI flags ticket as "needs human"
2. Ticket appears in agent console with AI summary
3. Agent sees: customer history, sentiment, similar resolved tickets, AI's attempted response
4. Agent resolves and closes
5. Resolution is fed back to improve future AI responses

### Admin Setup Flow
1. Admin creates organization
2. Uploads knowledge base documents
3. Configures channels (chat widget code, voice number)
4. Sets routing rules and SLA policies
5. Invites support agents
6. Tests with sample queries
7. Goes live

## Milestones

| Phase | What | Target |
|-------|------|--------|
| v0.1 | Chat widget + RAG knowledge base + auto-replies | Week 2 |
| v0.2 | Intent classification + ticket management + agent console | Week 4 |
| v0.3 | Voice channel (Deepgram STT + ElevenLabs TTS) | Week 6 |
| v0.4 | Analytics dashboard + SLA tracking | Week 8 |
| v0.5 | Multi-tenant + billing + CRM integration | Week 10 |
| v1.0 | Production launch + first customer | Week 12 |

## Pricing

| Package | Price | Includes |
|---------|-------|----------|
| Starter | $500/mo | Chat widget, RAG KB, auto-replies, 5K tickets/mo |
| Pro | $2K/mo | + Voice, analytics, escalation routing, 25K tickets/mo |
| Enterprise | $5K+ setup + $2K/mo | + Video, CRM integration, custom agents, SLA mgmt, unlimited |

---

## Product Development Lifecycle (Applied)

> BRD → PRD → HLD → LLD → Sprint flow (Sudhanshu's framework)

### Current Status

```
BRD → PRD →
    ├── Requirements from customer           ✅ Banking support use case
    ├── Tech stack decisions                  ✅ FastAPI, Next.js, Supabase, LangGraph
    ├── Third party services                  ✅ OpenAI, Deepgram, Pinecone, Twilio, SendGrid
    ├── Feature details                       ✅ 7 modules (above)
    ├── Timeline breakdown                    ✅ v0.1-v1.0 milestones
    └── Sprint-wise delivery plan             ✅ 6 sprints (below)
            │
            ▼
    Customer Approval                         ⬜ Sell to Onsite / bank / SaaS
    NDA Sign-off                              ⬜
    Create Team:
            ├── PM                            → Dhruv
            ├── Lead                          → Claude Code
            ├── Devs                          → Dhruv + Claude Code
            └── Designer                      → v0.dev + Tailwind
                    │
                    ▼
            Design (UI/UX)                    ⬜ Wireframes (class will guide)
            Sprint Planning →
                    ├── Frontend (Web + Admin) ⬜
                    ├── Backend (APIs + AI)    ⬜
                    ├── Testing               ⬜
                    └── Mobile                 ⬜ (v2)
```

### Tech Stack

| Layer | Choice | Why |
|-------|--------|-----|
| Backend | FastAPI + WebSockets | Async, ML-friendly, real-time chat |
| Frontend | Next.js 15 + TypeScript + Tailwind | SSR, components, fast UI |
| Database | Supabase (PostgreSQL + pgvector) | Free tier, RLS, vectors native |
| Cache | Redis | FAQ caching, rate limiting, sessions |
| Vector DB | Pinecone / Supabase pgvector | RAG retrieval at scale |
| LLM | Claude Haiku (classify) + GPT-4o (reason) | Cost optimization |
| AI Orchestration | LangGraph | Multi-agent, typed state, supervisor |
| STT | Deepgram | Real-time, lowest latency |
| TTS | ElevenLabs | Most realistic AI voices |
| Notifications | Twilio (SMS) + SendGrid (email) | Global coverage |
| Auth | Supabase Auth + JWT | Free, built-in RLS |
| Monitoring | Sentry + structured logging | Error tracking, AI audit |
| Deployment | Docker + Railway / AWS ECS | Dev → prod pipeline |

### Third Party Services

| Service | Purpose | Cost (Startup Tier) |
|---------|---------|-------------------|
| OpenAI / Claude API | LLM for chat, classification, reasoning | $10-50/mo |
| Deepgram | Speech-to-text for voice channel | $4/1000 mins |
| ElevenLabs | Text-to-speech for AI voice | $5-22/mo |
| Pinecone | Vector DB for RAG | Free tier → $70/mo |
| Twilio | SMS notifications, phone numbers | Pay-per-use |
| SendGrid | Email notifications, templates | Free 100/day |
| Supabase | Database + Auth + Storage | Free tier → $25/mo |
| Sentry | Error tracking | Free tier |
| Vercel | Frontend hosting | Free tier |
| Railway | Backend hosting | $5/mo |

### Sprint-Wise Delivery Plan

| Sprint | Duration | Focus | Deliverables |
|--------|----------|-------|-------------|
| **1** | Week 1-2 | Design + DB + Auth | Wireframes, DB schema, Supabase auth, project scaffold |
| **2** | Week 3-4 | Backend APIs (core) | Ticket CRUD, KB CRUD, org/user management, REST endpoints |
| **3** | Week 5-6 | Frontend (web) | Chat widget, agent console, admin panel, API integration |
| **4** | Week 7-8 | AI/ML integration | RAG pipeline, intent classification, LangGraph agents |
| **5** | Week 9-10 | Voice + Analytics | Deepgram STT, ElevenLabs TTS, dashboard, SLA tracking |
| **6** | Week 11-12 | Testing + Deploy | E2E tests, bug fixes, Docker, production deploy |

### Sprint 1 — Foundation (Design + DB + Auth)
- [ ] Wireframe: chat widget, agent console, admin dashboard
- [ ] DB schema: organizations, users, tickets, messages, knowledge_base, embeddings
- [ ] Migrations + seed data
- [ ] Supabase Auth setup (email + OAuth)
- [ ] RLS policies for multi-tenant isolation
- [ ] Project scaffold (FastAPI routes/services/repos + Next.js pages)
- [ ] Docker Compose for local dev

### Sprint 2 — Backend APIs (Core CRUD)
- [ ] `/api/v1/tickets` — create, list, get, update, close
- [ ] `/api/v1/knowledge-base` — upload docs, list, delete
- [ ] `/api/v1/organizations` — create, manage, invite members
- [ ] `/api/v1/users` — profile, role management
- [ ] `/api/v1/messages` — send, receive, history
- [ ] Pagination, filtering, error handling
- [ ] API response format: `{data, error, message}`

### Sprint 3 — Frontend (Web + Admin)
- [ ] Embeddable chat widget (iframe / Web Component)
- [ ] Agent console: ticket queue, customer context, AI suggestions
- [ ] Admin panel: KB upload, routing rules, team management
- [ ] Real-time updates via WebSocket
- [ ] Loading, error, empty states

### Sprint 4 — AI/ML Integration
- [ ] RAG pipeline: ingest → chunk → embed → store → retrieve → answer
- [ ] Intent classification agent (LangGraph)
- [ ] Knowledge retrieval agent (LangGraph)
- [ ] Routing agent (auto-resolve vs escalate)
- [ ] Dual-LLM: Haiku for classification, GPT-4o for reasoning
- [ ] Audit logging for every AI decision

### Sprint 5 — Voice + Analytics
- [ ] Deepgram STT integration (real-time transcription)
- [ ] ElevenLabs TTS integration (AI voice responses)
- [ ] Analytics dashboard: resolution rate, CSAT, cost/ticket, SLA compliance
- [ ] SLA tracking with breach alerts
- [ ] Agent performance metrics

### Sprint 6 — Testing + Deploy
- [ ] Unit tests: ticket routing, intent classification, auth flows
- [ ] Integration tests: API endpoints, RAG pipeline, WebSocket
- [ ] E2E tests: customer support flow, agent escalation flow
- [ ] Bug fixes and edge cases
- [ ] Docker production build
- [ ] Deploy to Railway/AWS
- [ ] First customer onboarding

### Post-Deploy — Handover → Hypercare → Support Contract

| Phase | Duration | What Happens |
|-------|----------|-------------|
| **Handover** | Week 13-14 | Documentation, admin training, runbooks, knowledge transfer to client |
| **Hypercare** | 30-90 days | Bug hotfixes, AI accuracy monitoring, hallucination tracking, SLA monitoring, on-call |
| **Support Contract** | Monthly | Bug fixes, KB refresh, model updates, prompt tuning, uptime SLA |

**AI-specific hypercare:**
- [ ] Monitor AI resolution accuracy (target: 90%)
- [ ] Track hallucination rate (target: <1%)
- [ ] Monitor cost per query (target: <$0.05)
- [ ] Knowledge base effectiveness scoring
- [ ] Escalation pattern analysis (which intents always need humans?)
- [ ] Model performance comparison (Haiku vs GPT-4o accuracy/cost)

**Support contract = recurring revenue:** $5K setup becomes $2K/mo ongoing
