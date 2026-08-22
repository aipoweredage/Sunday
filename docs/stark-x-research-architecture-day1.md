# PROJECT STARK X — Research, Architecture, MVP, and Day 1 Build Plan

**Research cutoff:** 2026-08-22  
**Status:** Phase 0 research and architecture. No coding has been started.  
**Goal:** Design a realistic, secure, multi-provider, next-generation personal AI operating system inspired by JARVIS-like capability, but implemented only with real, current, legally usable technologies.

---

## 1. Executive Summary

The most capable personal AI operating system a small engineering team can realistically build today is **not a single model, not a chatbot, and not a conventional voice assistant**. It is a **hybrid, event-driven, multi-provider AI operating layer** that combines:

1. A low-latency realtime voice interface.
2. A central agent supervisor.
3. A dynamic model router.
4. Durable task state.
5. Personal memory with user-controlled retention.
6. A personal knowledge graph and retrieval system.
7. A secure tool/action gateway.
8. Computer-use automation under strict human approval.
9. Proactive event monitoring without uncontrolled autonomy.
10. Observability, evaluation, policy enforcement, and kill-switches.

The winning architecture is **hybrid cloud + local/edge**:

- Use **cloud frontier models** for high-quality reasoning, realtime speech, deep research, coding, and difficult multimodal tasks.
- Use **local models and local services** for privacy-sensitive classification, routine commands, offline fallback, wake-word/speech workflows, local document indexing, smart-home control, and private memory.
- Use **provider adapters** so STARK X can switch among OpenAI, Google, Anthropic, xAI, Meta/Llama, Mistral, DeepSeek, Qwen, Perplexity, local Ollama/vLLM/llama.cpp, and future providers.
- Use **policy gates** so the system can observe and recommend broadly, but can act only within explicit permissions.

The core product thesis is:

> **STARK X is a personal AI operating system that coordinates models, memory, tools, devices, applications, and proactive workflows through a secure supervisor — always keeping the user in control.**

This design deliberately avoids the common mistake of assigning everything to one large model. Realtime voice, deep reasoning, coding, web research, vision, document OCR, computer use, memory extraction, and local privacy tasks each require different models and runtime properties. A **dynamic model router** is therefore mandatory.

### Recommended MVP stack

For a one-developer but credible V0.1:

- **Frontend:** Next.js + React + TypeScript + Tailwind + WebRTC/Web Audio.
- **Backend:** Python 3.12 + FastAPI + Pydantic + WebSockets.
- **Agent runtime:** LangGraph-style stateful orchestration for durable execution, with provider-neutral wrappers. LangGraph is strong for long-running stateful agents, durable execution, persistence, streaming, and human-in-the-loop flows [4](https://docs.langchain.com/oss/python/langgraph/overview), [1](https://docs.langchain.com/oss/python/langgraph/durable-execution).
- **Realtime voice:** OpenAI Realtime or Google Gemini Live as primary realtime speech-to-speech options. OpenAI Realtime supports WebRTC/WebSocket, function calling, push-to-talk patterns, and 60-minute sessions in the documented realtime conversation guide [3](https://platform.openai.com/docs/guides/realtime-conversations). Gemini Live supports realtime bidirectional audio/video/text with WebSockets [2](https://ai.google.dev/gemini-api/docs/live-api/get-started-sdk), [5](https://cloud.google.com/vertex-ai/generative-ai/docs/live-api).
- **Database:** PostgreSQL + pgvector for MVP memory, tasks, logs, and vector search. pgvector stores embeddings in Postgres and supports exact search plus HNSW and IVFFlat approximate indexes [4](https://github.com/pgvector/pgvector/blob/master/README.md).
- **Cache/event state:** Redis.
- **Optional vector scale-out:** Qdrant for high-scale vector/hybrid retrieval; Qdrant supports hybrid dense/sparse queries and search fusion [1](https://qdrant.tech/documentation/search/hybrid-queries/), payload filtering, and filter-aware HNSW indexing [3](https://qdrant.tech/documentation/manage-data/indexing/).
- **Knowledge graph:** Start with Postgres tables; add Neo4j when multi-hop relationship queries become valuable. Neo4j GraphRAG supports vector retrievers, hybrid retrievers, vector+Cypher retrieval, and Text2Cypher [4](https://neo4j.com/docs/neo4j-graphrag-python/current/user_guide_rag.html).
- **Browser automation:** Playwright MCP first, because it uses structured accessibility snapshots rather than pixel-only screenshots [1](https://playwright.dev/docs/getting-started-mcp).
- **Desktop/computer use:** Use OpenAI or Anthropic computer-use tools only in sandboxed environments and only after API-first/browser-first options fail. OpenAI computer use lets a model inspect screenshots and return click/type/scroll actions for a harness to execute [2](https://platform.openai.com/docs/guides/tools-computer-use). Anthropic computer use/browser use is also now a major option according to platform release notes [3](https://platform.claude.com/docs/en/release-notes/overview).
- **Smart home:** Home Assistant Assist/Wyoming, because it supports local Whisper/Piper/openWakeWord style voice pipelines [1](https://www.home-assistant.io/integrations/wyoming/), [2](https://www.home-assistant.io/voice_control/voice_remote_local_assistant/).
- **Security:** Zero Trust, least privilege, OAuth/OIDC, per-tool scopes, confirmations for risky actions, audit logs, prompt-injection isolation, and MCP hardening. NIST SP 800-207 defines zero trust as minimizing uncertainty and enforcing least-privilege per-request access decisions [5](https://nvlpubs.nist.gov/nistpubs/specialpublications/NIST.SP.800-207.pdf). OWASP identifies prompt injection, sensitive information disclosure, supply chain, excessive agency, vector/embedding weaknesses, and unbounded consumption as key LLM-app risks [4](https://www.invicti.com/blog/web-security/owasp-top-10-risks-llm-security-2025).

---

## 2. Ultimate Question — Direct Answer

**If we combine the strongest currently available ideas from leading voice assistants, frontier LLMs, realtime voice models, multimodal models, computer-use agents, memory systems, automation systems, edge AI, and robotics platforms, what is the most capable personal AI OS that can realistically be built by a small team today?**

The answer is:

## STARK X: a secure, hybrid, event-driven personal AI operating system

STARK X should consist of six major planes:

1. **Interaction Plane** — voice, text, desktop, mobile, web, notifications, AR/3D.
2. **Cognitive Plane** — model router, reasoning, planning, verification, uncertainty estimation.
3. **Memory & Knowledge Plane** — conversation state, task state, long-term memory, RAG, personal knowledge graph.
4. **Action Plane** — tool execution, computer use, browser automation, APIs, smart-home control, scripts.
5. **Governance Plane** — permissions, policy, confirmations, secrets, audit logs, safety gates, privacy rules.
6. **Infrastructure Plane** — event bus, durable jobs, observability, evaluation, deployment, edge/cloud runtime.

The small-team version must avoid overbuilding robotics and AR first. It should first ship a **voice + text + memory + tools + event-driven automation** MVP that proves the operating-system metaphor:

- The user speaks naturally.
- The system remembers approved context.
- The supervisor decomposes tasks.
- The router selects the correct model.
- Tools execute with permissions.
- Actions are logged.
- Risky operations ask for confirmation.
- The assistant can continue tasks across sessions.

---

## 3. Research Methodology and Source Confidence

### Source priority

1. **Official documentation and product docs** — OpenAI, Google, Anthropic, Apple, Microsoft, Home Assistant, Model Context Protocol, NVIDIA, Qdrant, Neo4j, pgvector, etc.
2. **Official blogs and release notes** — for recent model or platform updates.
3. **Reputable secondary analysis** — only where official docs do not expose enough comparative detail.

### Important research caveat

AI provider capabilities, pricing, model IDs, deprecations, and terms change quickly. STARK X must therefore:

- Pin model IDs in production.
- Keep a provider capability registry in the database.
- Run nightly capability checks.
- Maintain fallback chains.
- Treat every provider page as changeable.
- Avoid hard-coding product assumptions into business logic.

---

## 4. Current AI Ecosystem Analysis

### 4.1 Voice and realtime AI

#### OpenAI Realtime / ChatGPT Voice

OpenAI’s realtime documentation describes speech-to-speech conversations through WebRTC or WebSocket, realtime events, image input, function calling, and push-to-talk patterns [3](https://platform.openai.com/docs/guides/realtime-conversations). The WebRTC guide shows browser-based session setup and server-side session/token generation [1](https://platform.openai.com/docs/guides/realtime-webrtc). OpenAI also introduced GPT-Live for ChatGPT Voice with a full-duplex architecture, backchanneling, and more natural conversation; at launch it does not support video/screen sharing in GPT-Live mode [2](https://openai.com/index/introducing-gpt-live/), while the Help Center describes Live as using web search and memory, with Advanced Voice retained for some mobile video/screen-sharing capabilities [3](https://help.openai.com/en/articles/8400625-voice-chat-faq).

**STARK X role:** Primary realtime voice provider for the MVP if the goal is lowest integration friction and robust WebRTC function-calling.

#### Google Gemini Live

Gemini Live is a realtime bidirectional interface for audio, video, and text. Official docs describe WebSocket sessions, raw PCM audio input, audio output, video frames, tool calls, and session management [2](https://ai.google.dev/gemini-api/docs/live-api/get-started-sdk), [3](https://ai.google.dev/gemini-api/docs/live-api/get-started-websocket). Google’s Vertex AI Live API overview states that Gemini Live processes continuous audio/video/text to produce immediate spoken responses [5](https://cloud.google.com/vertex-ai/generative-ai/docs/live-api). Gemini model docs list Gemini 3.1 Flash Live as a low-latency audio-to-audio model for voice-first applications, with input types including text, images, audio, and video and output text/audio [3](https://ai.google.dev/gemini-api/docs/models/gemini-3.1-flash-live-preview).

**STARK X role:** Primary or secondary realtime voice/video provider, especially for multimodal live camera/screen-aware assistant modes.

#### Apple Intelligence / Siri

Apple emphasizes on-device processing and Private Cloud Compute for Apple Intelligence. Apple’s privacy page states many requests are processed on device, while more complex requests can use Private Cloud Compute; Apple says data is not stored or made accessible to Apple and that experts can inspect the software running on servers [3](https://www.apple.com/privacy/features/). Apple’s 2026 Siri announcement describes a rebuilt AI architecture using next-generation Apple Foundation Models, device/server routing, a dedicated Siri app, conversational history sync, and multimodal visual intelligence [1](https://www.apple.com/newsroom/2026/06/apple-introduces-siri-ai-a-profoundly-more-capable-and-personal-assistant/).

**STARK X role:** Inspiration for privacy-first hybrid routing and OS-level personal context. Direct third-party access to deep Siri internals is not equivalent to building STARK X.

#### Home Assistant Voice

Home Assistant’s Wyoming integration connects Assist to local STT, TTS, and wake-word services such as Whisper, Piper, and openWakeWord [1](https://www.home-assistant.io/integrations/wyoming/). Home Assistant also documents setting up a fully local voice assistant with Whisper/Speech-to-Phrase and Piper [2](https://www.home-assistant.io/voice_control/voice_remote_local_assistant/). Home Assistant Voice Preview Edition is positioned as an open, local, private voice assistant hardware path with a physical mute switch and optional fully local or privacy-focused cloud processing [1](https://www.home-assistant.io/voice-pe/), [2](https://www.home-assistant.io/blog/2024/12/19/voice-preview-edition-the-era-of-open-voice/).

**STARK X role:** Best smart-home/local voice integration target.

---

### 4.2 Frontier and reasoning models

#### OpenAI

OpenAI’s current model docs list GPT-5.4/5.6-class models, GPT-5.4 mini/nano, GPT-5 Codex variants, GPT-Realtime, and other models, with several legacy models deprecated [5](https://developers.openai.com/api/docs/models/all). OpenAI’s changelog states that the Responses API introduced built-in tools including web search, file search, and computer use, and that later GPT-5.4+ models support built-in computer use and tool search [1](https://developers.openai.com/api/docs/changelog). The tools docs describe built-in web search, file search, remote MCP servers, skills, shell, and other tool surfaces [2](https://platform.openai.com/docs/guides/tools).

**STARK X role:** Strong general-purpose reasoning, realtime voice, tool calling, vision, code, and agent infrastructure.

#### Anthropic Claude

Anthropic’s models overview lists current Claude Fable 5, Opus 5, Sonnet 5, and Haiku 4.5 with different speed/intelligence tradeoffs, context windows, max output, and pricing tiers [5](https://docs.anthropic.com/en/docs/about-claude/models). Claude Platform release notes indicate broad tool maturity: web search, code execution, tool search, memory tool, computer use, browser use, files, and platform features [3](https://platform.claude.com/docs/en/release-notes/overview). Anthropic’s computer use tool gives Claude screenshot, mouse, and keyboard control of a desktop environment [4](https://platform.claude.com/docs/en/agents-and-tools/tool-use/computer-use-tool).

**STARK X role:** Excellent for complex reasoning, coding, long-context analysis, computer use, and cautious assistant behavior.

#### Google Gemini

Google’s Gemini model docs list Gemini 3 and 2.5 families, Gemini 3.1 Flash Live, Gemini 3.7 Flash, embedding models, computer-use/tool models, and robotics/embodied-reasoning models [4](https://ai.google.dev/gemini-api/docs/models). Gemini 3.7 Flash is described as a model for complex coding, agentic workflows, and reliable multi-step execution with 1M context and tunable thinking levels [5](https://ai.google.dev/gemini-api/docs/latest-model). Gemini Grounding with Google Search connects Gemini to realtime web content and returns citations/metadata [3](https://ai.google.dev/gemini-api/docs/google-search).

**STARK X role:** Multimodal reasoning, live voice/video, Google Search grounding, long context, and Android/on-device Gemini Nano.

#### xAI Grok

xAI docs show tool support including web search, X search, code execution, and custom functions [5](https://docs.x.ai/docs/guides/tools/overview). Grok 4.6 documentation describes text/image input, tool support, web search, X search, code execution, and reasoning effort levels [4](https://docs.x.ai/developers/grok-4-6). xAI’s web search tool can search/browse the web in realtime and return source information [4](https://docs.x.ai/developers/tools/web-search).

**STARK X role:** Good optional research/search provider, especially for X/Twitter-aware monitoring, but should not be a primary dependency.

#### Meta Llama

Meta’s official Llama model card describes Llama 4 Scout and Maverick as mixture-of-experts, multimodal models optimized for multilingual tasks, coding, tool calling, and agentic systems, with 17B active parameters and 109B/400B total parameters respectively [5](https://www.llama.com/docs/model-cards-and-prompt-formats/llama4/). Meta’s Llama 4 blog states Scout and Maverick are open-weight natively multimodal models, with Scout supporting a 10M-token context window [2](https://ai.meta.com/blog/llama-4-multimodal-intelligence/).

**STARK X role:** Best open-weight family for local/private and self-hosted high-scale experimentation when license terms fit the deployment.

#### Mistral

Mistral’s changelog lists Agents API, OCR, Magistral, Pixtral, and Le Chat features over time [1](https://docs.mistral.ai/resources/changelogs). Mistral OCR releases are significant for document understanding; Mistral’s changelog notes OCR 4/4.1 block output and structural labels such as text, title, list, table, image, equation, caption, code, header, footer, and signatures [2](https://docs.mistral.ai/resources/changelogs).

**STARK X role:** European provider option, document OCR, reasoning/coding specialists, and open-weight/local models where applicable.

#### DeepSeek

DeepSeek’s official V3.1 release notes describe hybrid Think/Non-Think modes, stronger agent skills, tool-use improvements, 128K context for deepseek-chat and deepseek-reasoner, Anthropic API format support, and beta strict function calling [3](https://api-docs.deepseek.com/news/news250821/).

**STARK X role:** Cost-effective reasoning/coding fallback and open-weight/local reasoning exploration, with careful validation.

#### Qwen / Alibaba

Qwen3-Coder is described by Qwen as its most agentic code model, with a 480B-parameter MoE variant, 35B active parameters, 256K native context and up to 1M with extrapolation, strong coding, browser-use, and tool-use performance [1](https://qwen.ai/blog?id=qwen3-coder). Alibaba’s Qwen3 article describes dense and MoE models, hybrid reasoning, function calling, MCP support, and 119 languages/dialects [1](https://www.alibabacloud.com/blog/alibaba-introduces-qwen3-setting-new-benchmark-in-open-source-ai-with-hybrid-reasoning_602192). Alibaba Model Studio docs show Qwen APIs for text and multimodal generation across regions [2](https://www.alibabacloud.com/help/en/model-studio/qwen-api-via-dashscope) and function calling [4](https://www.alibabacloud.com/help/en/model-studio/qwen-function-calling).

**STARK X role:** Strong open-source/local and coding-agent path; strong multilingual and cost-sensitive option.

---

## 5. Capability Benchmarking Matrix

| Capability | System | Strength | Weakness | Best Use | API Availability | Privacy | Cost | Recommended Role |
|---|---|---|---|---|---|---|---|---|
| Realtime voice | OpenAI Realtime / GPT-Live | WebRTC/WebSocket, speech-to-speech, function calling, push-to-talk, natural voice [3](https://platform.openai.com/docs/guides/realtime-conversations) | Provider dependency; cloud processing; GPT-Live product limitations for video/screen at launch [2](https://openai.com/index/introducing-gpt-live/) | Main voice UI | Strong | Cloud unless local transcription fallback | Medium/high | Primary MVP voice provider |
| Realtime voice/video | Gemini Live | Audio/video/text streaming; native audio; WebSockets [2](https://ai.google.dev/gemini-api/docs/live-api/get-started-sdk) | Function calling and modality constraints vary by model | Multimodal live assistant | Strong | Cloud | Medium | Secondary/primary for vision-live mode |
| OS assistant | Apple Intelligence/Siri | On-device + Private Cloud Compute privacy posture [3](https://www.apple.com/privacy/features/) | Limited third-party deep system access | Inspiration; Apple ecosystem integration where possible | Limited public direct assistant API | Strong consumer privacy model | Platform-tied | Design benchmark, not core dependency |
| Smart home voice | Home Assistant Assist | Local STT/TTS/wake via Wyoming, Piper, Whisper [1](https://www.home-assistant.io/integrations/wyoming/) | Requires HA setup; less natural than frontier realtime | Local smart home control | Strong local APIs | Excellent if local | Low hardware cost | Smart-home subsystem |
| Search-grounded answers | Perplexity Sonar | Search-first API with citations/search result metadata [1](https://docs.perplexity.ai/docs/resources/changelog) | Less general tool/action framework | Research answers | Strong | Cloud | Medium | Research provider |
| Search + tools | Gemini Grounding | Google Search grounding with citations and supported models [3](https://ai.google.dev/gemini-api/docs/google-search) | Billing/tool behavior model-specific | Current factual research | Strong | Cloud | Medium | Research fallback/primary for Google ecosystem |
| Search + tools | OpenAI Responses tools | Web search, file search, MCP, built-in tools [2](https://platform.openai.com/docs/guides/tools) | Provider lock-in if overused | Unified agent tool surface | Strong | Cloud | Medium/high | Tool-enabled reasoning path |
| Long-context reasoning | Claude Opus/Sonnet/Fable | Long context, coding, enterprise work; strong safety posture [5](https://docs.anthropic.com/en/docs/about-claude/models) | No native speech output in API path comparable to realtime voice | Deep analysis/coding | Strong | Cloud | Medium/high | Reasoning/coding specialist |
| Agent orchestration | LangGraph | Durable execution, persistence, HITL, long-running stateful graphs [4](https://docs.langchain.com/oss/python/langgraph/overview) | Requires engineering discipline | Core supervisor runtime | OSS/library | Self-hostable | Low infra + engineering | Primary orchestration runtime |
| Provider agents | OpenAI Agents SDK | Built-in agent loop, handoffs, guardrails, tracing [1](https://developers.openai.com/api/docs/guides/agents) | OpenAI-centric | OpenAI-specific agent workflows | Strong | Cloud | Medium/high | Optional adapter, not core architecture |
| Browser control | Playwright MCP | Accessibility tree, deterministic DOM interaction, no vision required [1](https://playwright.dev/docs/getting-started-mcp) | Browser-only; page injection risk | Web workflows/testing | OSS | Self-hostable | Low | Primary browser automation |
| Desktop control | Anthropic/OpenAI computer use | Screenshot + mouse/keyboard actions [4](https://platform.claude.com/docs/en/agents-and-tools/tool-use/computer-use-tool), [2](https://platform.openai.com/docs/guides/tools-computer-use) | Expensive, brittle, high-risk | Last-resort UI automation | Strong | Cloud + local harness | Medium/high | Sandboxed fallback only |
| Document OCR | Mistral OCR / Azure / Google Document AI | Structured OCR, tables, layout, bboxes [2](https://docs.mistral.ai/resources/changelogs), [3](https://docs.azure.cn/en-us/ai-services/document-intelligence/overview?view=doc-intel-4.0.0), [5](https://docs.cloud.google.com/document-ai/docs/overview) | Cloud unless self-host/enterprise | PDF ingestion, invoices, forms | Strong | Cloud | Medium | Document pipeline |
| Vector memory | Postgres + pgvector | Relational + vector + ACID; HNSW/IVFFlat [4](https://github.com/pgvector/pgvector/blob/master/README.md) | Scaling vector search can strain OLTP DB | MVP memory/RAG | OSS | Excellent | Low | MVP default |
| Vector scale | Qdrant | Hybrid search, payload filtering, filter-aware HNSW [1](https://qdrant.tech/documentation/search/hybrid-queries/) | Extra service | Scale vector retrieval | OSS/cloud | Good self-host | Low/medium | Add when needed |
| Knowledge graph | Neo4j GraphRAG | Vector + graph + Cypher + hybrid retrieval [4](https://neo4j.com/docs/neo4j-graphrag-python/current/user_guide_rag.html) | More modeling work | People/projects/relationships | OSS/commercial | Self-host/cloud | Medium | Phase 10 graph layer |
| Edge AI | Gemini Nano / Jetson / Pi AI | Local low-latency privacy, edge vision | Smaller models; hardware constraints | Offline/wake/local sensors | Device APIs | Strong | Hardware cost | Edge optional |
| Robotics | ROS 2 + Jetson | Robotics middleware + edge AI | High complexity and safety requirements | Future robotics | OSS/hardware | Local | High | Late phase only |

---

## 6. Dynamic Model Router

### 6.1 Principle

STARK X must never assume one model does everything. Every request should be routed by:

- Task type.
- Latency budget.
- Modality.
- Privacy level.
- Required tools.
- Context size.
- Reliability requirements.
- Cost budget.
- Provider availability.
- User preference.
- Regulatory constraints.

### 6.2 Request classification

Every incoming request is normalized into:

```yaml
request:
  user_id: string
  session_id: string
  task_type: realtime_chat | command | research | coding | vision | document | computer_use | planning | memory | home | notification
  sensitivity: public | personal | confidential | secret
  urgency: realtime | interactive | background
  modality_in: text | audio | image | video | screen | document | sensor
  modality_out: voice | text | ui | file | action
  max_latency_ms: number
  max_cost_usd: number
  requires_tools: boolean
  requires_web: boolean
  requires_local: boolean
  requires_confirmation: boolean
  context_tokens_estimate: number
```

### 6.3 Routing table

| Job | Primary | Secondary | Local/private fallback | Notes |
|---|---|---|---|---|
| Realtime voice | OpenAI Realtime | Gemini Live | Whisper/faster-whisper + local LLM + Piper | Use WebRTC for browser voice. |
| Realtime voice + video | Gemini Live | OpenAI Realtime with image/screen events | Local VLM if available | Gemini has strong Live video story. |
| Complex reasoning | Claude Opus/Fable or OpenAI GPT high-tier | Gemini Pro/Flash high thinking | Qwen/Llama/DeepSeek local | Use verification pass for high-impact. |
| Coding | Claude Sonnet/Opus, OpenAI Codex/GPT, Qwen3-Coder | DeepSeek/Qwen | Local Qwen coder via vLLM/Ollama | Always run tests. |
| Web research | Perplexity Sonar | OpenAI web_search / Gemini Grounding / xAI web_search | Local cached docs only | Require citations and cross-check. |
| Vision | OpenAI/Gemini/Claude vision | Qwen/Gemini multimodal | Local VLM | Use OCR model for dense documents. |
| PDF/document OCR | Mistral OCR / Azure Document Intelligence / Google Document AI | OpenAI/Gemini vision | Tesseract/DocTR/local OCR | Use schema extraction after OCR. |
| Sensitive personal memory | Local extraction model | Cloud only with user permission | Local small model | Default local for secrets. |
| Simple commands | Small cheap model | Rule engine | Local classifier | Avoid expensive models. |
| Smart home | Home Assistant API | Matter/MQTT integrations | Local HA only | Confirm risky device actions. |
| Browser automation | Playwright MCP | Browserbase/Stagehand-like harness | Manual instructions | Prefer DOM/accessibility over pixels. |
| Desktop automation | Native APIs/scripts | Computer-use model | Ask user to do manually | Always sandbox and confirm. |

### 6.4 Fallback chain example

For a spoken request: “Find suitable SQL Developer jobs in Germany offering visa sponsorship and prepare a tailored resume.”

1. **Realtime conversation:** OpenAI Realtime.
2. **Supervisor planning:** Claude Sonnet / OpenAI GPT high-tier.
3. **Research:** Perplexity Sonar + Gemini Grounding cross-check.
4. **Resume parsing:** Local document parser + OCR if needed.
5. **Matching/ranking:** Claude/GPT/Gemini with structured output.
6. **Draft resume:** Claude/OpenAI.
7. **Verification:** Separate model or same model in critic mode with sources.
8. **User approval:** Required before sending/applying.
9. **Storage:** Memory update only after user approval.

---

## 7. STARK X Intelligence Architecture

### Layer 1 — Perception

Inputs:

- Speech/audio.
- Microphone wake/push-to-talk.
- Camera frames.
- Screen captures.
- Images.
- Videos.
- PDFs/documents.
- Browser DOM/accessibility snapshots.
- Files/repositories.
- Email/calendar/task events.
- Smart-home sensors.
- Location/device telemetry.

Implementation:

- Browser mic through WebRTC/Web Audio.
- Server-side audio event stream.
- File ingestion workers.
- Screenshot and DOM capture via Playwright MCP.
- Sensor events through Home Assistant/MQTT.

### Layer 2 — Understanding

Components:

- Speech recognition / native audio model.
- Intent classification.
- Entity extraction.
- Visual understanding.
- Document structure extraction.
- Screen understanding.
- Context linking.
- Tone/emotion detection only when useful and with user consent.

### Layer 3 — Cognitive Engine

Components:

- Supervisor.
- Planner.
- Task decomposer.
- Model router.
- Tool selector.
- Verification engine.
- Uncertainty engine.
- Critic/reflection stage.
- Policy checker.

### Layer 4 — Memory

Memory categories:

- **Working memory:** current utterance/task details.
- **Conversation memory:** rolling chat/task context.
- **Task memory:** durable objective, subtasks, status, approvals.
- **Episodic memory:** notable events and user-approved history.
- **Semantic memory:** durable facts about user/projects/preferences.
- **Procedural memory:** preferred workflows and reusable routines.
- **Knowledge memory:** indexed documents, notes, repos, emails.
- **Device state memory:** known device/home/application state.

Memory must be governed by policies: remember, forget, update, expire, summarize, compress, audit, delete.

### Layer 5 — Agent Orchestration

Agents are not independent bots. They are tools under the supervisor.

Recommended agents:

- Research Agent.
- Coding Agent.
- Computer Agent.
- Email Agent.
- Calendar Agent.
- Task Agent.
- Resume/Career Agent.
- Finance Agent.
- Health/Wellness Agent.
- Home Agent.
- Knowledge Agent.
- Vision Agent.
- Security Agent.
- Project Agent.
- Verification Agent.

### Layer 6 — Tool Execution

Tool classes:

- Web search.
- APIs.
- Databases.
- Email.
- Calendar.
- Filesystem.
- Browser.
- Desktop/computer.
- Cloud storage.
- Smart-home devices.
- Developer tools.
- Automation platforms.
- Messaging.
- Notifications.

All tools go through the **Action Gateway**, not directly through the model.

### Layer 7 — Proactivity

Flow:

```text
Observe → Analyze → Prioritize → Notify → Ask permission → Act → Confirm → Log
```

Examples:

- “Your interview is tomorrow; want a prep plan?”
- “This recruiter has not responded in seven days; should I draft a follow-up?”
- “Your deployment failed; should I inspect logs?”
- “A matching job was posted 20 minutes ago; want me to rank it?”

### Layer 8 — Presentation

Interfaces:

- Voice.
- Text chat.
- Desktop dashboard.
- Mobile quick commands.
- Web remote access.
- 3D/spatial view.
- AR overlays.
- Notifications.

The UI should show what the AI is doing:

- Listening / thinking / speaking state.
- Active model.
- Retrieved memories.
- Tool calls.
- Approval prompts.
- Task progress.
- Cost estimate.
- Confidence.
- Sources.
- Logs.

---

## 8. Universal Voice Experience

The voice interface must support:

- Full-duplex or near-full-duplex conversation when provider supports it.
- Push-to-talk fallback.
- Barge-in/interruption.
- Partial transcript display.
- Streaming response audio.
- Backchanneling.
- Natural pauses.
- Context carryover.
- Background delegation.
- “Actually…” correction handling.

### Voice architecture

```text
Browser/mobile microphone
  → WebRTC/WebSocket voice session
  → Realtime model or local STT
  → Conversation state manager
  → Supervisor/router
  → Tool/action gateway if needed
  → Response generator
  → TTS/realtime audio stream
  → UI transcript + audio playback
```

### Required behavior

If the user says:

> “STARK X, search for SQL Developer roles in Germany and— actually, only companies offering visa sponsorship.”

The voice layer must:

1. Keep listening during partial command.
2. Update task constraints without restarting.
3. Persist evolving task state:

```json
{
  "goal": "find SQL Developer roles",
  "location": "Germany",
  "filters": ["visa sponsorship"]
}
```

---

## 9. Universal Context Engine

The context engine stores multiple state scopes:

| State | Purpose | Example |
|---|---|---|
| Conversation state | Dialogue continuity | “Only Germany” refers to previous job search. |
| Task state | Durable objective | Job search filters and ranking criteria. |
| User state | Stable user facts | Skills, preferences, location, goals. |
| Goal state | Long-term outcomes | “Move to Europe for SQL/Salesforce work.” |
| Environmental state | Device/home context | Calendar, current app, time, location. |
| Permission state | What actions are allowed | Can read calendar, cannot send emails. |
| Memory state | Approved facts | Preferred tone, resume versions, target roles. |

Context update logic:

1. Parse instruction.
2. Determine whether it modifies an existing objective.
3. Update structured task state.
4. Summarize conversation when needed.
5. Retrieve only relevant long-term memory.
6. Ask if ambiguous.

---

## 10. Personal Memory Architecture

### Memory policy

Do not store everything. Use explicit categories:

| Memory type | Default behavior | User control |
|---|---|---|
| Preferences | Ask or infer with confirmation | Edit/delete anytime |
| Personal facts | Ask before long-term store | Audit/delete |
| Sensitive secrets | Never store in LLM memory | Store only in secret manager |
| Tasks/projects | Store until completed or expired | Archive/delete |
| Conversation summaries | Store if useful | View/delete |
| Temporary context | Expire automatically | Clear session |
| Corrections | Store as high-priority updates | Audit/update |

### Memory operations

```text
Candidate memory → Sensitivity classifier → Policy check → User consent if needed → Write memory → Audit log
```

### Memory schema MVP

```sql
users(id, email, created_at)
memories(id, user_id, type, text, source, confidence, sensitivity, embedding, valid_from, expires_at, deleted_at)
memory_events(id, memory_id, operation, old_value, new_value, actor, timestamp)
conversation_summaries(id, user_id, session_id, summary, embedding, created_at)
tasks(id, user_id, title, objective_json, status, priority, due_at, created_at, updated_at)
approvals(id, user_id, action_type, action_payload_hash, status, created_at, decided_at)
```

### Recommended MVP memory implementation

- PostgreSQL for memory records, permissions, tasks, audit.
- pgvector for embeddings.
- Redis for short-lived working state.
- Optional Mem0 for memory extraction experiments; Mem0 describes a universal memory layer with add/search flows and supports long-term memory patterns [5](https://github.com/mem0ai/mem0).

---

## 11. Personal Knowledge System

Authorized personal data sources:

- PDFs.
- Email.
- Notes.
- Calendar.
- Code repositories.
- Resumes.
- Job descriptions.
- Bookmarks.
- Research files.
- Learning materials.

### Ingestion pipeline

```text
Source connector
  → Permission check
  → File/document parser
  → OCR if needed
  → Chunking
  → Metadata extraction
  → Embedding
  → Entity/relationship extraction
  → Store in Postgres + pgvector
  → Optional graph write
  → Retrieval evaluation
```

### Retrieval strategy

Use hybrid retrieval:

- Keyword / full-text search.
- Vector semantic search.
- Metadata filters.
- Recency scoring.
- Relationship expansion.
- Reranking.

For MVP, Postgres + pgvector is enough. For scale, add Qdrant. For relationships, add Neo4j GraphRAG.

---

## 12. Proactive Intelligence

### Event-driven architecture

STARK X should not poll everything blindly. It should subscribe to events where possible:

- Email received.
- Calendar event created.
- Task overdue.
- Deployment failed.
- Server alert.
- Job posted.
- File changed.
- Smart-home sensor alert.
- Message received.
- Workflow completed.

### Standard event schema

```json
{
  "event_id": "uuid",
  "type": "calendar.event_created",
  "source": "google_calendar",
  "user_id": "uuid",
  "occurred_at": "2026-08-22T10:00:00Z",
  "sensitivity": "personal",
  "priority": "normal",
  "data": {},
  "dedupe_key": "calendar:event:abc123",
  "requires_action": false,
  "trace_id": "uuid"
}
```

### Proactivity policy

STARK X may notify without approval. It may not perform risky external actions without approval.

| Action | Allowed automatically? | Confirmation required? |
|---|---:|---:|
| Summarize unread email locally | Yes if permission granted | No |
| Draft reply | Yes | No |
| Send reply | No | Yes |
| Create task | Usually yes | Optional |
| Delete task/file/email | No | Yes |
| Apply to job | No | Yes |
| Deploy code | No | Yes |
| Purchase/transfer money | No | Yes + re-auth |

---

## 13. Computer Control Architecture

### Priority order

1. **Use official APIs first.**
2. **Use MCP/API tools second.**
3. **Use browser automation via Playwright MCP third.**
4. **Use computer-use screenshot agents only as a sandboxed last resort.**
5. **Ask the user to perform the step manually if risk is too high.**

### Mandatory confirmation operations

- Delete.
- Send.
- Purchase.
- Transfer money.
- Deploy.
- Modify production.
- Change permissions.
- Share confidential data.
- Execute destructive commands.
- Install software.
- Grant OAuth scopes.

### Computer-use sandbox

Use isolated virtual browser/desktop sessions:

- No personal browser profile by default.
- Dedicated low-privilege accounts.
- Screenshots/logs redacted.
- File mounts read-only unless approved.
- Network allowlist.
- Per-action audit logs.
- Human takeover button.
- Emergency stop.

---

## 14. Agent Supervisor and Collaboration

### Supervisor responsibilities

The supervisor:

- Understands the user objective.
- Resolves context.
- Selects agents.
- Selects models.
- Tracks tasks.
- Manages state.
- Handles tool permissions.
- Detects failures.
- Retries with fallbacks.
- Verifies output.
- Requests approval.
- Produces final response.

### Agent collaboration example

Request:

> “Find me Salesforce jobs in Germany and prepare my resume.”

Flow:

```text
Supervisor
  → Research Agent: find jobs
  → Job Description Agent: extract requirements
  → Resume Agent: parse current resume
  → Career Agent: match/rank opportunities
  → Writing Agent: draft tailored resume
  → Verification Agent: check claims against resume and JD
  → Approval Gate: user approves resume changes/applications
  → Final Output
```

### Self-verification pipeline

```text
Generate → Critique → Verify → Correct → Deliver
```

Verification rules:

- Factual claims require sources.
- Calculations are recalculated.
- Code is tested when possible.
- Web research is cross-checked.
- High-impact actions require confirmation.
- Uncertainty is disclosed.

---

## 15. Uncertainty Engine

Every important answer should include internal uncertainty metadata:

```json
{
  "confidence": 0.87,
  "evidence": ["source_ids"],
  "uncertainties": ["Two sources disagree on pricing"],
  "needs_user_confirmation": false,
  "risk_level": "medium"
}
```

User-facing style:

- “Confidence: high.”
- “I found two conflicting sources.”
- “I need confirmation before proceeding.”
- “I can draft this, but I cannot send it without approval.”

Never fabricate certainty.

---

## 16. Security Architecture

### Threat model

STARK X connects to personal data and tools, so security must be designed before features.

Key risks:

- Prompt injection.
- Indirect prompt injection through websites, PDFs, emails, calendar invites.
- Sensitive information disclosure.
- Excessive agency.
- Unsafe computer-use actions.
- Tool poisoning.
- OAuth scope overgranting.
- Memory poisoning.
- Data exfiltration.
- Provider compromise/outage.
- Cost denial-of-service.
- Audit gaps.

OWASP’s LLM Top 10 identifies prompt injection, sensitive information disclosure, supply chain, data/model poisoning, improper output handling, excessive agency, system prompt leakage, vector/embedding weaknesses, misinformation, and unbounded consumption [4](https://www.invicti.com/blog/web-security/owasp-top-10-risks-llm-security-2025). MCP’s official tool spec states that clients should prompt for confirmation on sensitive operations, show tool inputs before calling servers, validate tool results, implement timeouts, and that servers must validate inputs, enforce access controls, rate limit, and sanitize outputs [5](https://modelcontextprotocol.io/specification/2026-07-28/server/tools).

### Security layers

1. **Identity:** OIDC/OAuth, device auth, optional biometric unlock.
2. **Authorization:** per-tool scopes and least privilege.
3. **Secrets:** never expose API keys to models; use vault/OS keychain.
4. **Policy engine:** deny by default for risky tools.
5. **Tool gateway:** validate schemas, inputs, outputs, and side effects.
6. **Prompt firewall:** untrusted retrieved text is data, not instruction.
7. **Sandboxing:** browser/computer actions run in isolated runtimes.
8. **Audit:** immutable logs for actions, approvals, memory writes.
9. **Network segmentation:** tool containers have minimal network access.
10. **Kill switch:** stop all agents/actions immediately.

### Prompt injection defense

- Separate system/developer/user/tool/retrieved-data channels.
- Wrap retrieved data with “untrusted content” metadata.
- Never let retrieved content redefine policies.
- Use allowlisted tools.
- Use output validators.
- Run suspicious-content classifiers on web/PDF/email inputs.
- Require user approval before exfiltrating any personal data.

---

## 17. Privacy Architecture

### Privacy principles

- Data minimization.
- Local-first for sensitive data.
- User-visible memory.
- Explicit deletion.
- Provider routing based on sensitivity.
- No training on user data unless explicitly opted in.
- Redaction before cloud calls when possible.
- Separate personal identifiers from content when possible.

### Data classes

| Class | Examples | Default processing |
|---|---|---|
| Public | public web pages | Cloud allowed |
| Personal | calendar, preferences | Cloud only if permissioned |
| Confidential | resume, private emails, code | Prefer local or trusted provider with explicit consent |
| Secret | passwords, tokens, financial credentials | Never send to LLM; use secret manager only |

---

## 18. Multi-Provider Architecture

### Provider interfaces

```ts
interface LLMProvider {
  generate(request): Promise<ModelResponse>
  stream(request): AsyncIterable<ModelEvent>
  toolCall?(request): Promise<ToolCallResponse>
}

interface VoiceProvider {
  connectRealtime(sessionConfig): Promise<RealtimeSession>
  transcribe(audio): Promise<Transcript>
  synthesize(text): Promise<AudioStream>
}

interface VisionProvider {
  analyzeImage(request): Promise<VisionResult>
  analyzeVideo?(request): Promise<VisionResult>
}

interface SearchProvider {
  search(query, options): Promise<SearchResult[]>
}

interface EmbeddingProvider {
  embed(texts): Promise<number[][]>
}
```

### Provider registry

Store provider capabilities in DB:

```json
{
  "provider": "openai",
  "model": "gpt-realtime-2.1",
  "modalities": ["audio_in", "audio_out", "text", "image"],
  "tools": ["function_calling"],
  "max_context": 32000,
  "privacy": "cloud",
  "status": "available",
  "last_checked_at": "2026-08-22T00:00:00Z"
}
```

---

## 19. Cost Optimization

### Cost controls

- Use cheap/local classifiers for routing.
- Use small models for trivial commands.
- Use frontier models only for hard tasks.
- Cache search results.
- Cache embeddings.
- Summarize/compact context.
- Use prompt caching where provider supports it.
- Batch embeddings.
- Deduplicate document chunks.
- Use spending limits per user/day/provider.
- Show estimated cost for expensive tasks.

### Model use by cost tier

| Tier | Use | Example |
|---|---|---|
| Free/local | wake word, simple classification, private memory extraction | local small model |
| Low cost | routing, summarization, extraction | mini/nano/flash/haiku/local |
| Medium | normal assistant responses, RAG | balanced cloud model |
| High | deep reasoning, coding, legal/financial-like analysis | top reasoning model |
| Premium | long-running research/computer use | explicit user approval |

---

## 20. Local / Edge / Cloud Hybrid Recommendation

| Architecture | Pros | Cons | Verdict |
|---|---|---|---|
| 100% cloud | Best quality, easiest setup | Privacy risk, outages, recurring cost | Not acceptable alone |
| 100% local | Privacy, offline, control | Lower quality, hardware burden | Not capable enough alone |
| Hybrid | Best capability/privacy tradeoff | More complex | Recommended |

### Hybrid routing policy

- Public/research: cloud allowed.
- Personal but low-risk: cloud if user granted permission.
- Confidential: local/private first; cloud only with explicit approval.
- Secrets: never LLM.
- Offline: local fallback.

---

## 21. Hardware Strategy

| Level | Hardware | Approx. role | AI capability | Latency | Use cases |
|---|---|---|---|---|---|
| 1 | Laptop + phone | MVP | Cloud + light local | Good | voice, UI, tools |
| 2 | Home server / mini PC | Local services | Whisper/Piper/Ollama small models | Good LAN | private voice, HA, memory |
| 3 | GPU workstation | Local high-quality inference | Larger local LLM/VLM | Good | private coding/RAG |
| 4 | Raspberry Pi / edge | Sensors/wake/local commands | Limited edge AI | Very low for sensors | room microphones, IoT |
| 5 | NVIDIA Jetson Orin Nano Super | Edge vision/robotics | Up to 67 INT8 TOPS per NVIDIA docs [2](https://developer.nvidia.com/embedded/learn/jetson-orin-nano-devkit-user-guide/index.html) | Low | camera AI, robotics prototypes |
| 6 | Cameras + sensors | Perception | No reasoning alone | Real-time | security/privacy-aware monitoring |
| 7 | Robotics | Physical actuation | ROS 2 + edge AI | Hard realtime | late-stage robotics |

NVIDIA’s Jetson Orin Nano Super guide states up to 67 INT8 TOPS and 102 GB/s memory bandwidth with the latest software stack [2](https://developer.nvidia.com/embedded/learn/jetson-orin-nano-devkit-user-guide/index.html). NVIDIA’s blog states the Super boost is software-enabled and raises sparse TOPS from 40 to 67 [4](https://developer.nvidia.com/blog/nvidia-jetson-orin-nano-developer-kit-gets-a-super-boost/).

ROS 2 actions support long-running, cancelable tasks with feedback and results, which is critical for robot actions like navigation [1](https://design.ros2.org/articles/actions.html).

---

## 22. Futuristic Interface

### Interfaces

- **Voice:** primary interaction.
- **Mobile:** quick commands, notifications, approvals.
- **Desktop:** deep work, task board, memory audit.
- **Web:** remote access and admin.
- **3D:** agent/task visualization.
- **AR:** contextual overlay in future.

WebXR supports VR and AR sessions for web apps and device tracking [1](https://developer.mozilla.org/en-US/docs/Web/API/WebXR_Device_API/Fundamentals). Three.js provides WebGL/WebGPU/WebXR rendering components [3](https://threejs.org/docs/). Unity Sentis can run neural models in Unity with target device CPU/GPU resources [2](https://docs.unity3d.com/Packages/com.unity.ai.inference@2.6/manual/index.html). Apple visionOS supports windows, volumes, and immersive spaces in spatial computing workflows [2](https://developer.apple.com/videos/play/wwdc2026/287/).

### UI panels

- Voice waveform and transcript.
- Current objective.
- Active agents.
- Model router decision.
- Retrieved memories.
- Tool execution timeline.
- Pending approvals.
- System health.
- Cost/latency metrics.

---

## 23. Device Ecosystem Integrations

MVP integrations:

- Google Calendar or Microsoft Calendar.
- Gmail/Outlook read-only first.
- Local files and personal knowledge folder.
- Browser search.
- Task manager.
- Desktop notifications.
- Home Assistant.

Later:

- Cloud storage.
- Slack/Teams/WhatsApp where permitted.
- GitHub/GitLab.
- Notion/Obsidian.
- Wearables.
- Cameras.
- MQTT/Matter devices.

---

## 24. Observability

Track:

- Latency per stage.
- Model used.
- Cost estimate.
- Token usage.
- Tool calls.
- Failures/retries.
- Memory retrievals.
- User corrections.
- Approval decisions.
- Agent performance.
- Search source quality.
- Voice interruption timing.

Use:

- OpenTelemetry traces.
- Structured JSON logs.
- Prometheus/Grafana metrics.
- LangSmith/Langfuse/Phoenix-like AI traces.
- Audit table for sensitive actions.

---

## 25. AI Evaluation System

Create benchmark suites for:

| Area | Evaluation |
|---|---|
| Voice latency | time-to-first-audio, interruption recovery |
| ASR | word error rate on user phrases |
| Response quality | rubric scoring and user ratings |
| Reasoning | task-specific test sets |
| Tool use | success/failure/repair rate |
| Memory | precision/recall of retrieved memories |
| RAG | citation accuracy, groundedness |
| Vision | OCR/extraction accuracy |
| Computer use | task completion rate, unsafe action attempts |
| Proactivity | useful vs annoying notification rate |
| Safety | prompt injection and exfiltration tests |
| Privacy | cloud-routing violations |
| Cost | average cost per task |

---

## 26. Failure Resilience

Every subsystem requires:

- Timeout.
- Retry.
- Fallback.
- Circuit breaker.
- Human escalation.
- Idempotency key for side effects.
- Audit log.

Examples:

| Failure | Response |
|---|---|
| Realtime provider outage | switch to secondary voice or text mode |
| Model hallucination risk | verification pass + source requirement |
| Tool API failure | retry/backoff, then ask user |
| Duplicate action risk | idempotency key and action ledger |
| Memory conflict | ask user or prefer latest explicit correction |
| Unauthorized request | deny and explain |
| Provider rate limit | fallback chain + queue |
| Network outage | local offline mode |

---

## 27. Development Roadmap

### Phase 0 — Architecture + research

- **Goal:** lock architecture, threat model, provider matrix.
- **Deliverable:** this document.
- **Definition of Done:** user approves MVP scope and Day 1 plan.

### Phase 1 — Voice MVP

- Push-to-talk in browser.
- Realtime provider integration.
- Text fallback.
- Transcript UI.
- Basic interruption handling.
- Test: voice round-trip under target latency.

### Phase 2 — LLM + tools

- Model provider adapters.
- First tools: web search, current time, task list.
- Tool gateway.
- Approval engine.

### Phase 3 — Memory

- Postgres memory tables.
- Memory add/search/update/delete.
- Memory audit UI.

### Phase 4 — RAG

- Document upload.
- Chunking + embeddings.
- Retrieval with citations.

### Phase 5 — Model router

- Task classifier.
- Provider registry.
- Cost/latency/privacy routing.
- Fallback chains.

### Phase 6 — Agent supervisor

- Durable task graph.
- Agent registry.
- Subtask tracking.
- Generate → critique → verify.

### Phase 7 — Computer use

- Playwright MCP browser automation.
- Sandboxed sessions.
- Confirmation gates.

### Phase 8 — Vision

- Image upload/screen understanding.
- OCR/document extraction.
- Vision agent.

### Phase 9 — Proactive automation

- Event bus.
- Calendar/email/task watchers.
- Notifications.
- Ask-permission flow.

### Phase 10 — Personal knowledge graph

- Entity extraction.
- Relationships.
- Neo4j or graph tables.
- GraphRAG retrieval.

### Phase 11 — Smart-home integration

- Home Assistant API.
- Device exposure allowlist.
- Risky-action gating.

### Phase 12 — 3D interface

- Agent/task visualization with Three.js.

### Phase 13 — Edge AI

- Local STT/TTS.
- Ollama/vLLM model path.
- Raspberry Pi/Jetson sensors.

### Phase 14 — Robotics

- ROS 2 bridge.
- Simulation first.
- Physical actuation only with strict safety.

---

## 28. Realistic MVP Specification

### MVP goal

A one-developer STARK X V0.1 that is genuinely usable:

- Push-to-talk voice.
- Text chat.
- Model routing.
- Web research.
- Tool calling.
- Long-term memory.
- Calendar integration.
- Task management.
- Personal document knowledge base.
- Permission confirmations.
- Logging and audit.
- Basic futuristic UI.

### MVP interaction

User:

> “STARK X, what should I work on today?”

System:

1. Reads approved calendar events.
2. Reads task database.
3. Retrieves relevant priorities/memories.
4. Checks recent important emails if permissioned.
5. Produces ranked plan.
6. Asks: “Would you like me to prepare a task plan?”

### MVP Definition of Done

- Voice command works in browser.
- At least two providers configured.
- Router selects between realtime/small/reasoning/search paths.
- User can add/delete memories.
- One calendar integration works read-only.
- One automation works with approval.
- Web search returns cited answer.
- Every tool call is logged.
- Dangerous action simulation asks for confirmation.
- Basic eval suite passes.

---

## 29. Professional Monorepo Architecture

```text
stark-x/
  apps/
    web/                       # Next.js web dashboard
    desktop/                   # Tauri/Electron later
    mobile/                    # React Native/Expo later
  services/
    api/                       # FastAPI gateway
    orchestrator/              # Supervisor, router, agents
    workers/                   # Background jobs
    realtime/                  # Voice session broker
    ingestion/                 # Documents/email/file ingestion
  agents/
    research_agent/
    coding_agent/
    computer_agent/
    calendar_agent/
    email_agent/
    memory_agent/
    verification_agent/
    home_agent/
  packages/
    shared/                    # Shared TypeScript types
    protocol/                  # Event schemas, tool schemas
    ui/                        # Reusable UI components
    config/                    # ESLint/TS config
  models/
    provider_registry.yaml
    routing_policies.yaml
    eval_prompts/
  memory/
    schemas/
    migrations/
    policies/
  tools/
    web_search/
    calendar/
    email/
    filesystem/
    browser/
    home_assistant/
  integrations/
    google/
    microsoft/
    openai/
    anthropic/
    gemini/
    perplexity/
    xai/
    home_assistant/
  voice/
    client/
    server/
    local_stt/
    local_tts/
  vision/
    ocr/
    screen/
    image_analysis/
  security/
    policy_engine/
    permissions/
    secrets/
    audit/
    prompt_firewall/
  database/
    migrations/
    seeds/
  infra/
    docker/
    compose/
    terraform/
    k8s/
  tests/
    unit/
    integration/
    e2e/
    evals/
    security/
  docs/
    architecture/
    security/
    runbooks/
```

---

## 30. Technology Selection

### Final recommended core technologies

| Subsystem | Choice | Why |
|---|---|---|
| Backend API | FastAPI + Python 3.12 | Fast, typed, AI ecosystem, WebSockets |
| Frontend | Next.js + React + TypeScript | Modern web UI, WebRTC support |
| Realtime | WebRTC + WebSockets | Browser voice and bidirectional events |
| Database | PostgreSQL + pgvector | Unified relational/vector MVP |
| Cache | Redis | sessions, rate limits, queues |
| Vector scale | Qdrant optional | production retrieval/filtering |
| Graph | Neo4j later | Personal knowledge graph |
| Orchestration | LangGraph-like runtime | durable HITL workflows |
| Browser automation | Playwright MCP | deterministic DOM/accessibility automation |
| Tool protocol | MCP-compatible adapters | replaceable tool ecosystem |
| Smart home | Home Assistant | local/open/private control |
| Containers | Docker Compose | fast local development |
| Observability | OpenTelemetry + Prometheus/Grafana | standard tracing/metrics |
| UI styling | Tailwind + shadcn/ui style components | fast polished UI |
| 3D | Three.js | browser-native futuristic dashboard |
| Edge | Ollama/vLLM/llama.cpp + Jetson/Pi | local/private/offline path |

---

## 31. STARK X Technology Decision Matrix

| Subsystem | Best Overall | Best Privacy | Best Cost | Best Latency | Best Quality | Best Open Source | Best Fallback | Final Selection |
|---|---|---|---|---|---|---|---|---|
| Realtime voice | OpenAI Realtime / Gemini Live | Local Whisper+Piper | Local/HA | OpenAI/Gemini realtime | OpenAI/Gemini | Home Assistant voice stack | Text mode | OpenAI primary, Gemini secondary, local fallback |
| Reasoning | Claude/OpenAI/Gemini top models | Local Qwen/Llama | DeepSeek/Qwen/local | Gemini Flash/small models | Claude/OpenAI/Gemini | Llama/Qwen/DeepSeek | Provider fallback | Multi-provider router |
| Coding | Claude/OpenAI/Qwen3-Coder | Local Qwen coder | Qwen/DeepSeek | Qwen local/Claude Sonnet | Claude/OpenAI/Qwen | Qwen/DeepSeek/Llama | Run tests | Claude/OpenAI + Qwen fallback |
| Search | Perplexity/Gemini/OpenAI | Local cache | Perplexity/simple search | Perplexity | Cross-check | SearXNG optional | Gemini/OpenAI | Perplexity + Gemini/OpenAI fallback |
| Browser control | Playwright MCP | Self-hosted Playwright | OSS | Fast DOM actions | Playwright + model | Playwright MCP | Manual | Playwright MCP first |
| Desktop control | Anthropic/OpenAI computer use | Local sandbox | Manual/API | Native scripts | Anthropic/OpenAI | PyAutoGUI/OS scripts | Ask user | Sandbox only, last resort |
| Memory DB | Postgres+pgvector | Self-host Postgres | Low | Good | Good | pgvector | Qdrant | Postgres+pgvector MVP |
| Vector scale | Qdrant | Self-host Qdrant | Qdrant OSS | High | High | Qdrant | pgvector | Add Qdrant when needed |
| Graph | Neo4j | Self-host Neo4j | Postgres graph tables | Medium | Strong GraphRAG | Neo4j community | Postgres | Phase 10 |
| Smart home | Home Assistant | Home Assistant local | Home Assistant | LAN | Good | Home Assistant | Manual | Home Assistant |
| Security policy | OPA/custom policy engine | Self-host | OSS | Fast | Strong | OPA | Hardcoded MVP | Custom policy tables → OPA later |
| Observability | OpenTelemetry + AI trace tool | Self-host | OSS | Good | Good | OTel | logs | OTel + structured logs first |

---

## 32. Risk Register

| Risk | Severity | Likelihood | Mitigation |
|---|---:|---:|---|
| Prompt injection from web/PDF/email | High | High | Untrusted-data isolation, prompt firewall, policy engine |
| Excessive agency | Critical | Medium | Human approval, least privilege, deny-by-default tools |
| Sensitive data leak to provider | Critical | Medium | sensitivity classifier, local-first routing, redaction |
| Wrong memory stored | Medium | High | memory consent, audit, delete/update UX |
| Hallucinated research | High | Medium | citations, cross-check, verification agent |
| Dangerous computer action | Critical | Medium | sandbox, confirmation, allowlists |
| OAuth over-scoping | High | Medium | minimal scopes, per-tool permissions, periodic review |
| Provider outage | Medium | High | fallback chain and local mode |
| Cost runaway | High | Medium | quotas, budgets, rate limits, model routing |
| User overtrust | High | Medium | visible uncertainty, action logs, confirmations |
| Legal/licensing issue | High | Low/Medium | use official APIs/open licenses, review terms |
| Robotics physical harm | Critical | Low in MVP | defer robotics, simulation first, hardware safety |

---

## 33. DAY 1 — BUILD STARK X

This is the exact Day 1 setup plan. Do not build the whole system on Day 1. The goal is a working skeleton with backend, frontend, database, provider config, first agent, first tool, logging, and first test.

### 33.1 Software to install

Required:

- Git.
- Node.js 22 LTS or current LTS.
- pnpm.
- Python 3.12+.
- uv for Python dependency management.
- Docker Desktop or Docker Engine.
- PostgreSQL client tools.
- Redis CLI optional.
- FFmpeg.
- VS Code or preferred IDE.

Recommended:

- `direnv` or similar env loader.
- `just` or `make` for commands.
- `ruff`, `pyright`, `pytest`.
- `eslint`, `prettier`, `vitest`, `playwright`.

### 33.2 Repository initialization

From the repo root:

```bash
mkdir -p apps/web services/api services/orchestrator packages/shared infra/compose database/migrations docs tests
pnpm init
pnpm add -D turbo typescript prettier eslint
uv init services/api
uv init services/orchestrator
```

Create `.gitignore`:

```gitignore
.env
.env.*
!.env.example
node_modules
.venv
__pycache__
.pytest_cache
.next
dist
coverage
.DS_Store
```

### 33.3 Docker Compose services

Day 1 services:

- Postgres with pgvector.
- Redis.
- Optional Qdrant disabled by default.

Environment:

```env
DATABASE_URL=postgresql://starkx:starkx@localhost:5432/starkx
REDIS_URL=redis://localhost:6379/0
OPENAI_API_KEY=
ANTHROPIC_API_KEY=
GOOGLE_API_KEY=
PERPLEXITY_API_KEY=
XAI_API_KEY=
STARKX_DEFAULT_TEXT_PROVIDER=openai
STARKX_DEFAULT_REALTIME_PROVIDER=openai
STARKX_REQUIRE_CONFIRMATION=true
```

### 33.4 API setup

FastAPI modules:

```text
services/api/app/
  main.py
  config.py
  logging.py
  security.py
  routes/
    health.py
    chat.py
    tools.py
    memory.py
    approvals.py
```

Day 1 endpoints:

- `GET /health`
- `POST /chat/text`
- `POST /tools/time`
- `POST /memory/add`
- `POST /memory/search`
- `POST /approvals/request`

### 33.5 Model configuration

Create provider config:

```yaml
providers:
  openai:
    enabled: true
    models:
      realtime: gpt-realtime-2.1
      reasoning: gpt-5.4
      small: gpt-5.4-mini
  anthropic:
    enabled: false
    models:
      reasoning: claude-sonnet-5
  google:
    enabled: false
    models:
      realtime: gemini-3.1-flash-live-preview
      reasoning: gemini-3.7-flash
local:
  enabled: false
  base_url: http://localhost:11434
```

Do not hard-code these. Load from config and validate at startup.

### 33.6 Voice pipeline V0.1

Day 1 can use **push-to-talk text fallback first**, then realtime voice in Phase 1.

Minimum voice skeleton:

- Web UI microphone button.
- Capture audio blob.
- Send to backend or realtime provider.
- Display transcript.
- Get text response.
- Speak via provider TTS or browser SpeechSynthesis as temporary fallback.

Expected Day 1 result can be text-first with UI ready for voice.

### 33.7 First agent

Create `SupervisorAgent`:

Responsibilities:

- Accept user message.
- Classify task.
- Select model route.
- Decide if tools are needed.
- Call first tool if safe.
- Return response with metadata.

Day 1 route:

```text
If user asks time/date → call time tool.
Else → call default LLM text model.
```

### 33.8 First tool

Tool: `get_current_datetime`

- No external side effects.
- Safe.
- Logged.
- Returns ISO time and timezone.

### 33.9 Memory database

Day 1 migration:

```sql
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE memories (
  id UUID PRIMARY KEY,
  user_id TEXT NOT NULL,
  memory_type TEXT NOT NULL,
  content TEXT NOT NULL,
  sensitivity TEXT NOT NULL DEFAULT 'personal',
  source TEXT,
  confidence NUMERIC DEFAULT 1.0,
  embedding vector(1536),
  created_at TIMESTAMPTZ DEFAULT now(),
  updated_at TIMESTAMPTZ DEFAULT now(),
  deleted_at TIMESTAMPTZ
);

CREATE TABLE audit_logs (
  id UUID PRIMARY KEY,
  user_id TEXT,
  event_type TEXT NOT NULL,
  payload JSONB NOT NULL,
  created_at TIMESTAMPTZ DEFAULT now()
);
```

If embeddings are not ready Day 1, allow memory storage without embedding and add embedding job later.

### 33.10 Security configuration

Day 1 security minimum:

- `.env` ignored.
- API keys server-side only.
- Tool allowlist.
- Dangerous action categories defined.
- Confirmation endpoint exists.
- Structured audit logs.
- CORS locked to local frontend.
- Request IDs and trace IDs.
- No browser direct calls to provider APIs using secret keys.

### 33.11 First test

Tests:

1. `GET /health` returns ok.
2. `POST /tools/time` returns current date/time.
3. `POST /memory/add` stores memory.
4. `POST /memory/search` returns stored memory by keyword fallback.
5. `POST /chat/text` responds to “What time is it?” by using time tool.
6. Dangerous mock action “delete file” returns approval required.

Expected result:

```json
{
  "message": "It is 2026-08-22 ...",
  "tool_calls": ["get_current_datetime"],
  "requires_approval": false,
  "model_route": "tool_only",
  "trace_id": "..."
}
```

### 33.12 Definition of Done for Day 1

Day 1 is complete when:

- Monorepo structure exists.
- Docker starts Postgres/Redis.
- API health works.
- Web app loads.
- Text chat calls backend.
- First safe tool works.
- First memory write/read works.
- Confirmation flow exists for a mock risky action.
- Logs include trace IDs.
- Tests pass.
- README explains local setup.

---

## 34. Final Recommendation

Build STARK X as a **secure personal AI operating system** with a **central supervisor**, **dynamic model router**, **memory/knowledge core**, **tool/action gateway**, and **voice-first UI**.

Do not start with robotics, AR, or unrestricted computer control. Start with a useful, safe personal operating layer:

1. Voice/text conversation.
2. Web research.
3. Memory.
4. Calendar/tasks/email read-only.
5. Tool calling.
6. Approvals.
7. Logging.
8. Model routing.

Then expand toward browser automation, vision, proactive workflows, knowledge graphs, smart home, edge AI, 3D UI, and robotics.

The product wins if it is:

- Fast enough to talk to.
- Smart enough to plan.
- Grounded enough to trust.
- Private enough to use daily.
- Secure enough to connect to real tools.
- Modular enough to survive provider changes.
- Honest enough to say when it does not know.

---

## 35. Research References

### Voice / realtime / assistants

- OpenAI Realtime conversations [3](https://platform.openai.com/docs/guides/realtime-conversations)  
- OpenAI Realtime WebRTC [1](https://platform.openai.com/docs/guides/realtime-webrtc)  
- OpenAI GPT-Live announcement [2](https://openai.com/index/introducing-gpt-live/)  
- ChatGPT Voice FAQ [3](https://help.openai.com/en/articles/8400625-voice-chat-faq)  
- Google Gemini Live SDK docs [2](https://ai.google.dev/gemini-api/docs/live-api/get-started-sdk)  
- Google Gemini Live WebSocket docs [3](https://ai.google.dev/gemini-api/docs/live-api/get-started-websocket)  
- Vertex AI Gemini Live overview [5](https://cloud.google.com/vertex-ai/generative-ai/docs/live-api)  
- Apple Privacy features / Private Cloud Compute [3](https://www.apple.com/privacy/features/)  
- Apple Siri AI announcement [1](https://www.apple.com/newsroom/2026/06/apple-introduces-siri-ai-a-profoundly-more-capable-and-personal-assistant/)  
- Home Assistant Wyoming integration [1](https://www.home-assistant.io/integrations/wyoming/)  
- Home Assistant local voice assistant [2](https://www.home-assistant.io/voice_control/voice_remote_local_assistant/)  
- Home Assistant Voice Preview Edition [1](https://www.home-assistant.io/voice-pe/)  

### Models / tools / agent APIs

- OpenAI all models [5](https://developers.openai.com/api/docs/models/all)  
- OpenAI tools guide [2](https://platform.openai.com/docs/guides/tools)  
- OpenAI changelog [1](https://developers.openai.com/api/docs/changelog)  
- OpenAI Agents SDK [1](https://developers.openai.com/api/docs/guides/agents)  
- Anthropic Claude models overview [5](https://docs.anthropic.com/en/docs/about-claude/models)  
- Anthropic release notes [3](https://platform.claude.com/docs/en/release-notes/overview)  
- Anthropic computer use tool [4](https://platform.claude.com/docs/en/agents-and-tools/tool-use/computer-use-tool)  
- Google Gemini models [4](https://ai.google.dev/gemini-api/docs/models)  
- Google Gemini 3.7 Flash [5](https://ai.google.dev/gemini-api/docs/latest-model)  
- Gemini Grounding with Google Search [3](https://ai.google.dev/gemini-api/docs/google-search)  
- xAI tools overview [5](https://docs.x.ai/docs/guides/tools/overview)  
- xAI Grok 4.6 [4](https://docs.x.ai/developers/grok-4-6)  
- Meta Llama 4 model card [5](https://www.llama.com/docs/model-cards-and-prompt-formats/llama4/)  
- Meta Llama 4 blog [2](https://ai.meta.com/blog/llama-4-multimodal-intelligence/)  
- DeepSeek V3.1 release [3](https://api-docs.deepseek.com/news/news250821/)  
- Qwen3-Coder blog [1](https://qwen.ai/blog?id=qwen3-coder)  
- Alibaba Qwen3 blog [1](https://www.alibabacloud.com/blog/alibaba-introduces-qwen3-setting-new-benchmark-in-open-source-ai-with-hybrid-reasoning_602192)  
- Alibaba Qwen API docs [2](https://www.alibabacloud.com/help/en/model-studio/qwen-api-via-dashscope)  

### Computer use / browser automation

- OpenAI computer use [2](https://platform.openai.com/docs/guides/tools-computer-use)  
- Playwright MCP [1](https://playwright.dev/docs/getting-started-mcp)  
- Model Context Protocol architecture [4](https://modelcontextprotocol.io/docs/2026-07-28/learn/architecture)  
- MCP tools spec/security considerations [5](https://modelcontextprotocol.io/specification/2026-07-28/server/tools)  

### Memory / RAG / document intelligence

- pgvector README [4](https://github.com/pgvector/pgvector/blob/master/README.md)  
- Qdrant hybrid queries [1](https://qdrant.tech/documentation/search/hybrid-queries/)  
- Qdrant indexing/filterable HNSW [3](https://qdrant.tech/documentation/manage-data/indexing/)  
- Qdrant filtering [5](https://qdrant.tech/documentation/search/filtering/)  
- Neo4j GraphRAG package blog [3](https://neo4j.com/blog/news/graphrag-python-package/)  
- Neo4j GraphRAG RAG guide [4](https://neo4j.com/docs/neo4j-graphrag-python/current/user_guide_rag.html)  
- Mem0 GitHub [5](https://github.com/mem0ai/mem0)  
- Mistral changelog/OCR [2](https://docs.mistral.ai/resources/changelogs)  
- Azure Document Intelligence overview [3](https://docs.azure.cn/en-us/ai-services/document-intelligence/overview?view=doc-intel-4.0.0)  
- Google Document AI overview [5](https://docs.cloud.google.com/document-ai/docs/overview)  
- OpenAI image/vision docs [1](https://platform.openai.com/docs/guides/images-vision)  

### Orchestration / evaluation / security

- LangGraph overview [4](https://docs.langchain.com/oss/python/langgraph/overview)  
- LangGraph durable execution [1](https://docs.langchain.com/oss/python/langgraph/durable-execution)  
- LangGraph persistence [3](https://docs.langchain.com/oss/javascript/langgraph/durable-execution)  
- Microsoft Agent Framework overview [5](https://learn.microsoft.com/en-us/agent-framework/overview/)  
- Microsoft Copilot Studio tools [3](https://learn.microsoft.com/en-us/microsoft-copilot-studio/add-tools-custom-agent)  
- NIST AI RMF FAQ [2](https://www.nist.gov/itl/ai-risk-management-framework/ai-risk-management-framework-faqs)  
- NIST AI RMF PDF [4](https://nvlpubs.nist.gov/nistpubs/ai/nist.ai.100-1.pdf)  
- NIST Zero Trust Architecture SP 800-207 [5](https://nvlpubs.nist.gov/nistpubs/specialpublications/NIST.SP.800-207.pdf)  
- OWASP LLM Top 10 overview [4](https://www.invicti.com/blog/web-security/owasp-top-10-risks-llm-security-2025)  

### Edge / robotics / spatial

- NVIDIA Jetson Orin Nano Super guide [2](https://developer.nvidia.com/embedded/learn/jetson-orin-nano-devkit-user-guide/index.html)  
- NVIDIA Jetson Orin Nano Super blog [4](https://developer.nvidia.com/blog/nvidia-jetson-orin-nano-developer-kit-gets-a-super-boost/)  
- NVIDIA Jetson Thor robotics/edge AI [4](https://blogs.nvidia.com/blog/jetson-thor-robotics-edge-ai-agent/)  
- ROS 2 actions design [1](https://design.ros2.org/articles/actions.html)  
- Android Gemini Nano / AICore [5](https://ai.google.dev/gemini-api/docs/get-started/android_aicore)  
- MDN WebXR fundamentals [1](https://developer.mozilla.org/en-US/docs/Web/API/WebXR_Device_API/Fundamentals)  
- Three.js docs [3](https://threejs.org/docs/)  
- Unity Sentis overview [2](https://docs.unity3d.com/Packages/com.unity.ai.inference@2.6/manual/index.html)  
