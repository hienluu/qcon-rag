# Theme review — 29 themes, generated 2026-12-07

Model momento/Qwen/Qwen4-35B-A3B. Sessions listed most typical first; ⚠ marks ones the model thinks don't belong.

## 0. Agent runtime platforms  ·  15 sessions (BOS 10, SF 1, NYC 3, LDN 1)

Area: **Agent platforms**

*Your agent demo works — now make it survive restarts, retries, cost spikes and a hundred internal teams building on it.*

This cluster is about the plumbing beneath agents rather than the agents themselves: how teams move a working demo onto infrastructure that survives restarts, retries, long waits, bursty load and a hundred internal consumers [1][4][5][6]. The stated problem is consistent across talks — the agent loop (decide, call tools, wait on a human, recover) tends to live in memory or in framework glue code, and that is where state, explainability and reliability leak away [1][5][12]. A second shared pressure is economics: tokens, repeated inference and ever-growing context windows are described as the dominant cost and latency bottleneck once agents run continuously [13][14][10]. What matters now is that several speakers explicitly position their talk as the report from the other side of the demo-to-production gap, which makes this a set of hard-won patterns rather than a framework survey [1][6][15].

Nearby: Debugging production agents, Agent serving infrastructure, Agent governance and audit

**Sessions**
- Beyond Sandboxes: Architecting Durable Runtimes for AI Agents (BOS)
- Building Agents for Production: Lessons from a LangChain SRE Agent in Production (NYC)
- Building an AI Gateway Without Frameworks: One Platform, Many Agents (LDN)
- Actors for Agents: Patterns for Production AI (BOS)
- Batch Intelligence at Scale: Cost-Efficient Multi-Agent LLM Workflows with Built-In Resilience (BOS)
- Solving Context Bloat: Semantic Tool Routing in Multi-Server MCP Environments (BOS)
- Make Each Token Count: Compression, Caching, and Retrieval for Production LLM Context (NYC)
- Bring AI Agents to Millions of People Where They Already Text (SF)
- Autonomous Marketing at Klaviyo: Architecting Composer and 1:1 Personalization at Scale (BOS)
- Multi-Agent Patterns from Spotify’s AI Powered Advertising Platform (BOS)
- Beyond the Prototype: Scaling Framework Agnostic AI Agent Infrastructure with Ray (BOS)
- Open Source Agentic Inference: Unlocking the Harness with vLLM (NYC)
- Klaviyo Customer Agent: Building Bi-Directional Conversational Commerce at Scale (BOS)
- Building GenAI Platform at DoorDash (BOS)
- From Models to Agents: Building Context-Aware Consumer AI at Scale at DoorDash (BOS)

**Lenses**
- Staff: You will learn the concrete failure modes: prompt-chain frameworks collapsing into locks and ad-hoc state machines [1], monolithic agents becoming slow and hard to debug [9], and naive truncation destroying agent trajectories [13].
- Architect: The recurring structural question is where the agent loop lives and who owns state — durable execution substrates [1][5], gateway-owned loops [15], server-side harnesses [14], or framework-agnostic deployment layers [4] — and each choice trades framework leverage against lock-in and control.
- Director: Several talks frame this as a build-vs-let-teams-own decision [6] and a cost question measured in dollars per completed task rather than token price [14], with batch/offline work as an explicit lever for trading latency against inference spend [3].

## 1. Debugging production agents  ·  15 sessions (BOS 5, SF 7, NYC 1, LDN 2)

Area: **Agent platforms**

*The agent demo wowed everyone — now how do you prove it is good enough to ship, catch it when it fails silently, and improve it without breaking something else?*

This cluster is about the gap between an agent that demos well and one that survives production: [1] frames 90% of enterprise agents as stuck in POC for want of a systematic evaluation process, and [4] describes non-deterministic behaviour cracking under real workloads. The problem space spans the whole lifecycle — designing and budgeting context [2][15][12], gating releases with simulation and calibrated judges [1][13][9], detecting silent failures in traces [10][14], and deciding which layer to change when something goes wrong [11][7]. It matters now because several of these talks describe the same failure pattern from different angles: teams improve agents by hand-tracing individual incidents, which [7] and [11] both describe as producing brittle one-off patches rather than durable system improvements. A second thread is organisational — [3] describes turning 200 non-specialists into agent builders, and [6] and [9] describe org-level structures (adaptive-system operating patterns, a centralised AI risk platform) that outlive any single agent.

Nearby: Agent governance and audit, Agent runtime platforms, Agent knowledge and memory

**Sessions**
- Skills, Memory, or Fine-Tuning? The Engineering Loop Behind Production Agents (SF)
- Async Agents in Production: Failure Modes and Fixes (LDN)
- Data-Driven Optimization of AI Agents: From Hand-Tuned Harnesses to Model-Harness Co-Training (SF)
- The Right 300 Tokens Beat 100k Noisy Ones: The Architecture of Context Engineering (LDN)
- Your Agents Lack Context: Here's How to Fix 'You're absolutely right!"' (SF)
- Silent Agent Failures: Detect and Fix Them Before Your Customers Notice (SF)
- From Demo to Production: Why Agentic AI Systems Fail—and How to Fix Them (BOS)
- Beyond Prompting: Context Engineering for Production-Grade AI (BOS)
- From AI Agent Demo to Production: Automated Testing and Evaluation (BOS)
- From Signal To Impact: The Eval Loop Behind Doordash’s Agentic Ordering System (NYC)
- How Airbnb Guardrailed Its AI Customer Support Agent (SF)
- From Consumers to Builders: Turning 200 of our Team into Agent Creators in 2 Weeks (BOS)
- Adaptive Systems in Production: What Recommendation Systems Can Teach Us About Agents (SF)
- Dreams on Paper: How Agents Learn from Experience (SF)
- Opening the Black Box: Critical Explainability for AI Agent Tool Selection with Kiji Inspector (BOS)

**Approaches**
- **Simulation and calibrated judges**: Simulation and calibrated judges as the ship gate — From AI Agent Demo to Production: Automated Testing and Evaluation (BOS); From Signal To Impact: The Eval Loop Behind Doordash’s Agentic Ordering System (NYC); The Right 300 Tokens Beat 100k Noisy Ones: The Architecture of Context Engineering (LDN); How Airbnb Guardrailed Its AI Customer Support Agent (SF); Adaptive Systems in Production: What Recommendation Systems Can Teach Us About Agents (SF)
- **Context engineering as architecture**: Context engineering as architecture — Beyond Prompting: Context Engineering for Production-Grade AI (BOS); The Right 300 Tokens Beat 100k Noisy Ones: The Architecture of Context Engineering (LDN); Your Agents Lack Context: Here's How to Fix 'You're absolutely right!"' (SF); From Consumers to Builders: Turning 200 of our Team into Agent Creators in 2 Weeks (BOS)
- **Guardrails and deterministic control**: Deterministic control and guardrails around a non-deterministic core — How Airbnb Guardrailed Its AI Customer Support Agent (SF); From Demo to Production: Why Agentic AI Systems Fail—and How to Fix Them (BOS); Silent Agent Failures: Detect and Fix Them Before Your Customers Notice (SF); Async Agents in Production: Failure Modes and Fixes (LDN)
- **Trace observability and failure taxonomies**: Trace-level observability and failure taxonomies — Silent Agent Failures: Detect and Fix Them Before Your Customers Notice (SF); Async Agents in Production: Failure Modes and Fixes (LDN); Adaptive Systems in Production: What Recommendation Systems Can Teach Us About Agents (SF); Dreams on Paper: How Agents Learn from Experience (SF)
- **Failure-to-fix improvement loops**: Improvement loops: turning a bad trace into a durable change — Skills, Memory, or Fine-Tuning? The Engineering Loop Behind Production Agents (SF); Data-Driven Optimization of AI Agents: From Hand-Tuned Harnesses to Model-Harness Co-Training (SF); Dreams on Paper: How Agents Learn from Experience (SF); Silent Agent Failures: Detect and Fix Them Before Your Customers Notice (SF)

**Lenses**
- Staff: You will be building the harness, not the model: [13] describes intent-aware rubrics, transcript builders and fixed tool responses, [10] describes validators that reject, repair or flag a call inline, and [8] describes replaying a prior session with a lesson applied to confirm it generalises.
- Architect: The recurring structural question is where to put determinism: [4] describes constraining the model behind a validated intermediate representation, [9] describes deterministic sanitization ahead of classifiers, and [15] and [2] describe context as a designed resource with explicit budgets — each trades model flexibility for reviewable, testable behaviour.
- Director: Cost and risk show up as first-class design constraints: [14] describes token growth and error compounding in long-running agents, [2] and [3] describe managing token consumption and getting legal and security on side, and [9] describes a single agent's safety stack growing into a shared AI risk platform.

## 2. Agent knowledge and memory  ·  11 sessions (BOS 4, SF 2, NYC 1, LDN 4)

Area: **Agent platforms**

*Your agents can reason, but they can't see what your data means, what your team already decided, or what they learned last run.*

These sessions describe the layer beneath the agent: the data, semantics, context and memory that determine whether an agent's reasoning is grounded or invented. The stated problem is that enterprise data was built for analysts and applications, not for a non-deterministic, token-hungry, latency-sensitive reasoning loop issuing thousands of unpredictable queries per minute [1], and that schemas describe structure but not meaning, so intent changes silently and downstream accuracy decays [8]. A second cluster argues that agents themselves are stateless — they see a final output and none of the reasoning, dead ends or learned lessons, so teams of agents re-learn the same things every run [6] and personalization and long-term adaptation stay capped by context-window heuristics [9]. For a technical leader this is the difference between a demo and a system you can put in front of users: trust, cost and governance all land in the data and knowledge layer rather than in the model choice.

Nearby: Agent runtime platforms, Debugging production agents, Agent governance and audit

**Sessions**
- Building the Context Engine AI Agents Need (BOS)
- From Retrieval to Reasoning: Building Production-Ready Agentic AI Systems with Knowledge Graphs (BOS)
- Context Engineering: Building the Knowledge Engine AI Agents Need (LDN)
- Architecting the Data Layer for AI Agents: From Transactional Systems to MCP and Semantic Models (BOS)
- Your Agents Have Amnesia: Lessons from Building a Memory Layer for Multi-Agent Systems (SF)
- Explicit Semantics for AI Applications: Ontologies in Practice (LDN)
- Beyond Context Windows: Building Cognitive Memory for AI Agents (LDN)
- From Datasets to Data Products: Powering Trusted AI for Social Impact (SF)
- From Natural Language to Trusted AI: A Hybrid Architecture for Safe, Accurate, and Context-Aware AI Query Generation (BOS)
- Avoid AI Concept Creep with a Knowledge Graph Created in Hours (LDN)
- The Art of Knowing: A Memory Layer for Agents and Product (NYC)

**Lenses**
- Staff: You get concrete build decisions rather than patterns in the abstract: ingestion and layered memory design [9], why per-agent memory and shared knowledge cannot be one table with a scope column [6], what breaks when you stitch vector, graph and relational stores [6], and how to keep aggregations deterministic and LLM-independent [3].
- Architect: The recurring structural question is where to draw the deterministic/non-deterministic boundary and what sits underneath it: [1] frames that boundary as the biggest reliability lever and adds routing between transactional systems and lakes, agent-ready serving layers, and MCP servers that must scale and stay secure under agent traffic, while [3] pushes all aggregation outside the model and [4] layers reasoning on a graph foundation for provenance and explainable decision paths.
- Director: This is where agent budgets and trust are won or lost: [1] names token economics as the thing that quietly kills agent projects, [6] puts a price on conversation-history tiering, [3] and [8] tie accuracy to governance and hallucinated-metric risk, and [5] and [2] show adoption depending on whether product teams own their data and whether tools can see organizational decisions.

## 3. AI evaluation infrastructure  ·  7 sessions (BOS 2, SF 1, NYC 2, LDN 2)

Area: **Agent platforms**

*We can ship an AI feature, but we can't prove it still works — and we have no shared way to decide when it's safe to scale it.*

The group converges on one problem: prototypes are easy now, but proving an AI system works under real users, messy data and business consequences is not [3][7]. Sessions describe evaluation as the missing engineering discipline — traces, labels, test sets, judges and experiments [3] — and argue that benchmark or score performance says little about real-world reliability [7]. A second thread reframes evaluation as a decision tool rather than a metrics exercise, aimed at knowing when to ship, invest or pivot [2]. Two adjacent sessions extend the theme outward: [5] on how validation and label strategy change with data scale and deployment target, and [6] on the QA, cost and regression problems that appear once generative output is running in a production platform.

Nearby: Debugging production agents, Enterprise AI platform architecture, Agent runtime platforms

**Sessions**
- Beyond Benchmarks: How Evaluations Ensure Safety at Scale in LLM Applications (LDN)
- Building Reusable Evaluation Frameworks for Agentic AI Products (BOS)
- Decision-Driven Evaluation for Generative AI (BOS)
- The Revenge of the Data Scientist: Why Reliable AI Needs Evals, Traces, and Metrics (SF)
- Architecting AI Driven Game Creation: From Research to Production Scale Systems (LDN)
- Building On-Device Health Models with Small, Medium, and Massive Datasets (NYC)
- Audio Processing with Large Language Models (NYC)

**Approaches**
- **Reusable eval infrastructure**: Build one centralised, reusable evaluation harness that many products share and customise quickly, rather than a bespoke test suite per feature — [1] describes a centralised testing framework reused across GenAI products at Elastic, and [7] describes an end-to-end evaluation lifecycle framed as a 'feedback flywheel' supporting continuous, evaluation-driven development. — Building Reusable Evaluation Frameworks for Agentic AI Products (BOS); Beyond Benchmarks: How Evaluations Ensure Safety at Scale in LLM Applications (LDN)
- **Decision- and risk-driven evals**: Treat evaluation as a decision instrument, not a scoreboard: [2] describes tying every evaluation to a decision (ship, invest further, or pivot), separating content quality from product impact, and evaluating the riskiest uncertainty first; [7] describes the same offline-before-release / online-in-production split applied to safety-critical health AI. — Decision-Driven Evaluation for Generative AI (BOS); Beyond Benchmarks: How Evaluations Ensure Safety at Scale in LLM Applications (LDN)
- **Human-in-the-loop error analysis**: Put a data scientist's discipline around the model: [3] describes reading traces directly, involving domain experts, designing experiments around real production behaviour, and treating LLM judges as classifiers validated against human labels and reported with precision/recall; [1] describes choosing among LLM-as-Judge, rules-based evaluations and ML metrics as an explicit tradeoff. — Building Reusable Evaluation Frameworks for Agentic AI Products (BOS); The Revenge of the Data Scientist: Why Reliable AI Needs Evals, Traces, and Metrics (SF)
- **Offline-to-online continuum**: Extend evaluation past the release gate into observability, A/B testing and live-user testing — [7] describes online evaluation from observability to A/B testing, [2] describes offline and online evaluation with real user testing, and [1] describes tracing and evaluation for live apps alongside offline evals, scoring and roll-up. — Building Reusable Evaluation Frameworks for Agentic AI Products (BOS); Decision-Driven Evaluation for Generative AI (BOS); Beyond Benchmarks: How Evaluations Ensure Safety at Scale in LLM Applications (LDN)
- **Deployment-scale validation**: Adapt validation to where the model actually runs and how much labelled data exists: [5] describes how label collection, validation and deployment strategy change across small, medium and massive datasets, how to split inference between sensor, phone and cloud, and how to test for the places an exported model silently diverges from the trained one. — Building On-Device Health Models with Small, Medium, and Massive Datasets (NYC)

**Lenses**
- Staff: You need to be able to build the harness, not just call the API: traces, labels, test sets, judges and experiments [3], plus concrete patterns for dataset creation, scoring and roll-up [1] and for validating that a judge is any better than a classifier [3].
- Architect: The recurring structural question is where evaluation lives — a centralised reusable framework [1], a per-product decision system sized to your stage [2], or a harness wrapped around the model [3] — and how offline gates, online observability and A/B testing connect into one loop [7].
- Director: These sessions frame evaluation as the mechanism for shipping confidence and managing risk: when to ship, when to invest further and when to pivot [2], and how safety, consistency and reliability are enforced in regulated domains like health AI [7].

## 4. Production retrieval and ranking  ·  6 sessions (BOS 3, SF 1, NYC 1, LDN 1)

Area: **Agent platforms**

*You own a search or recommendation surface that has to pick the right thing in milliseconds, and you need to decide how much model, how much index, and how much eval to put behind it.*

These six sessions describe the same production problem from different layers: how to select and order the right items or documents from a very large candidate space under real latency, cost and reliability constraints. [1] and [3] describe AI-native and LLM-based ranking under strict inference budgets, [4] describes collapsing retrieval and ranking into a single GPU-served DLRM stage, and [5] describes generative architectures that may replace the retrieve-then-rank funnel entirely. [2] and [6] work one layer down — embedding training and evaluation, and document parsing, chunking, indexing and retrieval reliability for RAG and agents. The theme matters now because teams are being asked to make these systems adaptive and generative while still answering for latency, cost, guardrails and measurable business outcomes [1][3][5].

Nearby: Agent knowledge and memory, Agent runtime platforms, Enterprise AI platform architecture

**Sessions**
- Scaling LLM-Based Ranking Systems for Latency-Critical Search & Recommendation Workloads (BOS)
- Adaptive Recommenders in the Real World: Inference, Evals, and System Design (BOS)
- The New Architecture for Generative Search and Recommendations (NYC)
- Finetuning Your Embedding Model for Better Search: Learning from Agentic Search at Dell (BOS)
- Bridging Retrieval and Ranking: From LLM Embeddings and Graph Features to a GPU-Served DLRM (SF)
- Reliable Retrieval for Production AI Systems (LDN)

**Lenses**
- Staff: You get the mechanics underneath the funnel: contrastive objectives, negative sampling and pairing in embedding training [2], LLM embeddings versus explicit graph/edge features inside a DLRM [4], semantic item tokens and persistent memory as generative foundations [5], parsing, chunking and temporal scoring in the index [6], and inference-level levers like caching, quantization, async fanout and SGLang prefill-only serving [1][3].
- Architect: The group maps the funnel itself — candidate generation, retrieval, ranking, slate generation — and shows where the boundaries are moving: [4] describes collapsing retrieval and ranking into one GPU-served DLRM stage, while [5] describes separating generative retrieval, sequence-aware ranking and end-to-end slate generation as three distinct architectures with different foundations, and [1] describes architectural decisions that let a system evolve without disrupting product surfaces.
- Director: Every session prices the same decision in latency, cost and reliability terms — sub-10ms inference and GPU/CPU blending [1], prefill-only LLM ranking under strict budgets [3], a 120ms retrieval window over hundreds of millions of candidates [4] — and each pairs that spend with an evaluation story (offline metrics, guardrails, simulation benches, A/B tests [1]; retrieval-quality and business-impact evals [2]; eval sets built from stakeholder failure modes [6]), which is what makes the investment defensible.

## 5. Enterprise AI platform architecture  ·  5 sessions (BOS 2, SF 2, NYC 1)

Area: **Agent platforms**

*The AI prototypes work — now you have to run them at scale without blowing up cost, accuracy, governance or your teams' ability to build their own workflows.*

These sessions all sit on the same problem: AI that works in a demo or a pilot has to become a system that runs at enterprise scale, inside real constraints of cost, latency, accuracy, governance and reuse [1][2][3][4]. The talks describe layered architectures that separate data and context from agents and applications [3], layered ML pipelines that trade speed against cost and accuracy [2], and infrastructure that makes uncertainty visible through confidence-based routing and audit trails [4]. Two talks address where the compute should live at all — one frames owning inference as a strategic enterprise capability with capacity and use-case planning [1], the other pushes inference onto devices for privacy, latency and offline use [5]. It matters now because the shared question across finance, marketplaces, document processing and mobile is no longer 'can we build it' but 'can we run it repeatedly, affordably, and defensibly'.

Nearby: AI evaluation infrastructure, Agent runtime platforms, Model serving platforms

**Sessions**
- Inferencing for Enterprises (BOS)
- Why Your Document AI Fails in Production — And How to Fix the Infrastructure Underneath It (SF)
- SafeChat: Building AI-Powered Safety Systems at Scale in a Real-Time Marketplace (BOS)
- Inside Asimov: BlackRock’s Platform Architecture for Applied AI at Scale (SF)
- Bring the Power of On-Device AI to Life with Google AI Edge and Gemma (NYC)

**Approaches**
- **Layered platform architecture**: Layered platform architecture that separates concerns so pieces can evolve independently — BlackRock's Asimov splits data, intelligence/context from applications and agents, sharing enterprise integration, security and controls underneath [3]; DoorDash similarly describes a layered ML moderation architecture rather than a single model [2]. — SafeChat: Building AI-Powered Safety Systems at Scale in a Real-Time Marketplace (BOS); Inside Asimov: BlackRock’s Platform Architecture for Applied AI at Scale (SF)
- **Confidence routing and escalation**: Controlling uncertainty instead of pretending it away: deterministic document processing with confidence-based routing that escalates uncertain cases and audit trails built into the infrastructure [4], and layered ML systems explicitly balancing speed, cost and accuracy for real-time safety decisions [2]. — SafeChat: Building AI-Powered Safety Systems at Scale in a Real-Time Marketplace (BOS); Why Your Document AI Fails in Production — And How to Fix the Infrastructure Underneath It (SF)
- **Placement of the inference layer**: Deciding where inference actually runs: JPMC describes surveying enterprise use cases to plan capacity and locate the technical challenges of owning inferencing at scale [1], while Google describes pushing inference onto the device with MediaPipe, Gemma and LiteRT to get privacy, low latency and offline capability [5]. — Inferencing for Enterprises (BOS); Bring the Power of On-Device AI to Life with Google AI Edge and Gemma (NYC)
- **Shared platform with local autonomy**: Shared platform plus self-serve: Asimov describes letting investors and domain experts build their own AI research experiences, with more than 1,000 dashboards and applications created and more than 30 promoted into a shared catalog for reuse [3]; JPMC frames 'owning' inferencing as something that can be either an advantage or a disadvantage [1]. — Inferencing for Enterprises (BOS); Inside Asimov: BlackRock’s Platform Architecture for Applied AI at Scale (SF)

**Lenses**
- Staff: You will see where production AI actually breaks — document structure lost during ingestion, rendering that fails on edge cases, extraction that varies across runs [4] — and what it takes to operationalise models safely in a real-time system [2].
- Architect: The recurring structural move is layering — separating data and context from agents and applications [3], and layering models so speed, cost and accuracy can be tuned independently [2] — and the hard question is how much standardisation a shared AI platform can impose before it stops matching how domain teams actually work [3].
- Director: These talks are about the cost of ownership, not the demo: which use cases will actually drive capacity [1], what speed/cost/accuracy balance you are buying [2], and whether audit trails and governance are infrastructure features rather than afterthoughts [4].

## 6. AI code review  ·  13 sessions (BOS 2, SF 4, NYC 1, LDN 6)

Area: **Agentic engineering**

*Your engineers are committing AI-generated code faster than they can verify it, and you still can't say what any of it is returning.*

This cluster is about the gap between how fast AI produces software and how little confidence teams have that it is correct, safe and worth the money. Several sessions describe the same symptom from different angles: code volume and acceptance pressure rising while review, verification and understanding fall behind ([3], [5], [6], [12]). The proposed remedies split into engineering the context agents consume ([1], [9], [12]), engineering the verification that follows ([5], [7], [13]), and engineering the evidence that proves any of it worked ([2], [4], [10]). It matters now because agents are described as becoming production infrastructure that writes, reviews and ships code all day, with AI spend a real line item and boards asking for returns ([4]).

Nearby: Scaling coding agent fleets, Agentic verification gates, AI maturity and careers

**Sessions**
- Code is abundant, Confidence is Scarce: What 1K Devs Say about Coding with Agents (SF)
- High-Signal AI Code Review That Adapts to Your Codebase at Scale (NYC)
- How To Kill the Code Review (SF)
- Refreshing Stale Code Intelligence (LDN)
- Shipping Faster, Understanding Less (SF)
- State of Play: AI Coding Assistants (LDN)
- What 25 Trillion Tokens Reveal About How Developers Actually Adopt AI Agents (BOS)
- Teaching Engineers, Trusting AI: How Education Enabled Autonomous Code Review (LDN)
- Making AI Reliable in the SDLC: The Role of Deterministic Context at Scale (BOS)
- From Pilot to Impact: How AI Is Transforming Large‑Scale Engineering (LDN)
- Context Is the New Code (LDN)
- Feeling Faster Isn’t a Metric: Measuring AI’s Real Engineering Impact (SF)
- From Prompt to Production: How Spotify Builds Internal Tools in Days with AI and Platform Engineering (LDN)

**Approaches**
- **Deterministic context grounding**: Ground agents in deterministic, engineered context — Making AI Reliable in the SDLC: The Role of Deterministic Context at Scale (BOS); What 25 Trillion Tokens Reveal About How Developers Actually Adopt AI Agents (BOS); Code is abundant, Confidence is Scarce: What 1K Devs Say about Coding with Agents (SF); Context Is the New Code (LDN); Refreshing Stale Code Intelligence (LDN)
- **Verification and AI review**: Automate verification and review rather than only generation — Code is abundant, Confidence is Scarce: What 1K Devs Say about Coding with Agents (SF); How To Kill the Code Review (SF); High-Signal AI Code Review That Adapts to Your Codebase at Scale (NYC); Teaching Engineers, Trusting AI: How Education Enabled Autonomous Code Review (LDN)
- **Evidence and measurement**: Instrument real usage and outcomes instead of asking people how it feels — What 25 Trillion Tokens Reveal About How Developers Actually Adopt AI Agents (BOS); Feeling Faster Isn’t a Metric: Measuring AI’s Real Engineering Impact (SF); High-Signal AI Code Review That Adapts to Your Codebase at Scale (NYC); From Pilot to Impact: How AI Is Transforming Large‑Scale Engineering (LDN); Refreshing Stale Code Intelligence (LDN)
- **Enablement and governance**: Treat literacy, norms, platforms and governance as the adoption mechanism — State of Play: AI Coding Assistants (LDN); From Pilot to Impact: How AI Is Transforming Large‑Scale Engineering (LDN); From Prompt to Production: How Spotify Builds Internal Tools in Days with AI and Platform Engineering (LDN); Teaching Engineers, Trusting AI: How Education Enabled Autonomous Code Review (LDN)

**Lenses**
- Staff: You are being asked to make context an engineered artefact — versioned, reviewed, distributed and observed like code ([9], [12]) — and to build review agents with validation pipelines and pre-release evaluation of every prompt or model change ([7]), then prove value by whether suggestions actually land in merged code ([7]).
- Architect: The structural questions are where to sit deterministic context ([1], [9]), how many independent reviewers and what confidence threshold before a finding reaches a human ([7]), and how much autonomy a trust layer is allowed to grant ([5], [13]) — while [6] argues the architecture itself now accumulates cognitive and intent debt alongside technical debt.
- Director: Adoption is an organisational programme, not a licence purchase: [13] describes education and dogfooding as the precondition for autonomy, [10] describes a regulated rollout to 5,000 engineers, [2] describes an adoption ladder with predictable stall points, and [4] frames AI spend as a line item that must be justified with dashboards rather than self-report.

## 7. Agentic verification gates  ·  10 sessions (BOS 3, SF 5, LDN 2)

Area: **Agentic engineering**

*Agents are now writing more code than your teams can review, and you are being asked to prove quality and trust without the old levers of speed and headcount.*

These sessions describe a single problem space: AI coding agents have made code generation cheap and fast, while review, governance, verification and trust have not scaled with them [3][4]. The stated failure mode is not crashes but drift — agents confidently doing the wrong thing, amplifying whatever variance already exists in the codebase, and changing code, tests and deployment processes in ways nobody wrote a test for [2][5][6]. Several abstracts argue the model is no longer the bottleneck; the harness, the standards, the codebase's canonical patterns and the runtime evidence around it are [4][5][9]. For a technical leader this matters now because the same tools being pushed for velocity are the ones that make quality and architectural drift visible or invisible, and the metrics teams reach for first — speed and volume — are described as actively misleading [1].

Nearby: AI code review, Scaling coding agent fleets, Agent harness engineering

**Sessions**
- Make Quality Executable: Verification Gates for Agentic Engineering at Scale (BOS)
- Beyond the Model: Engineering the Agent Harness for Autonomous Software Delivery (SF)
- Trust, but Verify: Delivering Quality with Agentic Workflows (SF)
- You Steer, Agents Execute: Developer-Led Modernization with Agentic AI (SF)
- AI First, Quality Always: Agentic SDLC Adoption Case Study (BOS)
- Beyond Observability: Implementing Runtime Guardrails for Production AI Agents (LDN)
- Observability: The Missing Control Plane for Agentic Engineering (SF)
- Beyond the Harness: Canvas for AI Agents (BOS)
- Learning to Trust your AI Agents (LDN)
- How Netflix Retrofitted Its SDLC for AI Coding Agents (SF)

**Approaches**
- **Harness and bounded autonomy**: Harness and autonomy design — treat the scaffolding around the model, not the model, as the engineering problem: planning and task decomposition, subagents with isolated context, reusable skills, MCP tool access, and human checkpoints placed where judgment matters [4]; design canvases that divide responsibility between humans and agents with feedforward controls, feedback loops and quality gates as one coherent system [2]; developer-steered execution where the human directs in plain language and approves every change [8]; and adoption playbooks layered across org, team and individual [1]. — Beyond the Harness: Canvas for AI Agents (BOS); Beyond the Model: Engineering the Agent Harness for Autonomous Software Delivery (SF); You Steer, Agents Execute: Developer-Led Modernization with Agentic AI (SF); AI First, Quality Always: Agentic SDLC Adoption Case Study (BOS)
- **Executable standards and gates**: Executable standards and verification gates — turn engineering standards, repository knowledge, architectural constraints and security expectations into operational context both humans and agents can act on, then enforce them at planning, generation, local review, CI and pull request [3]; run a context infrastructure layer along the whole SDLC so architecture decisions seed every session, the returned plan is checked against them, a pre-review agent flags drift, and a post-merge agent updates docs [5]; flag a share of requirements for human review as a designed feature [1]. — Make Quality Executable: Verification Gates for Agentic Engineering at Scale (BOS); How Netflix Retrofitted Its SDLC for AI Coding Agents (SF); AI First, Quality Always: Agentic SDLC Adoption Case Study (BOS)
- **Deterministic simulation testing**: Deterministic verification of behaviour — replace review-volume anxiety with fast, legible correctness feedback: deterministic simulation testing that explores the state space of a system rather than testing specified functionality [10], and whole-system property-based testing in a fully reproducible environment to converge agents and humans on the spec with fewer blind alleys [7]. — Trust, but Verify: Delivering Quality with Agentic Workflows (SF); Learning to Trust your AI Agents (LDN)
- **Runtime evidence and observability**: Runtime evidence as the control plane — give agents function-level ground truth about how code actually behaves under real conditions by feeding them end-to-end production telemetry [9], and reconcile an as-designed specification against as-built production telemetry so the platform acts autonomously when evidence supports it and escalates when it does not [6]. — Beyond Observability: Implementing Runtime Guardrails for Production AI Agents (LDN); Observability: The Missing Control Plane for Agentic Engineering (SF)
- **Codebase and context readiness**: Codebase readiness — accept that agents amplify whatever is already in the repository, so pick canonical patterns, migrate or refactor the old code, and treat the codebase itself as the agent's runtime [5]; centralise context so standards are machine-actionable rather than tribal [3]. — How Netflix Retrofitted Its SDLC for AI Coding Agents (SF); Make Quality Executable: Verification Gates for Agentic Engineering at Scale (BOS)

**Lenses**
- Staff: You are being asked to make quality executable rather than aspirational — encoding standards, architectural constraints and review criteria as context and gates that both agents and humans can act on [3], and choosing verification mechanisms that produce fast, legible feedback instead of more diff to read [7].
- Architect: The recurring structural question is where control lives — in the harness [4], in executable standards and gates [3], in the codebase's canonical patterns [5], or in runtime reconciliation of as-designed against as-built [6] — and each choice implies a different failure surface and a different place to invest.
- Director: Adoption is framed as a measurement and incentive problem before it is a tooling problem: [1] describes pivoting away from time-to-merge and PR count toward revision counts, escaped defects and human trust, while [4] points to tracking cost and impact as usage grows and [8] frames agent handoff as a way to reduce migration risk without a rewrite.

## 8. AI delivery pipeline redesign  ·  5 sessions (SF 2, LDN 3)

Area: **Agentic engineering**

*AI has made code nearly free to produce, but our pipelines, reviews and on-call still assume a human types every change — so the speed gains are leaking out as rework, incidents and burnout.*

Five sessions describe the same collision: AI coding assistants have made code cheap to produce, but the delivery machinery around it — CI/CD, review, verification, observability — was designed for a world where a human typed every change. [2] and [4] both argue that residual manual touchpoints are now the binding constraint, producing off-hours rework, flat sprint velocity and burnout despite faster code generation. [1] and [5] describe the counter-move: treat the delivery system itself as the product, with prepared codebases, paved roads and automated guardrails that make safe change easy for humans and agents alike. [3] addresses the downstream half, arguing that runtime telemetry has to arrive inside the AI-assisted workflow rather than in a separate dashboard developers must leave to use.

Nearby: AI code review, Agentic verification gates, Team topology for AI

**Sessions**
- The Fast, The Furious and The Fatigued (SF)
- Move Fast, Don’t Break Trust: Shipping Constantly with Humans and Beyond (LDN)
- Fix Nothing, Build Boldly: The Rise of Agentic Mobile Workflows (LDN)
- Drawing the Rest of the Owl: A Blueprint for Your Software Factory (SF)
- From Code to Runtime: Bringing Observability into the Flow (LDN)

**Approaches**
- **Guardrails and paved roads**: Build the paved road first: prepare the codebase, encode best practices as automated guardrails, and let humans and agents follow the same well-marked path before scaling change volume. [1] frames this as a technical-and-organisational blueprint (how to prepare your codebase, what to build first, how to get code you love out of the factory) and argues you are probably already building one without realising it; [5] shows the same idea at Monzo's scale, with guardrails across 3000+ microservices — including payments infrastructure and the core banking ledger — plus a monorepo and broad corpus of services so agents can maintain existing patterns. — Drawing the Rest of the Owl: A Blueprint for Your Software Factory (SF); Move Fast, Don’t Break Trust: Shipping Constantly with Humans and Beyond (LDN)
- **Removing manual touchpoints**: Attack the manual touchpoints that fracture pipelines once code generation accelerates. [2] argues that even a small number of human tasks in the release path is what breaks under AI-accelerated output, and charts automated governance, deployment verification and progressive rollouts toward a fully autonomous delivery process; [4] describes the same move for mobile as an agentic loop where autonomous systems detect, triage, resolve and release fixes. — The Fast, The Furious and The Fatigued (SF); Fix Nothing, Build Boldly: The Rise of Agentic Mobile Workflows (LDN)
- **Runtime insight in the workflow**: Move runtime signal to where the code is written rather than making developers leave the IDE. [3] describes using MCP to expose logs, traces, metrics and feature rollouts to natural-language queries inside AI-assisted development environments, with AI-powered correlation surfacing root cause and suggested remediation. — From Code to Runtime: Bringing Observability into the Flow (LDN)
- **Re-reading the metrics**: Treat delivery metrics as health signals rather than speed signals. [2] presents survey data from over 700 engineering leaders arguing that high deployment frequency can mask off-hours rework, instability and burnout — the 'velocity illusion'. [4] names the parallel 'perception gap': developers feel faster while sprint velocity stays flat and the maintenance tax grows. — The Fast, The Furious and The Fatigued (SF); Fix Nothing, Build Boldly: The Rise of Agentic Mobile Workflows (LDN)

**Lenses**
- Staff: You will be judged less on the code you write and more on the factory that writes it: codebase readiness, paved roads, and how fast and reliably feedback returns when an agent opens a pull request [1][5].
- Architect: The interesting tradeoffs are structural: how much of your best practice lives in guardrails and paved roads versus in review and process [1][5], and whether you invest in removing human touchpoints from the delivery path [2] or keeping a human-in-the-loop on autonomous fixes [4].
- Director: This is where the cost of AI coding actually lands — in off-hours rework and burnout [2], in a maintenance tax that keeps growing while sprint velocity stays flat [4], and in new failure modes from agents that require further investment in feedback loops and trust evaluation [5].

## 9. Intent-aware change graphs  ·  3 sessions (SF 2, NYC 1)

Area: **Agentic engineering**

*We can see what changed, but not why it changed or what future changes it makes cheaper — and with agents writing the diffs, that gap is widening.*

These sessions describe a shared blind spot: teams can see the diff that shipped, but not the intent that started it or the optionality it consumes and creates. [1] frames software value as current features plus the optionality of future changes, and asks what happens when the only thing tracked is features. [2, 3] argue that AI-generated PR descriptions cannot recover intent because they narrate a finished diff, and propose recording intent, acceptance criteria, originating todos and the acting agent session as connected structure — a semantic change graph — that can be queried at merge time. The problem space matters now because agent-driven work produces change records faster than humans can read them, so the question moves from reading diffs to triaging them against recorded intent.

Nearby: AI code review, Software factory evals, Agentic verification gates

**Sessions**
- Wait, You're Still Doing PRs? (SF)
- Wait, You're Still Doing PRs? (NYC)
- Features With Futures (SF)

**Approaches**
- **Value and optionality as a portfolio**: Reframe what teams measure and invest in: treat the optionality of future changes as a value term alongside current features, and ask what augmented development looks like when both sides are deliberately balanced. — Features With Futures (SF)
- **Record intent as structured data**: Capture intent as its own structure upstream of code — intent, acceptance criteria, the todos they came from, and the agent session that acted on them — recorded as the change happens and connected to the record it eventually produces, forming what the talk calls a semantic change graph. — Wait, You're Still Doing PRs? (SF); Wait, You're Still Doing PRs? (NYC)
- **Query the graph as a merge gate**: Use that structure as an enforcement point rather than documentation: the talk describes a live merge blocked by a query against the graph, with the reason and the fix generated from the graph itself instead of summarized from a diff after the fact. — Wait, You're Still Doing PRs? (SF); Wait, You're Still Doing PRs? (NYC)

**Lenses**
- Staff: You cannot recover why a change was made from its diff, so the useful move is to make intent, acceptance criteria and the acting agent session part of the artifact trail [2, 3] — and to notice when your own instrumentation only counts shipped features [1].
- Architect: The interesting tradeoff is where meaning lives: [1] pushes you to model optionality as a first-class property of the system, while [2, 3] push you to build a persistent intent-to-change record that can be queried — a new structural component with real storage, schema and tooling costs.
- Director: If diffs are being written by agents, review capacity and risk shift: [2, 3] describe gating merges on recorded intent, which is a governance and adoption change as much as a tooling one, and [1] is a reminder that measuring only features distorts where teams spend.

## 10. Scaling coding agent fleets  ·  11 sessions (BOS 2, SF 5, NYC 3, LDN 1)

Area: **Agentic engineering**

*My engineers are all using coding agents, but I can't yet say what they cost, what they know about our systems, or which of their changes I'm willing to merge.*

The shared problem is that AI coding agents are easy to adopt individually and hard to run as an engineering system: they don't know your services, frameworks or processes [1], and generating more code has not shortened the path to production because review, validation and trust became the bottleneck [2]. Several sessions describe the same shift — humans moving from line-by-line implementation to owning intent, constraints and release decisions while agents execute, verify and retry [5], with one organisation reporting the majority of pull requests attributed to agents [7]. The work now is platform work: shared context layers [1], orchestration and policy across many harnesses [6][9], verification and provenance for agent-written change [3][4], and cost, governance and model selection as first-class engineering concerns [7][8][10]. For leaders, the theme matters because the decisions being made here — how much autonomy to grant, what to measure, what to spend per interaction — determine whether agent adoption compounds or quietly erodes throughput and margin.

Nearby: AI code review, Agentic verification gates, AI maturity and careers

**Sessions**
- Generation Got Cheap, Trust Didn’t: Scaling Agentic Changes from Prompt to Prod at Roblox (SF)
- How To Orchestrate, Govern, and Operate AI Coding Agents (NYC)
- Prompt to Prod: Engineering an Autonomous SDLC at Scale (BOS)
- Lessons from Building a $100M Product in Six Weeks at OpenAI (SF)
- Running Software Factory Efficiently at Uber Scale: Holding Agent Spend Steady While Requests Grew 9X (SF)
- Rewriting All of Spotify's Code Base, All the Time (LDN)
- With Great Tooling Comes Great Responsibilities (NYC)
- The Software Factory: How a Swarm of Open Models Can Out-Code the Frontier (NYC)
- Multi-Agent Coding with Omnigent (SF)
- Into the Labyrinth: What Distributed Systems Have Taught Us About Guardrails (SF)
- Context Engineering at LinkedIn: How We Built an Organizational Context Layer for AI Agents with MCP (BOS)

**Lenses**
- Staff: If your team is already generating more code than it can review, these sessions are about the mechanics of making agents work inside your codebase: encoding institutional knowledge as tools, skills and exemplars [1][2], closing the loop with tests, benchmarks and build feedback [5][11], and tracing agent-written changes back to the model and harness that produced them [3].
- Architect: The recurring structural question is where the boundaries sit: a two-layer context architecture of meta-tools plus executable skills [1], a common orchestration layer sitting above individual harnesses and execution sandboxes [9], one MCP gateway fronting 1,000+ servers [7], and layered, risk-aware merge paths that decide what may run autonomously [3].
- Director: This is where the money, risk and adoption questions live: decomposing agent spend into measurable terms with a lever for each [7], baking in governance, compliance and cost tracking to make tooling profitable [8], measuring what actually matters when agents write the code [2], and watching the same infrastructure get adopted by PMs, designers and data scientists, not just engineers [1].

## 11. Software factory evals  ·  4 sessions (SF 2, NYC 2)

Area: **Agentic engineering**

*Code is cheap and plentiful now — how do I verify it fast enough to keep shipping without shipping regressions?*

All four sessions describe the same shift: coding agents have made code cheap to write, so the hard part of engineering has moved from authoring to verifying [1][2]. [1] frames this as teams shipping 10× more changes than two years ago while human review was built for human speed, pushing organisations from reviewed PRs toward automated 'software factories'. [2] argues the review artifact itself is wrong — reviewers are handed diffs for code they did not write — while [3] and [4] move the question up a level: how do you evaluate, and gradually mature, the factory as a system before handing it production work. For a technical leader this matters because the failure mode is no longer one bad pull request but an entire pipeline of plausible-looking changes moving faster than any human can check.

Nearby: Agentic verification gates, AI code review, Scaling coding agent fleets

**Sessions**
- Running Evals on Factories: How to Trust your Software Factory (NYC)
- A Software Factory Build Report: What Worked, What Broke, What I'd Do Again (NYC)
- Building a Safe Software Factory (SF)
- You Can't Read the Code Anymore - Verifying Software in the Age of AI (SF)

**Approaches**
- **Layered automated verification**: [1] describes building a 'safe software factory' by stacking layers of verification across the whole system rather than relying on a single human approval, and [4] describes concrete gate mechanisms — deterministic gates and versioned review lenses — as the pieces that make an issue-to-PR pipeline safe to run at volume. — Building a Safe Software Factory (SF); A Software Factory Build Report: What Worked, What Broke, What I'd Do Again (NYC)
- **Change what reviewers read**: [2] argues reviewers should never see implementation at all: have the agent generate and maintain a runnable test for every behavior the service exposes externally, readable in seconds, so review becomes a walk down behaviors saying yes or no. [4] points the same direction from the other side, describing review lenses as versioned artifacts and the developer's job shifting to architecting changes the pipeline can execute. — You Can't Read the Code Anymore - Verifying Software in the Age of AI (SF); A Software Factory Build Report: What Worked, What Broke, What I'd Do Again (NYC)
- **Replay-based factory evaluation**: [3] describes evaluating the factory as a whole system rather than the patch: restore a repository and its surrounding services to the moment a ticket was created, behind an 'eval internet' of stateful GitHub/Linear/Slack stand-ins with pinned dependencies, controlled model access and blocked destinations, then score behavioral correctness, side effects, repeated attempts, human intervention, review effort and total cost. — Running Evals on Factories: How to Trust your Software Factory (NYC)
- **Graduated autonomy**: [4] describes a factory as an iterative system that earns maturity layer by layer, with a concrete path for growing autonomy safely instead of trusting too much too soon, and [1] describes the same trajectory as an industry moving from reviewed PRs to automated factories with verification layers keeping pace. [3] supplies the decision rule for when to hand over more work: measured evidence that the factory is correct, safe and worth the cost. — Building a Safe Software Factory (SF); Running Evals on Factories: How to Trust your Software Factory (NYC); A Software Factory Build Report: What Worked, What Broke, What I'd Do Again (NYC)

**Lenses**
- Staff: You will be building the verification surface itself — agent-maintained runnable tests per externally exposed behavior [2], deterministic gates and versioned review lenses in the pipeline [4], and a replay harness that restores a repo and its surrounding services to the moment a ticket was filed [3].
- Architect: The structural questions are where verification lives and what a reviewer is actually shown: layered checks across the system [1], behavior-level artifacts instead of diffs [2], and a controlled 'eval internet' with pinned dependencies, controlled model access and blocked destinations as first-class infrastructure rather than a test fixture [3].
- Director: The decision is how much autonomy to buy and when: [4] describes a factory merging over 1,000 PRs a week and a job that shifts to writing issues, [3] frames review effort, human intervention and total cost as the metrics that justify trusting a factory with production work, and [1] warns that review capacity, not code output, is the constraint you are really managing.

## 12. AI maturity and careers  ·  13 sessions (BOS 2, SF 5, NYC 3, LDN 3)

Area: **Engineering leadership**

*Every engineer on my team has a coding agent, but I still can't tell whether it's making us faster, better, or just producing more code for us to review.*

This group is about the gap between AI tool access and AI capability: the sessions describe organisations that bought or rolled out coding agents and then found the constraint had moved from tools to habits, review capacity, career ladders and org structure [2][6][10]. The problem space spans the whole chain of consequences — maturity models for diagnosing where teams get stuck [1], deliberate training and change management [11], diffusing individual wins into team defaults [7][9], and rethinking review, hiring, progression and team shape once code is cheap [6][12][13][8]. It matters now because the abstracts describe adoption as already widespread but outcomes as unproven: usage is up while productivity, quality and delivery gains remain hard to attribute [1][6][10]. The recurring warning is that automation is arriving faster than the organisational systems needed to support it [1][4].

Nearby: AI code review, Team topology for AI, Scaling coding agent fleets

**Sessions**
- The Future of the Engineering Org (NYC)
- The Ladder Is Missing Rungs: Engineering Progression When AI Ate the Middle (LDN)
- Making AI Adoption Work Across an Engineering Team (NYC)
- From Copilots to Orchestrators: A 12 Week Playbook for Training Engineering Teams Using AI (LDN)
- The Five Stages of AI Maturity in Engineering Organizations — Where and Why Teams Get Stuck (BOS)
- Growing Engineers in the Era of Agentic Coding (SF)
- From Hype to Habit: Conquering AI Adoption at Zoox (BOS)
- Product Engineering: When code costs nothing, what's next? (SF)
- Reflections on the 2x Initiative at Honeycomb (NYC)
- Rethinking Your Engineering Hiring Process & Signals for the AI Era (LDN)
- Use AI to Multiply Your Team as a Staff Engineer (SF)
- No More Small Systems, How AI May Bring Large System Problems to Everyone (SF)
- Nobody Knows Everything (and That's OK): Building Alignment in Complex, Rapidly Changing Environments (SF)

**Approaches**
- **Maturity models and structured change**: Diagnose maturity, then run a deliberate change program — The Five Stages of AI Maturity in Engineering Organizations — Where and Why Teams Get Stuck (BOS); From Hype to Habit: Conquering AI Adoption at Zoox (BOS); From Copilots to Orchestrators: A 12 Week Playbook for Training Engineering Teams Using AI (LDN)
- **Diffusing discovery into defaults**: Convert individual wins into team defaults and system-level automation — From Hype to Habit: Conquering AI Adoption at Zoox (BOS); Use AI to Multiply Your Team as a Staff Engineer (SF); Making AI Adoption Work Across an Engineering Team (NYC)
- **Rebuilding the human system**: Rebuild growth, ladders and hiring signals for a world where agents do the typing — Growing Engineers in the Era of Agentic Coding (SF); The Future of the Engineering Org (NYC); The Ladder Is Missing Rungs: Engineering Progression When AI Ate the Middle (LDN); Rethinking Your Engineering Hiring Process & Signals for the AI Era (LDN)
- **Redesigning pipeline and org shape**: Restructure review, team shape and the SDLC around agents and scale — No More Small Systems, How AI May Bring Large System Problems to Everyone (SF); Product Engineering: When code costs nothing, what's next? (SF); The Future of the Engineering Org (NYC); Reflections on the 2x Initiative at Honeycomb (NYC)
- **Metrics leadership can defend**: Instrument AI-assisted work so leadership can defend the spend — The Five Stages of AI Maturity in Engineering Organizations — Where and Why Teams Get Stuck (BOS); Product Engineering: When code costs nothing, what's next? (SF); Reflections on the 2x Initiative at Honeycomb (NYC); From Copilots to Orchestrators: A 12 Week Playbook for Training Engineering Teams Using AI (LDN)

**Lenses**
- Staff: [7] and [3] describe leverage moving out of your own typing and into the judgment you encode in shared tools, agents and defaults — the unit of your work becomes the practice you install for everyone else.
- Architect: [4], [6] and [8] describe structural consequences you have to design for: far more code to govern, human review as the binding constraint that must be re-architected around automated verifiers, and delivery pipelines and team boundaries redrawn agent-first.
- Director: [1], [2], [10], [12] and [13] describe the cost and risk side — adoption that decays into shelfware, ladders and hiring signals that no longer discriminate, and the pressure to justify token burn with delivery outcomes rather than usage.

## 13. Team topology for AI  ·  11 sessions (BOS 2, SF 3, NYC 1, LDN 5)

Area: **Engineering leadership**

*AI hasn't made your engineering organisation faster — it's made it louder, more expensive and more visibly the same as it always was.*

The group is built on one repeated claim: AI is an amplifier, not a fix — it magnifies the strengths of high-performing organisations and the dysfunctions of struggling ones [3][6][7]. That reframes the questions leaders actually face away from models and toward the surrounding system: whether the platform layer can hand agents scoped, revocable access rather than all-or-nothing keys [4], whether AI spend is visible and constrained at all [2], whether data and engineering share ownership of quality [8], and whether teams are organised for bounded agency [11]. It matters now because adoption is nearly universal while outcomes are highly variable [7], and because 'AI-native' is arriving as a roadmap mandate before anyone has honestly answered whether it moved the needle for the business [4].

Nearby: AI maturity and careers, AI code review, AI delivery pipeline redesign

**Sessions**
- Building in the AI-First World: Scale Brilliance, Not Bottlenecks (NYC)
- AI Amplifies Everything, Including Your Mess: Lessons from Delivering with AI at Global Scale (SF)
- AI is an Amplifier: Scale High Performance, Not Dysfunction (LDN)
- Platform Engineering’s Second Act: From Vending Machine to Passport Control (SF)
- Team Topologies as the 'Infrastructure for Agency' with AI (LDN)
- Blurring the Lines: Engineering & Data Teams in the Age of AI (LDN)
- You Can't Trust Your AI Bill. And Neither Can I. (BOS)
- Why Platform Teams Fail: From Developer Platforms to Agentic AI (SF)
- A Few Predicted Talks From QConAI 2030 (BOS)
- Ethical AI Is an Engineering Problem (LDN)
- The Realities of Building an AI Native Fintech Startup (LDN)

**Approaches**
- **Diagnose the system, not the tool**: Diagnose the system before the tooling. Two talks from the same DORA lead argue AI adoption is nearly universal but outcomes are wildly variable, so the lever is a systems diagnostic rather than a tool rollout: the 7-part DORA AI Capabilities Model, drawn from 100+ hours of interviews and data from 5,000 professionals, is offered as a way to assess readiness, spot the specific dysfunctions AI will worsen, and build a balanced investment strategy [6][7]. Counter-intuitive findings are highlighted — user centricity as a stronger predictor of AI success than prompt engineering, and small batches as the best defence against AI-generated instability [7]. Caio Sousa's Nu account makes the same argument from the delivery floor: AI doesn't fix how a team works, it multiplies it, and process matters more than ever when you rebuild the SDLC around AI [3]. — AI Amplifies Everything, Including Your Mess: Lessons from Delivering with AI at Global Scale (SF); Building in the AI-First World: Scale Brilliance, Not Bottlenecks (NYC); AI is an Amplifier: Scale High Performance, Not Dysfunction (LDN)
- **Rebuild the platform layer for agents**: Apollo's platform team describes the platform team's mandate shifting from 'vending machine' infrastructure — compliant, fleet-managed, disposable — to 'passport control', with the missing layer being a capability API and lifecycle contracts sitting between infrastructure and autonomous agents, plus an architecture for giving agents scoped, revocable access instead of all-or-nothing keys [4]. Shweta Vohra approaches the same layer from the adoption side: platforms go live with polished portals and golden paths while teams quietly keep working around them, because adoption was assumed rather than owned; she argues team structures, ownership, contracts and trust decide whether a platform becomes a multiplier, and previews what changes when AI agents become platform consumers [5]. — Platform Engineering’s Second Act: From Vending Machine to Passport Control (SF); Why Platform Teams Fail: From Developer Platforms to Agentic AI (SF)
- **Treat cost and risk as engineering design**: Erik Peterson describes AI billing as structurally different from cloud billing — hidden reasoning tokens, tokenizer gaps, unmeasured MCP overhead, an o1-vs-o3 pricing paradox — and argues for engineering-first metrics and architectural patterns: economic constraints as first-class design, circuit breakers for agents, and model routing by margin [2]. Clara Higuera Cabañes makes the parallel argument for responsible AI: bias, opacity, privacy and computational cost are usually filed as policy or governance issues, but she traces them to technical design choices and argues fairness, transparency, security and sustainability have to be translated into engineering decisions across the AI lifecycle [9]. — You Can't Trust Your AI Bill. And Neither Can I. (BOS); Ethical AI Is an Engineering Problem (LDN)
- **Redraw ownership boundaries**: Lada Indra describes the engineering/data boundary collapsing — data engineers writing infrastructure code, backend engineers serving ML predictions, analysts shipping production logic — and argues shared ownership of data quality matters more than better tooling, backed by data contracts, schema registries and observability patterns applied to data [8]. Matthew Skelton argues from the other direction, that Team Topologies principles — independently-viable services, cognitive load as a design principle, capabilities exposed via clear 'vending machine' interfaces — are the guardrails and heuristics for effective AI agency, and that organisations already organised for bounded agency in humans are best placed to adopt AI [11]. — Blurring the Lines: Engineering & Data Teams in the Age of AI (LDN); Team Topologies as the 'Infrastructure for Agency' with AI (LDN)
- **Bet on domain depth over capability**: Two sessions zoom out from the delivery system to positioning. David Lin describes a $400T asset management market that AI has structurally opened, argues deep domain expertise is the defensible moat, and warns that the pre-AI startup playbook on talent, capital and org design becomes a liability when applied uncritically [10]. Meryem Arik's keynote speculates forward instead, walking through predicted 2030 session topics from massively parallel inference to managing more SaaS apps than employees to the future of the software engineer, explicitly flagging that at least one prediction is probably wrong [1]. — A Few Predicted Talks From QConAI 2030 (BOS); The Realities of Building an AI Native Fintech Startup (LDN)

**Lenses**
- Staff: You are the person debugging across three teams, two pipelines and a model nobody fully owns [8], so the leverage is in the surrounding system — small batches against AI-generated instability [7], user centricity over prompt craft [7], and process discipline that survives AI everywhere [3].
- Architect: The interesting design surface has moved up a layer: capability APIs and lifecycle contracts between infrastructure and agents, scoped and revocable agent credentials instead of all-or-nothing keys [4], data contracts and schema registries across the engineering/data seam [8], and economic constraints modelled as first-class design inputs with circuit breakers and margin-based model routing [2].
- Director: Adoption is not the metric — [4] and [7] both ask whether any of it moved the needle for the business, and [5] warns that technically successful platforms fail to deliver outcomes when adoption is assumed rather than owned; add [2]'s postmortems of budgets disappearing in weeks and [6]'s call to diagnose maturity beyond simple adoption metrics.

## 14. Influence without authority  ·  10 sessions (SF 3, LDN 7)

Area: **Engineering leadership**

*You know what needs to be built — the hard part is getting an organisation you don't own to actually move on it.*

This cluster is not about building software; it is about the work senior engineers and technical leaders do around the software — building context, earning the ability to move decisions, and aligning people who don't report to them. [1], [7], [8] and [10] all argue that stalls get attributed to talent, tooling or process when the real cause sits in habits, trust, unclear expectations and org structure, and each offers a personal toolkit for working that layer. [3] and [4] take the structural view: without a shared north star or a credible business case, every design decision optimises locally and quietly accumulates debt. Two sessions push on what changed under AI — [9] argues the balanced dev team no longer works and [5] argues complexity is outgrowing human comprehension — while [2] and [6] are about how an individual builds durable context and expertise. It matters now because several of these talks treat AI as the variable that broke previously-working models of team shape, code quality and career investment ([4], [5], [9]).

Nearby: AI maturity and careers, Team topology for AI, AI code review

**Sessions**
- The Socio-Technical Staff+ Engineer: Architecture, Culture and Organisational Change (LDN)
- The Reinvention of the Dev Team (LDN)
- Orienting, Understanding, Playing, Thriving: Debugging your Organisation (LDN)
- The Influence Toolkit (LDN)
- All Tech Debt is NOT Created Equal (LDN)
- Scaling Tech by Aligning Humans (SF)
- Complexity and Creativity in Software Engineering (LDN)
- Learning What’s Already There: A Breadth-Based Approach To Onboarding (SF)
- The Hidden Power of Boring Problems (LDN)
- The Execution Muscle: Why Great Teams Are Built, Not Hired (SF)

**Approaches**
- **Debug the org as a system**: Diagnose the organisation the way you'd diagnose a system — build a personal toolkit for reading sociotechnical reality before trying to change it. [8] describes adapting debugging discipline (orient, understand, learn the rules the org is playing by) to people problems, and [10] frames architecture, team dynamics, culture and org structure as one interlocked system rather than separate concerns. — Orienting, Understanding, Playing, Thriving: Debugging your Organisation (LDN); The Socio-Technical Staff+ Engineer: Architecture, Culture and Organisational Change (LDN); Learning What’s Already There: A Breadth-Based Approach To Onboarding (SF)
- **Influence without authority**: Move decisions without formal authority by working the human layer deliberately: [1] describes trust as a bank account debited by everyday standup, review and incident moments, an 'Ownership Seesaw' for shifting weight off the one person carrying it, and daily expectation-setting and feedback; [7] describes a concrete influence toolkit used to push a large re-architecture forward; [3] describes 'growing rings of support' and scaling through others as the alignment mechanism. — The Execution Muscle: Why Great Teams Are Built, Not Hired (SF); The Influence Toolkit (LDN); Scaling Tech by Aligning Humans (SF)
- **Align on a written strategy**: Write the strategy down so local decisions stop diverging: [3] describes finding the right problem, pitching it, running a tiger team, compressing a north star into ten words, defining strategy bets and reconciling conflicting ones; [4] describes making the analogous move for tech debt by building a business case rather than arguing on engineering merit alone. — Scaling Tech by Aligning Humans (SF); All Tech Debt is NOT Created Equal (LDN); The Influence Toolkit (LDN)
- **Learn by shipping, not reading**: Buy context by shipping instead of reading: [2] describes picking broadly scattered teams off the org chart and embedding with each to push a change fully to production in 2–3 weeks, explicitly to avoid becoming a 'detached academic' with knowledge that is hard to use. — Learning What’s Already There: A Breadth-Based Approach To Onboarding (SF); Orienting, Understanding, Playing, Thriving: Debugging your Organisation (LDN)
- **Re-shape teams and bets**: Re-examine what the team and the skill portfolio should look like under AI pressure: [9] describes retiring the balanced team model and refocusing on outcomes and team composition options; [5] describes complexity outgrowing human comprehension and creativity as a lever for senior IC agency; [6] describes a framework for separating expertise that compounds from skills that expire. — The Reinvention of the Dev Team (LDN); Complexity and Creativity in Software Engineering (LDN); The Hidden Power of Boring Problems (LDN)

**Lenses**
- Staff: Your leverage stops being code volume and becomes context plus persuasion — [2], [7] and [1] are all about building usable organisational context and moving decisions without authority.
- Architect: Architecture only lands through shared strategy and business cases — [3] and [4] both treat the written north star or the business case as the artifact that stops locally-optimised designs, while [10] argues the system boundary must include team and org structure.
- Director: This is where throughput actually lives: [1] treats trust and unclear expectations as the cause of stalled execution, [9] asks whether team composition itself should change, and [3] describes aligning an entire company on one strategy.

## 15. Agent governance and audit  ·  13 sessions (BOS 3, SF 3, NYC 6, LDN 1)

Area: **Agent trust and security**

*The agent demo worked — now how do you keep it reliable, testable and auditable once it holds state, calls tools and touches real money?*

Thirteen sessions converge on one problem: agents that demo well but fail, drift, or become unauditable once they hold state, call tools and act on real systems [1][3][8]. The proposed answers cluster around engineering the surroundings rather than the model — control planes and approval boundaries [1], AgentOps platforms with registries, kill switches and versioned skills [9], deterministic decision models for consequential calls [2], and continuous evaluation and guardrails instead of point-in-time audits [3][7][11]. A second cluster is about context and testing: prompt debt and context failure modes [4], right-context-over-more-context [8], and simulated, isolated, concurrent test worlds [6]. A third is organisational — dogfooding agents internally before customers [8], reorganising around builders [5], and rethinking permissions, handoffs, roles and ownership as agents take over work [10]. It matters now because several speakers independently frame governance, identity and evals as prerequisites for production rather than follow-up work [9][11][12].

Nearby: Debugging production agents, Agent harness engineering, Agent runtime platforms

**Sessions**
- The Agent Harness: Control Planes, Invariants, and Approval Boundaries for Production AI Agents (BOS)
- Simulating the Universe, 100 Times Over: Engineering Highly- Concurrent Agent Testing (SF)
- The Trust Lifecycle for Safe, Secure and Reliable AI Agents (BOS)
- Maximising an Agentic AI Ecosystem: Trust, Control and Scale (LDN)
- From Intent to Enforcement: Open-Source Evaluation and Governance for AI AgentsPresentation (NYC)
- Avoiding Prompt Debt & Other Context Failures (SF)
- Be Your Toughest Customer: Shipping Collaborative Agents Twice, to Our Own Org and to Lawyers (NYC)
- How AI Reshapes Organizations: Lessons from Enterprise Adoption (NYC)
- Building an AgentOps Stack for Financial Services (NYC)
- Builder-Driven Development: Rebuilding the Organization Around the Builder (SF)
- Navigating Agentic Standards: What to Build On Now and What to Watch (NYC)
- Agent Evals Your Whole Org Can Write and Keep Running (NYC)
- Decision Models in Agentic Architectures: From Production to Agent Skills (BOS)

**Approaches**
- **Harness and control plane**: Treat the agent as a system to be engineered around, not a model to be prompted: a control plane that owns sessions and state, single-writer execution lanes, throttling, and auditable approval boundaries [1]; a layered AgentOps platform where a thin model wrapper is followed by evals/guardrails, a canvas and SDK compiling to one representation, an agent registry, per-agent authorization with kill switches, a versioned skills hub, and a bi-temporal episodic memory graph [9]; and an ecosystem-level view of orchestration, context sharing, interoperability and governance as the controls that make cross-boundary collaboration safe [13]. — The Agent Harness: Control Planes, Invariants, and Approval Boundaries for Production AI Agents (BOS); Building an AgentOps Stack for Financial Services (NYC); Maximising an Agentic AI Ecosystem: Trust, Control and Scale (LDN)
- **Deterministic decision layers**: Refuse to make consequential calls probabilistic: session [2] describes invoking decision models and rule engines as agent skills, so the agent assembles context and interprets unstructured input while the model returns a deterministic, individually testable and traceable classification — drawn from a financial-services deployment described as processing millions of evaluations daily. — Decision Models in Agentic Architectures: From Production to Agent Skills (BOS)
- **Evaluation, simulation and guardrails**: Make evaluation a continuous lifecycle rather than a one-off gate: a trust lifecycle spanning pre-deployment testing, runtime guardrails and production observability feeding back without regressions [3]; highly concurrent simulation that gives 100 agents isolated, stateful views of the world [6]; org-wide evals that distinguish capability from containment and pick the right metric for a single user-facing run [7]; and open-source tooling that turns natural-language requirements into executable scenario evaluations plus a specification for attaching policies to intervention points across the agent's execution [11]. — The Trust Lifecycle for Safe, Secure and Reliable AI Agents (BOS); Simulating the Universe, 100 Times Over: Engineering Highly- Concurrent Agent Testing (SF); Agent Evals Your Whole Org Can Write and Keep Running (NYC); From Intent to Enforcement: Open-Source Evaluation and Governance for AI AgentsPresentation (NYC)
- **Context engineering**: Manage what the agent actually sees: diagnosing context distraction, confusion, clash and poisoning, then applying compacting history, task-scoped tool selection and offloading context to an explorable code environment — with an explicit account of what each fix costs and when it isn't worth it [4]; and the field lesson that giving agents the right context beat giving them more [8]. — Avoiding Prompt Debt & Other Context Failures (SF); Be Your Toughest Customer: Shipping Collaborative Agents Twice, to Our Own Org and to Lawyers (NYC)
- **Dogfooding and organisational design**: Ship agents to your own organisation first so durability, identity, boundaries and eval problems surface internally where failure is cheap [8]; organise around builders with protected build time and demos as the prioritisation meeting, using adversarial agents, self-improving loops and swarm simulation as builder experiments [5]; and treat permissions, human handoffs and evaluations as the technical foundations that determine what work can be delegated and how team structures and ownership change [10]. — Builder-Driven Development: Rebuilding the Organization Around the Builder (SF); Be Your Toughest Customer: Shipping Collaborative Agents Twice, to Our Own Org and to Lawyers (NYC); How AI Reshapes Organizations: Lessons from Enterprise Adoption (NYC)

**Lenses**
- Staff: You will be judged on the boring parts: session state and concurrency invariants [1], context that degrades long before the window fills [4], isolated stateful test worlds that don't fall over at 100x concurrency [6], and assertions that catch what an agent touched, not just whether it finished [7].
- Architect: The recurring structural question is where determinism, state and authority live: control planes that own sessions and enforce single-writer execution [1], registries and versioned artifacts that turn agents into deployable objects [9], policy attachment points at input, model, tool-call and output [11], and identity standards that answer 'which agent, on whose behalf' [12].
- Director: This is where adoption cost concentrates — evals that must outlive the engineer who wrote them and survive the next model deprecation [7], governance layers that exist because every agent must eventually explain itself to an owner, auditor or risk committee [9], and org changes in roles, ownership and delegation that follow from technical design choices [10].

## 16. Agent harness engineering  ·  12 sessions (BOS 3, SF 6, NYC 1, LDN 2)

Area: **Agent trust and security**

*The agents demo fine, but nobody can say why they fail in production — and the fix looks more like platform engineering than prompt tuning.*

A cluster of talks that treat AI agents as a production engineering problem rather than a prompting problem. Several argue the bottleneck is not model capability but the surrounding layer — the harness [4], the skill and artifact library [1][2], and the APIs and protocols agents actually call [5][8][9][11]. Others push on where autonomy belongs: keeping deterministic business logic in control [6], working inside hard governance and licensing constraints [7], or accepting the reliability limits of vision-based computer use [12]. It matters now because organisations are moving agents past prototypes into mission-critical and internal-tooling contexts [1][8], where drift, token cost, security and auditability become the deciding factors.

Nearby: Agentic verification gates, Agent governance and audit, Scaling coding agent fleets

**Sessions**
- The Schema Was Never Enough: The World in Protocols (SF)
- Everything I Knew About Developer Experience Is Wrong for Agents (SF)
- From Prompt Hacking to Architectural Determinism: Engineering Reliable GenAI Systems (BOS)
- Vibecoding your Own Multi-Agent Workstation (BOS)
- The Harness Is the New Operating System (SF)
- No New Backend: The API Layer Behind 800+ Agent-Built Apps at Duolingo (SF)
- Legacy vs. AI-Native Is the Wrong Question: Architecting the Modern Platform (SF)
- APIs for Agents: Rethinking API Programs in the MCP Era (LDN)
- RIIIR: Rewrite It In *Idiomatic* Rust (with AI) (BOS)
- Stop Babysitting Your Agents: Running AI Workflows in Parallel (NYC)
- Computer Use Agents: The Frontier of Vision-Based Automation (LDN)
- Next level SAP experiences with Agentic Systems Engineering (SF)

**Approaches**
- **Codify skills and artifacts**: Codify agent behaviour into deterministic artifacts and reusable skills instead of tuning prompts. [1] argues prompt 'hacking' drifts and proposes capturing success paths, codifying validated reasoning into executable code, docs and rules, and building a central agent skill store; [2] describes Symposium installing skills and extensions based on project dependencies because agents fail to use Rust's idioms; [4] frames the harness as the layer that supplies tasks, context, tools, permissions, state and a definition of done. — From Prompt Hacking to Architectural Determinism: Engineering Reliable GenAI Systems (BOS); RIIIR: Rewrite It In *Idiomatic* Rust (with AI) (BOS); The Harness Is the New Operating System (SF)
- **Agent-readable contracts**: Treat the interface layer as the thing agents actually consume, and design it for a non-human reader. [5] describes a framework and rerunnable experiments for measuring how usable an API is for agents, covering naming, recoverable errors, schemas and code samples over prose; [8] describes Duolingo's BuildingHub, where connector APIs behind one /api/... pattern let 350 employees generate 800+ internal apps with no new backend and no app touching a secret; [11] describes rethinking API programs for MCP-era consumers with architecture-as-code guardrails across 200+ APIs; [9] describes protocols as the mechanism for collapsing messy reality into something a client can consume. — Everything I Knew About Developer Experience Is Wrong for Agents (SF); No New Backend: The API Layer Behind 800+ Agent-Built Apps at Duolingo (SF); The Schema Was Never Enough: The World in Protocols (SF); APIs for Agents: Rethinking API Programs in the MCP Era (LDN)
- **Own the harness and workflow**: Own the execution environment rather than the model. [4] maps operating-system concepts — lifecycle, resource management, memory, I/O, protection, observability — onto agentic systems; [10] describes moving AI workflows from individual developer productivity to repeatable, governed, parallel delivery; [3] describes one engineer building his own AI-powered workstation from parts of Cursor, Claude Code, Devin and OpenClaw because off-the-shelf tools forced uncomfortable working patterns. — Vibecoding your Own Multi-Agent Workstation (BOS); The Harness Is the New Operating System (SF); Stop Babysitting Your Agents: Running AI Workflows in Parallel (NYC)
- **Constrain autonomy deliberately**: Decide deliberately where autonomy is and isn't warranted, especially under governance, licensing or reliability constraints. [6] describes evaluation frameworks for splitting deterministic business logic from probabilistic AI reasoning and choosing between deterministic workflows, AI-assisted automation and autonomous agents; [7] describes reading and updating SAP data through a governed, monitored agentic layer that respects SAP's licence terms which forbid external agents; [12] describes orchestrating vision-based computer-use agents for frontend testing and reports visual reasoning gaps on gauges and complex spatial networks. — Legacy vs. AI-Native Is the Wrong Question: Architecting the Modern Platform (SF); Next level SAP experiences with Agentic Systems Engineering (SF); Computer Use Agents: The Frontier of Vision-Based Automation (LDN)

**Lenses**
- Staff: You are designing for a new class of consumer that skips documentation, guesses from training data and retries until something sticks [5], so the harness, skill store and error contracts you build [1][4] matter more than the model you pick.
- Architect: The recurring structural question is where determinism ends and probabilistic reasoning begins [6], and whether the contract layer — connector APIs [8], MCP-era API programs [11], or protocols [9] — is the right place to hold your invariants.
- Director: These sessions describe where the cost and risk actually sit: token spend and failure multiplication from unusable APIs [5], governance that scales without becoming central gatekeeping [11], licence and compliance constraints that block external agents [7], and the build-vs-buy argument that agents can generate internal tools if you fund the foundations first [8].

## 17. Agent identity and authorization  ·  8 sessions (BOS 3, SF 2, NYC 2, LDN 1)

Area: **Agent trust and security**

*You are about to hand an agent real credentials and real data, and you still cannot say what it is allowed to touch.*

This group is about the access-control problem that appears the moment agents stop being demos: a tool-calling agent is described as a new employee operating at a million actions per minute with database access and no concept of consequence [2][3]. Several sessions argue the enforcement point is wrong in most designs — checks in the prompt loop or inside a sandbox are said not to survive prompt injection, dynamic tool discovery or delegation across peers [2][7][8] — and propose moving identity, credentials and policy to the tool/API layer, out into the network, or into a standards-based authorization model [3][7][8]. The hard part is framed as authorization rather than authentication: acting on behalf of many users, spawning subagents, running unsupervised for hours, and keeping an audit trail through multi-hop calls [6][8]. Session 1 sits at the data end of the same problem, arguing that masking and synthetic data must happen in the pipeline before sensitive fields ever reach a context window [1].

Nearby: Agent governance and audit, Agent harness engineering, Debugging production agents

**Sessions**
- Agentic Trust: Securing AI Agents in Production (SF)
- Zero Trust Agent Systems that Pass Audits and Still Ship (BOS)
- Your Newest Employee Has Sudo Access: Blueprints to Stop AI Insider Threats (BOS)
- When Software Becomes a User: Identity and Authorization for Agents in Production (NYC)
- Architecting Security into the Agentic SDLC (SF)
- Zero Trust for AI Agents: Moving Security into the Network (NYC)
- Your Agent Sandbox Doesn't Know My Authz Model: A Standard-Shaped Hole (LDN)
- Leverage AI to Protect Your Data Assets... from AI (BOS)

**Lenses**
- Staff: You will leave with concrete primitives to build against: least-privilege scopes at the tool layer, credentials injected off-host after policy passes, authority that narrows as it is delegated down a subagent chain, and an audit trail that survives multi-hop tool calls [3][7][6].
- Architect: The recurring structural question is where enforcement lives — in the agent harness, at the tool/API layer, in the network, or in a standards-based authorization model — and each choice trades off blast radius against latency, reasoning quality and operability [2][3][7][8].
- Director: The cost is not just engineering: sessions frame build-vs-buy for security agents, predictable token spend across thousands of repos, graduated autonomy for triage vs. patch agents, and audit readiness for SOC 2 / ISO regimes that gate adoption [5][3].

## 18. Agent serving infrastructure  ·  12 sessions (BOS 2, SF 4, NYC 5, LDN 1)

Area: **AI infrastructure**

*Your AI features are now a distributed-systems problem: latency budgets, GPU cost and millions of agent sandboxes all land on the same platform team.*

This cluster is about the substrate underneath AI products rather than the models themselves: how teams serve LLMs and multimodal models within a latency and cost budget [2][3][8][5][10], and how they run agents as long-lived, stateful, mostly-idle workloads instead of stateless HTTP requests [9][7][12]. Several abstracts argue that the familiar web and ML serving patterns break down once a request becomes a session with a filesystem, a warm pool and a human approval step [9][7]. A second thread runs the other way: agents are now the clients hammering shared infrastructure with unpredictable fan-out, retries and novel queries [6], and increasingly the operators of the infrastructure itself, investigating regressions and remediating fleets [1][4][11]. What matters now is that development velocity and agent adoption are both accelerating faster than the platform's ability to keep latency, cost and blast radius under control [1][12].

Nearby: Agent runtime platforms, Model serving platforms, Enterprise AI platform architecture

**Sessions**
- Efficient GPU Agents: Infra for Autonomous LLM Perf Optimization (SF)
- Building Ultrafast LLM Inference at Scale: Disaggregated Inference across GPUs and Cerebras WSEs​ (SF)
- Serving LLMs at Scale: The Hidden KV Cache Advantage (BOS)
- How to Build a Real-Time Voice Agent (SF)
- From Speech Models to Voice Agents (NYC)
- Fixing the AI Infra Scale Problem by Stuffing 1M Sandboxes in a Single Server (LDN)
- Beyond the Sandbox: Provisioning and Securing Production AI Agents at Figma (NYC)
- Session-Tenant Compute & Sandbox Density with AX & Substrate (NYC)
- When Your Users Are Agents: Lessons from a Distributed Postgres Platform (SF)
- Supercomputers and AI Agents for Self-Remediation at Azure High Performance Computing (NYC)
- Keeping ChatGPT Fast as AI Development Accelerates (BOS)
- Building Pinterest’s VLM Serving Stack on NVIDIA Dynamo (NYC)

**Approaches**
- **Disaggregated, cache-aware inference serving**: Split prefill from decode, move KV cache across the memory hierarchy and route on cache state, then match each stage to different hardware. [2] describes KV cache as the hidden lever on GPU utilisation, throughput and time to first token, with live tuning in vLLM and LMCache; [3] describes pairing GPU prefill with Cerebras decode on a heterogeneous cluster and balancing the two pools; [8] describes the same pattern for prefill-heavy vision-language workloads via LMCache offloading, a multi-modal KV router and SLA-based autoscaling. — Serving LLMs at Scale: The Hidden KV Cache Advantage (BOS); Building Ultrafast LLM Inference at Scale: Disaggregated Inference across GPUs and Cerebras WSEs​ (SF); Building Pinterest’s VLM Serving Stack on NVIDIA Dynamo (NYC)
- **Session-tenant compute and sandbox density**: Treat the agent session, not the request, as the unit of scheduling, and buy density by reclaiming idle time or shrinking the isolation primitive. [9] describes snapshotting memory and filesystem state when an actor blocks on an LLM call or human input and restoring onto a warm pool, framed as an Erlang-BEAM-style actor model for gVisor sandboxes on Kubernetes; [12] describes unikernel-based lightweight VMs that start in milliseconds so many more isolated agents fit per server; [7] describes warm pools and health-check-driven replacement of unhealthy execution environments. — Session-Tenant Compute & Sandbox Density with AX & Substrate (NYC); Fixing the AI Infra Scale Problem by Stuffing 1M Sandboxes in a Single Server (LDN); Beyond the Sandbox: Provisioning and Securing Production AI Agents at Figma (NYC)
- **Explicit state and lifecycle ownership**: Decide who owns connection state, conversation history, sandbox lifecycle and harness sessions, and what durability each deserves. [7] describes making those boundaries explicit as the precondition for safe reconnection and recovery, and argues replaying an arbitrary tool side effect is a different problem; [9] describes splitting where an agent runs from how its session is served; [5] and [10] describe the same problem for long-lived streaming audio connections that must autoscale while stateful. — Beyond the Sandbox: Provisioning and Securing Production AI Agents at Figma (NYC); Session-Tenant Compute & Sandbox Density with AX & Substrate (NYC); How to Build a Real-Time Voice Agent (SF); From Speech Models to Voice Agents (NYC)
- **Agents operating the infrastructure**: Point agents at the operational loop instead of at dashboards. [1] describes a performance engineering process moving toward agent-operated telemetry, alert investigation, regression analysis and proposed fixes, with the goal of matching the speed of the development loop; [4] describes an agent platform for LLM performance work using time-boxed GPU leases, deployment cloning, traffic mirroring and a guarded canary with rollback; [11] describes self-remediation agents on a GPU fleet control plane with closed action sets, evidence grounding and graduated autonomy. — Keeping ChatGPT Fast as AI Development Accelerates (BOS); Efficient GPU Agents: Infra for Autonomous LLM Perf Optimization (SF); Supercomputers and AI Agents for Self-Remediation at Azure High Performance Computing (NYC)
- **End-to-end latency budgeting across pipelines**: Stop optimising one component and instead trace the whole critical path. [1] describes making performance visible across client work, networking, auth, context assembly, tokenisation, routing, inference, streaming and observability, arguing AI latency is not just a GPU problem; [5] describes allocating a sub-500ms budget across a chained STT, turn-detection, LLM and TTS pipeline; [10] describes following one conversation through the stack to find endpointing, inference, networking and buffering delays and to overlap execution, with attention to tail latency across repeated turns. — Keeping ChatGPT Fast as AI Development Accelerates (BOS); How to Build a Real-Time Voice Agent (SF); From Speech Models to Voice Agents (NYC)

**Lenses**
- Staff: You need to reason about the whole critical path — tokenisation, routing, KV cache placement, streaming and sandbox lifecycle — because the latency you are measured on is rarely produced by the model alone [1][2][5].
- Architect: The core structural decisions are where state lives and where work is split: prefill versus decode, session versus compute, sandbox owner versus harness owner, and how much autonomy an agent gets inside a closed action set [3][7][9][11].
- Director: Cost and risk are concentrated in idle capacity, GPU utilisation and blast radius, so the leverage is in density, admission control and guardrailed autonomy rather than in adding more operators or more data centres [9][12][6][11].

## 19. AI-assisted incident response  ·  8 sessions (SF 4, NYC 1, LDN 3)

Area: **AI infrastructure**

*Your systems are changing faster than your team can understand them — and AI agents are now among the things doing the changing.*

Eight sessions converge on one shift: AI has moved the operating point of production systems, raising change volume, introducing non-deterministic behaviour into the control plane, and adding agents as actors with permissions and side effects [1][4]. The recurring question is not whether AI can write code or answer an incident question, but whether a system can stay inside acceptable limits while it changes underneath the people accountable for it [1][2]. Several sessions treat this as a legibility problem — signals and interfaces must be shaped so both humans and agents can reason over them [3][8][6]. Others treat it as a control and ownership problem: where guardrails, approvals and production responsibility should live as more changes flow through [4][5].

Nearby: AI delivery pipeline redesign, Cascading failure containment, Agent serving infrastructure

**Sessions**
- Are We All on the Same Page? Let’s Fix That - With AI Assistance (LDN)
- When Everyone Can Code, Who Owns Production? (SF)
- It's Never the Thing That Broke: Learning From Incidents at (AI) Speed (SF)
- Can Claude Fix Itself? Using LLMs for Incident Response (LDN)
- Adapt or Drift: Resilience Engineering When AI Moves the Operating Point (SF)
- The More Configuration Changes, The More It Stays The Same (NYC)
- Making Production Legible to Agents: Lessons From Building an Observability MCP (SF)
- Ontology‐Driven Observability: Building the E2E Knowledge Graph at Netflix Scale (LDN)

**Approaches**
- **Machine-legible production**: Make production legible to machines, not just dashboards — Making Production Legible to Agents: Lessons From Building an Observability MCP (SF); Ontology‐Driven Observability: Building the E2E Knowledge Graph at Netflix Scale (LDN); Are We All on the Same Page? Let’s Fix That - With AI Assistance (LDN)
- **AI in the response loop**: Put AI inside the incident loop as a teammate, and test honestly what that yields — Are We All on the Same Page? Let’s Fix That - With AI Assistance (LDN); Can Claude Fix Itself? Using LLMs for Incident Response (LDN)
- **Safety in the change path**: Move safety into the change pipeline: platform guardrails, rollout policy, approvals, and incidents converted back into tests and detection rules — When Everyone Can Code, Who Owns Production? (SF); The More Configuration Changes, The More It Stays The Same (NYC)
- **Drift as the failure mode**: Treat drift and non-determinism as the primary reliability risk, and rebuild learning processes that can keep up with a system that changes mid-investigation — Adapt or Drift: Resilience Engineering When AI Moves the Operating Point (SF); It's Never the Thing That Broke: Learning From Incidents at (AI) Speed (SF)

**Lenses**
- Staff: You are being asked to design for systems that change underneath you — non-deterministic behaviour in the control plane [1], agents with permissions and side effects [1], and telemetry that must be shaped for machine consumption (token economy, schemas, tool descriptions) as much as human eyes [3].
- Architect: The interesting tradeoffs are structural: whether you invest in a canonical ontology and knowledge graph [8] or in legible access to existing telemetry [3], and whether guardrails live in the platform or the application [4].
- Director: Ownership is the recurring cost: who is accountable when AI agents and a much larger population of change authors touch production [4], how you mobilise the right people under pressure [6], and how much of your incident learning is lost because the system moved while you investigated [2].

## 20. Kubernetes fleet operations  ·  5 sessions (SF 1, NYC 1, LDN 3)

Area: **AI infrastructure**

*You're being asked to run AI workloads on the Kubernetes fleet you already have, and the networking, security and operational load keeps growing faster than your team can absorb.*

These talks cluster around the same problem: the platform layer that has to carry enormous, increasingly AI-shaped workloads on Kubernetes — hundreds of thousands of nodes, millions of pods, GPU interconnects, and agents that are themselves being given operational power. [1] and [2] come from the same team describing the two halves of that job, a curated compute platform and an operations agent on top of it, while [3], [4] and [5] each attack one slice of the same stack from below: kernel networking for GPU containers, eBPF intervention in running applications, and the security surface AI adds. The common thread is that the interesting decisions now sit underneath the application — in data paths, in platform contracts, in guardrails — and that AI has raised the stakes on all three at once. For a technical leader the value is seeing how large-scale operators actually sequence these choices rather than arguing about them in the abstract.

Nearby: Agent serving infrastructure, Software supply chain trust, AI-assisted incident response

**Sessions**
- Enchant Your AI and APIs with eBPF Magic 🪄 (LDN)
- How LinkedIn Runs Compute: Self-Managed Kubernetes on 500,000+ Bare-Metal Servers (SF)
- Inside LinkedIn's Kubernetes Ops Agent: Skills, Tools, and Guardrails (NYC)
- Exploding GPUs (LDN)
- Accelerating Container Networking: Fun with Fastpathing (LDN)

**Lenses**
- Staff: You can see concretely how the hard parts get built — extended Kubernetes APIs for stateless and stateful workloads with deployment and self-service debugging as first-class capabilities [1], composable skills that separate platform knowledge from bounded actions and multi-step workflows [2], and kernel-level driver stacking or eBPF hooks that change running behaviour without touching application code [3][4].
- Architect: The recurring design question is where to draw the boundary: [1] argues for a layered platform with explicit contracts between machine lifecycle, cluster management and workloads, while [3] and [4] show teams buying performance and flexibility by pushing logic down into the kernel and network data path — and [5] reminds you that every one of those layers is also an attack surface that needs mapped controls.
- Director: This is the operating cost of AI on infrastructure you already own: [1] describes a centrally run migration of 25M CPU cores across 500k+ nodes supporting 110k deploys a week for thousands of developers, [2] describes mining ticket and support history to cut recurring operational load, and [5] frames the governance gap that leaves critical services exposed while AI adoption outruns controls.

## 21. Model serving platforms  ·  6 sessions (BOS 1, SF 2, NYC 1, LDN 2)

Area: **AI infrastructure**

*The model is the easy part — the serving layer underneath it is where your latency, reliability and cloud bill actually get decided.*

Five of these sessions describe the layer beneath the model: the serving platforms, application runtimes, data estates and hardware that decide whether an AI feature survives real traffic. Practitioners at Netflix, Booking.com and CERN describe inference systems shaped as much by org structure and legacy migrations as by model quality, while an analyst session describes the physical and economic constraints — power, HBM yield, advanced packaging — that set the ceiling on capacity. The stated problem is widening: one session claims production AI costs run 380% over pilot projections because agentic traffic multiplies load on infrastructure built for human-speed workloads. For leaders, the recurring message is that inference is an operations and economics problem with a model attached, not the reverse.

Nearby: Agent serving infrastructure, Enterprise AI platform architecture, Agent runtime platforms

**Sessions**
- One Infrastructure, Every Model: How Netflix Scales ML & GenAI (NYC)
- Failing in Layers: Lessons from Rebuilding Netflix's ML Serving Platform (SF)
- Behind Booking.com's AI Evolution: The Unpolished Story (LDN)
- Why Optimized Application Infrastructure (not just GPUs and LLMs) Can Scale Your AI Investments (SF)
- From Fab To Token - The State Of The Market (BOS)
- Machine Learning at the Edge of Scale and Speed: Nanosecond Inference at the CERN Large Hadron Collider (LDN)

**Approaches**
- **Consolidate onto one shared serving platform**: Netflix describes a five-year effort to merge dozens of bespoke inference services into a single multi-tenant platform serving ~1M requests/sec across 300+ models, with one deployment contract, support for many latency regimes (10ms to 300ms+), and explicit admission control and concurrency limits. The same team describes splitting the platform into synchronous (recommendations, search) and asynchronous batch (ASR, translation) modes, and argues that consolidation is preferable to re-building core infrastructure for every model iteration. — Failing in Layers: Lessons from Rebuilding Netflix's ML Serving Platform (SF); One Infrastructure, Every Model: How Netflix Scales ML & GenAI (NYC)
- **Absorb AI load in the existing application runtime**: Azul describes the 'Ferrari problem' — LLM calls, RAG and agentic workflows running against Kafka, Flink, Spark, Cassandra, Trino and the surrounding Java estate that was built for human-speed workloads. The proposed approach is to optimise the application runtime in place, with no code changes and no re-architecture, so that AI demand is absorbed rather than becoming the bottleneck, and to fund AI investment from spend already going through the existing estate. — Why Optimized Application Infrastructure (not just GPUs and LLMs) Can Scale Your AI Investments (SF)
- **Co-design models with the hardware**: CERN describes a multi-tier trigger of ASICs, FPGAs, CPUs and GPUs that rejects >98% of collision data within microseconds, and presents hardware-aware model design, quantisation, sparsity and hardware-software co-design as the way to hold ultra-low latency and low power as HL-LHC data rates approach ~5% of global internet traffic. This is the extreme end of the same tradeoff: change the model to fit the machine rather than the machine to fit the model. — Machine Learning at the Edge of Scale and Speed: Nanosecond Inference at the CERN Large Hadron Collider (LDN)
- **Grow the platform organically instead of planning it**: Booking.com describes an AI architecture that began with data scientists on Perl scripts and MySQL queries and grew over two decades into ranking, recommendations, content intelligence and GenAI platforms, including an Agent Catalog. The described path includes a MySQL setup that scales without a caching layer, a seven-year Hadoop-to-cloud migration, and real-time inference serving billions of predictions daily at sub-20ms — evolution under load rather than a greenfield blueprint. — Behind Booking.com's AI Evolution: The Unpolished Story (LDN)
- **Treat capacity as a procurement and market problem**: SemiAnalysis describes the supply side of the same infrastructure question: hyperscaler versus 'Neocloud' cost-performance tradeoffs, HBM yield and CoWoS packaging constraints, the InfiniBand versus Ultra Ethernet contest, and a pivot to behind-the-meter generation such as onsite gas turbines because the commercial grid is described as failing to meet AI demand. — From Fab To Token - The State Of The Market (BOS)

**Lenses**
- Staff: You will find the concrete mechanics of serving described here — admission control and concurrency limits that hold under load, sync versus async failure modes, what is worth measuring in production, and hardware-aware techniques like quantisation and sparsity when the latency budget is measured in microseconds.
- Architect: The core structural tradeoffs are laid out: one platform versus many latency regimes, the operational cost of multi-tenancy, where to draw the boundary between business logic and model logic, whether the application runtime or the accelerator is the binding constraint, and whether capacity should be rented, benchmarked or owned.
- Director: This is where AI budgets actually break — pilot-to-production cost overruns, the case for funding AI from spend already flowing through the existing estate, the coordination tax that bespoke inference services impose on teams, and supply-chain and power timelines that sit outside your control but set the ceiling on your roadmap.

## 22. Architecture evolution at scale  ·  14 sessions (SF 6, LDN 8)

Area: **Scale and reliability**

*Your architecture worked at the size you built it for — now new products, new markets and new traffic keep breaking the assumptions it was designed around, and you have to change it without stopping the business.*

This cluster is about what happens when a system outgrows the assumptions it was designed around — new products, new markets, new regulatory domains, new traffic shapes — and the architecture has to change while still serving customers [1][7][12]. Several sessions are explicitly retrospective case studies: Netflix's commerce system evolving from one country and one currency to global streaming [7], Nubank's decade of growth from one product and market to many [12], and Wise drifting from international transfers to a global account until coupling became friction [8]. A second strand is about making that change a repeatable organisational capability rather than a heroic project — migration platforms with escape hatches [4], platform capabilities sold as products [12], multicloud run as a product [14], and guardrails that let teams build things the platform team never anticipated [13]. It matters now because growth pressure is arriving faster than architecture can be rewritten, and multiple speakers describe the same failure mode: early pragmatic choices that were correct at small scale becoming the constraint that blocks the next phase [7][12][8].

Nearby: Cascading failure containment, Team topology for AI, Influence without authority

**Sessions**
- One-to-Many Products, One-to-Many Countries: Scaling Nubank to 127 Million Customers (LDN)
- From DVDs to Global Streaming: How Netflix’s Commerce Architecture Actually Evolved (LDN)
- From Fan-Out to Fast: Sub-100ms API Design in Distributed Systems (LDN)
- Architecting Nubank's Global Financial Infrastructure (SF)
- Evolving Wise Architecture to Power a Global Account (LDN)
- Game Time: How to (Unsuccessfully) 10x in a Week & (Successfully) 10x in a Year (SF)
- APIs That Can't Afford to Be Wrong: Lessons from Moving Money (SF)
- Scaling the Unknown: How monday.com Built Performance Guardrails for AI and Custom Apps (LDN)
- Managing Asynchronous APIs at Scale (LDN)
- Transitioning From a Startup to a Mature Platform (SF)
- Modernising Retail at Scale: Architecting a Cloud‑to‑Edge Platform for a Global Enterprise (LDN)
- Your Multicloud Strategy Is a Product Problem - Treat It Like One (LDN)
- Building a Migration Platform: Moving 100+ Netflix RDBMS Workloads to Aurora PostgreSQL (SF)
- Stop Fighting the Remodel: API Design for Models That Outgrew Their Boundaries (SF)

**Approaches**
- **Boundaries as products**: Treat internal subsystems and platform capabilities as products with their own customers, boundaries and roadmaps: Wise describes treating each internal subsystem as a third-party product 'sold' to other teams [8], Nubank describes offering platform capabilities as products with opinionated 'golden paths' that hide complexity from product engineers [12], and JP Morgan Chase describes framing multicloud strategy itself as a product with defined customers, outcomes, capability map and roadmap [14]. — Evolving Wise Architecture to Power a Global Account (LDN); One-to-Many Products, One-to-Many Countries: Scaling Nubank to 127 Million Customers (LDN); Your Multicloud Strategy Is a Product Problem - Treat It Like One (LDN)
- **Incremental decoupling over redesign**: Recognise when the original domain assumptions stop holding and loosen coupling incrementally rather than restarting: Netflix describes commerce evolving from one country and one currency to global streaming through 'pragmatic, incremental changes rather than a clean redesign' [7], Wise describes shifting from provider-pull to client-push flows and clean gateways to escape a 'distributed big ball of mud' [8], and Netflix's Ads team describes the explicit decision between overloading existing abstractions and committing to a remodel of core invariants [5]. — Stop Fighting the Remodel: API Design for Models That Outgrew Their Boundaries (SF); From DVDs to Global Streaming: How Netflix’s Commerce Architecture Actually Evolved (LDN); Evolving Wise Architecture to Power a Global Account (LDN)
- **Platform-ising the hard path**: Turn repeated, risky infrastructure work into a repeatable internal capability: Netflix describes a migration platform with automated data movement, byte-for-byte validation, resumable workflows and escape hatches for the hard cases [4], Tesco describes shared architectural patterns and platform principles used to unify cloud, private cloud and tens of thousands of store edge devices while evolving legacy in flight [11], and monday.com describes shifting from manual tuning to performance-oriented platform design with adaptive guardrails [13]. — Building a Migration Platform: Moving 100+ Netflix RDBMS Workloads to Aurora PostgreSQL (SF); Modernising Retail at Scale: Architecting a Cloud‑to‑Edge Platform for a Global Enterprise (LDN); Scaling the Unknown: How monday.com Built Performance Guardrails for AI and Custom Apps (LDN)
- **Explicit contracts and budgets**: Make interfaces explicit before scale hides them: Just Eat Takeaway describes using AsyncAPI, xRegistry, CloudEvents and schema registries to recover discovery, ownership and governance for events once word-of-mouth knowledge breaks down [10], eBay describes latency budgets, safe parallelism, non-amplifying timeouts and retries, and trace-driven observability as design constraints rather than hopes [9], and Imprint describes continuous reconciliation, edge-case-first design, latency under pressure and idempotency as principles for unforgiving environments [2]. — APIs That Can't Afford to Be Wrong: Lessons from Moving Money (SF); From Fan-Out to Fast: Sub-100ms API Design in Distributed Systems (LDN); Managing Asynchronous APIs at Scale (LDN)
- **Migrating in flight**: Change the system while it is still serving customers: Ro describes scaling the architecture 'while operating it in parallel' [1], Netflix describes transparent cutovers with only single-digit minutes of write downtime across 100+ workloads [4], Nubank describes zero-downtime runtime and database topologies that cannot afford maintenance windows or consistency trade-offs [3], and Tesco describes achieving platform consistency while evolving legacy systems in flight [11]. — Game Time: How to (Unsuccessfully) 10x in a Week & (Successfully) 10x in a Year (SF); Architecting Nubank's Global Financial Infrastructure (SF); Building a Migration Platform: Moving 100+ Netflix RDBMS Workloads to Aurora PostgreSQL (SF); Modernising Retail at Scale: Architecting a Cloud‑to‑Edge Platform for a Global Enterprise (LDN)

**Lenses**
- Staff: You get concrete signals for when an abstraction has stopped fitting — a provider that knows exactly who its clients are, or a provider exposing its internal logic [8] — plus the mechanics of surviving growth: idempotency and reconciliation [2], timeouts and retries that don't amplify failure [9], and guardrails for traffic you don't control [13].
- Architect: The recurring structural move is to make boundaries and contracts explicit before growth makes them invisible — subsystems treated as third-party products [8], event schemas and registries that expose undocumented consumers [10], latency budgets enforced across service boundaries [9], and system boundaries drawn to reduce blast radius as products and regulatory domains multiply [12].
- Director: These talks are mostly about the organisational half of scaling: coordinating a 100+ workload migration across hundreds of stakeholders without the platform team becoming a blocking approval gate [4], getting people aligned with change and continually evaluating progress [6], defining an operating model where multiple product teams build on common capabilities [11], and treating multicloud as an 'N problem' of clouds times lines of business times teams [14].

## 23. Cascading failure containment  ·  11 sessions (SF 5, LDN 6)

Area: **Scale and reliability**

*Your system will fail — the question is whether a local fault stays local, and whether your change and incident practices make the next outage worse.*

This cluster is about keeping systems up when parts of them fail: which mechanisms decide whether a local fault stays local or becomes an outage [1], how small problems snowball into progressive collapse [10], and what happens when a system hits one of its many limits [4]. Several sessions locate the risk in change rather than in traffic — freezes, release gates, deployment confidence and governance are all treated as risk controls rather than bureaucracy [2][11][1]. Others argue you should reason about failure before it occurs, either through formal specification and abstract models [6] or through explicit "resilience stories" and cloud-failure scenarios [7]. The common thread for a leader is that resilience is designed and governed deliberately, not obtained by adding parts or by pausing change.

Nearby: Architecture evolution at scale, AI-assisted incident response, Software supply chain trust

**Sessions**
- Critical Path: Nine Reliability Patterns from Processing 350 Million Payments a Day (SF)
- Saturation: How Your Software Will Fail at Scale (SF)
- Keeping the Nation On-Air: How We Think About Resilience at the BBC (LDN)
- Understanding Progressive Collapse: How To Avoid A Cascading Failure (LDN)
- Shielding the Core: Architecting Resilience with Multi-Layer Defenses (LDN)
- The Freeze Paradox: Why Stopping Deployments Doesn't Stop Failures (SF)
- How To Run on Three Clouds at Once, and When Not To (LDN)
- Why Governance Matters: The Key to Reducing Risk Without Slowing Down (LDN)
- How to Find Resilience Bugs in Systems that Don't Exist (LDN)
- Legacy as Leverage: How Brownfield Work Builds Technical Judgment (SF)
- What Is Incident Severity, but a Lie Agreed Upon? (SF)

**Approaches**
- **Design the critical path, contain the blast radius**:  — Critical Path: Nine Reliability Patterns from Processing 350 Million Payments a Day (SF); Shielding the Core: Architecting Resilience with Multi-Layer Defenses (LDN); Understanding Progressive Collapse: How To Avoid A Cascading Failure (LDN); Keeping the Nation On-Air: How We Think About Resilience at the BBC (LDN); How To Run on Three Clouds at Once, and When Not To (LDN)
- **Absorb overload before it cascades**:  — Saturation: How Your Software Will Fail at Scale (SF); Shielding the Core: Architecting Resilience with Multi-Layer Defenses (LDN); Understanding Progressive Collapse: How To Avoid A Cascading Failure (LDN); Critical Path: Nine Reliability Patterns from Processing 350 Million Payments a Day (SF)
- **Make change safe instead of rare**:  — The Freeze Paradox: Why Stopping Deployments Doesn't Stop Failures (SF); Why Governance Matters: The Key to Reducing Risk Without Slowing Down (LDN); Critical Path: Nine Reliability Patterns from Processing 350 Million Payments a Day (SF)
- **Model failure before it happens**:  — How to Find Resilience Bugs in Systems that Don't Exist (LDN); How To Run on Three Clouds at Once, and When Not To (LDN); Saturation: How Your Software Will Fail at Scale (SF)
- **Operational language and long-tail ownership**:  — What Is Incident Severity, but a Lie Agreed Upon? (SF); Legacy as Leverage: How Brownfield Work Builds Technical Judgment (SF)

**Lenses**
- Staff: You get concrete mechanisms to reach for — failover switches, admission control and queueing, staged rollouts and production replay, resource limits, unified monitoring [1], layered edge/gateway/Kubernetes shielding [9] — plus a diagnostic habit: [1] proposes every RCA end with "why did the critical path not catch it?" and [4] reminds you saturation limits exist no matter how well the system is designed.
- Architect: The recurring structural question is where you concentrate invariants and where you let failure domains die alone — [1] argues for a centralised critical path with shared protocols and enforced invariants rather than a single runtime instance, while [7] shows the opposite bet of cloud-agnostic active/active/active and its operational cost, and [9] and [10] push containment outward to edge, gateway and network layers so small failures stay small.
- Director: Resilience is bought, not declared: [7] describes years of dead-ends and hard slog to unpick cloud-specific dependencies, [2] describes replacing blanket freezes with service-aware risk controls so change isn't paused during incidents, and [11] frames governance as the mechanism that reduces risk without slowing teams — all three are budget and adoption decisions as much as technical ones.

## 24. Observability cost and coverage  ·  5 sessions (SF 1, LDN 4)

Area: **Scale and reliability**

*You have more metrics, traces and dashboards than ever, and still can't answer "why is this slow?" — without a bigger bill, a bigger stack, or a customer's permission slip.*

These sessions describe the operational problem of collecting, filtering and acting on telemetry once a system is large, old, distributed or hosted somewhere you don't control. The recurring constraint is not whether you can gather data but whether you can afford it, export it, and reason with it: sampling to keep volume sane in a 20-year-old game system [2], tracing to make asynchronous queues legible [3], hardware counters for detail application metrics don't expose [4], and the build-vs-buy decision for the backend that stores it all [5]. Session [1] adds the hardest variant — debugging a data plane you cannot log into, using only the telemetry a customer's environment permits. Together they map the tradeoff between signal depth, cost, and the boundaries (organisational, contractual, hypervisor-level) that limit what you're allowed to see.

Nearby: Cascading failure containment, AI-assisted incident response, Architecture evolution at scale

**Sessions**
- Wrangling Telemetry at Scale: A Guide to Self-Hosted Observability (LDN)
- Uncorking Queueing Bottlenecks with OpenTelemetry (LDN)
- Understanding and Tuning System Performance with CPU Hardware Counters (LDN)
- How Eve Online Leverages Head Based Sampling to Observe "Fun" (LDN)
- Notes From 300 Installs Inside Someone Else's Cloud (SF)

**Lenses**
- Staff: You learn which instrument to reach for when the dashboard lies — trace-driven debugging for queues and producers/consumers ([3]), head-based sampling to make telemetry affordable in a 20-year-old system ([2]), and hardware counters as a deeper performance signal that was previously hidden by the hypervisor ([4]).
- Architect: The group frames observability as a structural decision, not a tool purchase: whether you own the backend ([5]), whether you ship data to a central SaaS or push the data plane into the customer's environment ([1]), and which layer of signal — traces across async boundaries ([3]), sampled events ([2]), or CPU counters ([4]) — you make load-bearing for debugging.
- Director: Cost and control dominate: sampling exists to observe behaviour "without breaking the bank" ([2]), self-hosting is driven by growing bills, auditors and hitting the limits of a SaaS provider ([5]), and hosting a vendor's software in your own VPC transfers the pager to you while the customer keeps the infrastructure ([1]).

## 25. Streamhouse and table formats  ·  16 sessions (SF 7, LDN 9)

Area: **Data platforms**

*You're running separate batch, streaming and serving stacks that have drifted into three copies of the truth — and now AI features want fresh, queryable data from all of them at once.*

This cluster is about collapsing the batch, streaming, serving and AI-serving stacks into one low-latency data platform, and about the engine, format and hardware work needed to make that latency real. Several sessions argue the current topic-centric, multi-system arrangement accumulates duplicated data, fractured truth and inconsistent guarantees [14], while others push latency down inside existing engines — Spark's Real-time Mode [1], Chronon's feature serving [9], Polars' async execution engine [13] — or into new formats and layouts like Vortex [15] and columnar vector search [16]. A second thread is AI as the reason this matters now: agents and LLM workloads are described as compressing decision time to seconds and demanding shared, live, semantic context [4][5], vector and file types in table formats [6], and AI-ready multi-cloud platforms that decouple storage, compute and inference [8][12]. The practical value for a leader is a map of where consolidation is happening (table formats, freshness tiers, single engines) versus where specialization is being argued for (vector systems, GPU-native formats, stateless brokers).

Nearby: Model serving platforms, Sharded stateful stores, Agent serving infrastructure

**Sessions**
- Building a StreamHouse: Turning Kafka Streams into a Millisecond Query Layer (SF)
- Looking Under the Hood: Data Processing Systems Performance Tricks (and How to Apply Them to Your Code) (LDN)
- The Rise of the Streamhouse: Idea, Trade-Offs, and Evolution (LDN)
- Apache Spark: Structured Streaming Real-Time Mode (SF)
- Iceberg V4: The Next Chapter in Table Formats (SF)
- One Does Not Simply Add Synchronous Writes - Bridging Batch and Real Time with Apache Iceberg (SF)
- Building an AI Ready Global Scale Data Platform (LDN)
- From S3 to GPU in One Copy: Rethinking Data Loading for ML Training (LDN)
- Chronon - Mixed-Workload Data Processing Framework (LDN)
- Building a Data Platform with AI (SF)
- Vector Search on Columnar Storage (LDN)
- Breaking Down the Walls to Python & Big Data + AI Performance with Transpilation and LLMs (SF)
- The Context Gap: Why Correct Agents Fail (SF)
- Multi-Cloud Distributed databases for Agentic AI (LDN)
- Introducing Tansu.io -- Rethinking Kafka for Lean Operations (LDN)
- Not Just I/O: Using Async/Await for Computational Scheduling (LDN)

**Approaches**
- **Table-centric convergence**: Make tables the primary primitive and model 'real-time' as freshness tiers rather than separate systems. [14] describes the Streamhouse as a table-centric architecture that extends the lakehouse with continuous ingestion and continuous maintenance so one copy of data serves low-latency and historical workloads via SQL, walking through evolution from batch refreshes to near-real-time to hot/warm/cold SLAs. [4] describes a concrete StreamHouse built on Kafka as durable source of truth with Flink materialized views, recomputable serving state, standardized state layout, and hot/warm/historical tiering. [7] describes making Iceberg the source of truth for a batch ingestion platform that customers pushed to behave like an operational database, with Temporal workflows propagating committed changes to low-latency serving systems. [1] describes Spark Real-time Mode extending Structured Streaming to millisecond latency so one engine covers batch/ETL and low-latency workloads, and [6] describes table-spec work (adaptive metadata, column-level updates, generated/virtual columns) that keeps the table format viable as the shared substrate. — Apache Spark: Structured Streaming Real-Time Mode (SF); Building a StreamHouse: Turning Kafka Streams into a Millisecond Query Layer (SF); Iceberg V4: The Next Chapter in Table Formats (SF); One Does Not Simply Add Synchronous Writes - Bridging Batch and Real Time with Apache Iceberg (SF); The Rise of the Streamhouse: Idea, Trade-Offs, and Evolution (LDN)
- **Engine-level latency engineering**: Attack latency inside the engine rather than by adding systems. [11] describes opening the lid on data processing systems — vectorized execution, branch-aware operators, cache-optimized layouts, late materialization, compressed-buffer processing, adaptive execution paths — and abstracting them into techniques applicable to your own code. [13] describes using Rust async/await as a cooperative scheduling paradigm (not just I/O) to build Polars' streaming, NUMA-aware, cache-friendly query engine. [2] describes moving computation to the data by transpiling Python UDFs into Catalyst expressions, and going further with LLM-driven conversion of larger code blocks. [9] describes Chronon's internal algorithms and optimizations for generating training data at scale and serving features at very low latency behind a high-level API. — Breaking Down the Walls to Python & Big Data + AI Performance with Transpilation and LLMs (SF); Chronon - Mixed-Workload Data Processing Framework (LDN); Looking Under the Hood: Data Processing Systems Performance Tricks (and How to Apply Them to Your Code) (LDN); Not Just I/O: Using Async/Await for Computational Scheduling (LDN)
- **Format and storage redesign**: Redesign file formats and storage layouts so AI and vector workloads stop paying for analytical assumptions. [15] describes Vortex, a columnar format with composable encodings that decompress on GPU, independent column chunking, and a layout tree that turns a query into byte-range reads from S3, enabling a single-copy S3-to-GPU path with no CPU in the data path. [16] describes research (PDX) showing highly optimized vector search kernels benefit from columnar storage, plus optimized vector ingest, tailored indexing, and integrated evaluation of vector predicates inside DuckDB. [6] describes first-class file and vector types proposed for Iceberg V4 to open the format to AI and search workloads. [10] describes Tansu, a Kafka-protocol-compatible broker with stateless brokers and pluggable storage (Postgres, SQLite, S3, in-memory) that can write topics directly into Iceberg or Delta. — Iceberg V4: The Next Chapter in Table Formats (SF); Introducing Tansu.io -- Rethinking Kafka for Lean Operations (LDN); From S3 to GPU in One Copy: Rethinking Data Loading for ML Training (LDN); Vector Search on Columnar Storage (LDN)
- **AI-ready multi-cloud platforms**: Design the platform for global availability and AI workloads without new lock-in. [8] describes decoupling storage, compute, and AI workloads across regions and providers so analytics, vector search, and LLM inference run on shared datasets, with embeddings pipelines, vector indexes, cross-region disaster recovery, and cost management that accounts for data gravity and GPU-heavy workloads. [12] describes distributed databases as the consistency-plus-scale substrate for always-on, multi-cloud platforms serving production agentic AI. [16] and [15] both sit here in that vector data now needs database-grade services and infrastructure, not a side channel. — Building an AI Ready Global Scale Data Platform (LDN); Multi-Cloud Distributed databases for Agentic AI (LDN); From S3 to GPU in One Copy: Rethinking Data Loading for ML Training (LDN); Vector Search on Columnar Storage (LDN)
- **AI operating and consuming the platform**: Treat AI as both an operator of the platform and a new consumer of its context. [3] describes AI-assisted platform workflows that pull context from support threads, docs, logs, runbooks and ownership metadata to summarize needs, propose next steps, route owners and detect repeated support patterns — with validation checks before anything changes and explicit boundaries between AI suggestion, automated validation, and human approval. [5] describes the failure mode where two agents make semantically incoherent edits that merge cleanly, and argues correct context must be shared, live and semantic simultaneously — proposing incremental materialization, hybrid row/columnar storage and unified retrieval under one snapshot. [2] sits at the edge, using LLMs as a non-deterministic compiler for performance. — Breaking Down the Walls to Python & Big Data + AI Performance with Transpilation and LLMs (SF); Building a Data Platform with AI (SF); The Context Gap: Why Correct Agents Fail (SF)

**Lenses**
- Staff: The performance work is concrete and portable — [11] on vectorization, branch behavior and cache layouts, [13] on async/await as a scheduling primitive, [2] on UDF serialization and transpilation, and [15] on single-copy S3-to-GPU paths — so you can judge whether a latency claim is an architectural property or an engineering trick.
- Architect: The core structural question is where truth lives and how many clocks your stack answers with — [14] argues topic-centric stitching accumulates duplicated data, fractured truth and inconsistent guarantees, while [5] warns that every added system is another honest answer about a different instant, and [16] frames the counter-argument that vector search may need database services like transactions and access control rather than a new specialized system.
- Director: This is where consolidation spend, operational load and AI readiness collide: [1] pitches retiring a separate low-latency streaming system, [10] pitches cutting Kafka's replicated storage and consensus to shrink operations, and [8] and [12] frame multi-cloud, data gravity and GPU-heavy cost as the budget realities you'll be asked about.

## 26. Sharded stateful stores  ·  4 sessions (SF 4)

Area: **Data platforms**

*Your stateful fleet is fine until traffic spikes — and by the time the resharding finishes, the spike is over and the bill is already wrong.*

These four sessions all sit on the same problem: once your data is sharded and stateful, capacity is no longer a knob you turn — it is a live data-migration problem. [1] describes a fleet of hundreds of Valkey and Memorystore clusters where a resize means moving ownership of key ranges while traffic is live, and argues that rebalancing takes long enough that reacting to a peak is already too late. [2] goes one layer down into the migration mechanics themselves, surveying resharding architectures and Valkey's Atomic Slot Migration, while [3] attacks the same cost pressure from the byte side with encoding and compression for a petabyte-scale key-value platform. [4] reframes the question entirely, arguing that object storage's economics and built-in durability are worth accepting high per-request latency and immutability constraints for. It matters now because the expensive part of stateful infrastructure has shifted from 'can it hold the data' to 'can we move, shrink and place that data without an engineer in the loop'.

Nearby: Streamhouse and table formats, Architecture evolution at scale, Cascading failure containment

**Sessions**
- Live Resharding Without Regret: Lessons from Building Valkey's Atomic Slot Migration (SF)
- Autoscaling 800 Valkey Clusters: Distributed Systems Lessons from Scaling Stateful Fleets (SF)
- You Should Be Building on Object Storage (SF)
- Orderly Keys, Wild Values: Adaptive Compression for Distributed Key-Value Storage (SF)

**Lenses**
- Staff: Exercise the resharding path continuously rather than annually, because a path that only runs when a human resizes a cluster has bugs you haven't found [1], and put verification, simulation testing, dictionary versioning and fallback paths in place before shipping data-format or migration changes [3].
- Architect: The single number that shapes your whole scaling policy is how long a resize actually takes — [1] argues that figure decides whether you can react to demand or must predict it, and that scale-out is a scheduling problem while scale-in is a data-safety problem.
- Director: Capacity savings from one-off right-sizing campaigns decay the moment traffic shifts [1], so the business case here is continuous automation plus footprint, network IO and p99 guardrails [3] — weighed against substrate choices that trade per-request latency and API cost for durability you don't have to build [4].

## 27. Software supply chain trust  ·  10 sessions (BOS 1, LDN 9)

Area: **Foundations and craft**

*The guarantees your platform actually depends on — memory safety, dependencies, vendors, protocols — mostly belong to someone else, and nobody has decided who owns them.*

This cluster is about the layers beneath the application — memory safety, boot chains, dependency lifecycles, protocol and auth boundaries, and who controls the infrastructure you run on — and about the fact that most of the guarantees your platform rests on are owned by someone else. Several sessions argue the surface (APIs, clusters, users) is where teams stop looking, while the security and performance outcomes are actually determined further down [5], [3]. Others argue the dependency itself is the risk: whether that is a single cloud provider [2], centralised web services [9], hundreds of first-party vendor MCP servers [1], or open-source components that reach end of life [8]. What makes it urgent now is the combination of arriving hardware ([3]), arriving regulation ([6]), arriving vendor tooling at scale ([1]) and arriving geopolitical pressure ([2]) on stacks that were not designed for any of them.

Nearby: Cascading failure containment, Redefining developer roles, Architecture evolution at scale

**Sessions**
- Building on Bedrock: A Security Philosophy from Bootloader to Runtime (LDN)
- From Chaos to Clarity: Modern SBOM Practices That Actually Work (LDN)
- Spritely: Infrastructure for the Future of the Internet (LDN)
- Adopting Memory-Safety and Fine-Grained Compartmentalisation With CHERI (LDN)
- A Deterministic Simulation Testing (DST) Journey: From WASM in Go to State Machines in Rust (LDN)
- Engineering for the Long Haul: Operating Open Source at Scale (LDN)
- Mitigating Geopolitical Risks with Local-First Software and atproto (LDN)
- The MCP Megalith: Surviving the 1,000-Tool Explosion and Auth Fragmentation (BOS)
- Automatically Retrofitting JIT Compilers (LDN)
- Use<’lifetimes> For<’what> (LDN)

**Lenses**
- Staff: You will be the person deciding whether to recompile onto a capability-safe platform ([3]), derive tooling from what already exists instead of hand-maintaining it ([4]), or accept a standard that is still moving ([1]) — and each choice shows up later as maintenance cost.
- Architect: The group's core tradeoff is where to place a guarantee: in hardware and compilers ([3]), in a mediating gateway ([1]), in process and lifecycle ([6], [8]), or by removing the central dependency altogether ([2], [9]) — each buys control at a different price in complexity and adoption.
- Director: Most of the risk here is inherited rather than chosen — vendor tool sprawl ([1]), end-of-life open source ([8]), regulatory exposure ([6]) and geopolitical dependence on a single cloud region ([2]) — and the cheap moves are organisational (SBOM lifecycle, patching contracts, gateways) rather than rewrites.

## 28. Redefining developer roles  ·  7 sessions (SF 2, LDN 5)

Area: **Foundations and craft**

*AI is changing who writes your code, what your engineers have to be good at, and which platforms hold it up — and you're expected to plan for it before you can tell signal from hype.*

This group circles one question: what happens to software work when AI changes who is building and how fast. [5] frames it as teams "mass-adopting tools you don't fully trust" while delivery stability drops and newly hired juniors are measurably worse at debugging, grounding the claim in cited survey and DORA data. [7] describes the same shift from the platform side, where Netlify onboarded millions of developers who have never written code by hand and watched existing tooling, architecture and security assumptions break at that scale. [3] zooms out to argue these shifts are cyclical — ideas recur, no technology is ever quite as good as promised, and codebases are carrying an "AI hangover" — while [1] and [4] turn inward to how individual engineers keep learning when tooling configs change once a fortnight, and [6] takes the build-side option of running inference in the browser to sidestep third-party cost and PII exposure.

Nearby: AI code review, Influence without authority, AI delivery pipeline redesign

**Sessions**
- Tools That Enable the Next 1B Developers (LDN)
- Learning Out Loud (Under Near-Existential Pressure) (SF)
- Learning Out Loud (Under Near-Existential Pressure) (LDN)
- Panel: Who Builds the Frontend Now? (And What Breaks When They Do) (LDN)
- The Free-Lunch Guide to Idea Circularity (LDN)
- The Men in Black Know What's in Your JavaScript and How to Fix it! (SF)
- Running AI at the Edge: Running Real Workloads Directly in the Browser (LDN)

**Lenses**
- Staff: You need to know which skills are appreciating: [5] asks what happens to debugging and architectural judgement when AI scaffolds the app, and [6] gives a concrete, benchmarkable alternative — local inference — to the default of calling a third-party API.
- Architect: The group's core tradeoff is where intelligence and judgement should live — in the platform and tooling that mediate AI for a huge new builder population [7], in the browser next to the data [6], or in the engineer's own architectural judgement, which [5] proposes as a possible moat while questioning whether reviewing code you didn't write changes what that judgement is worth.
- Director: You are being asked to plan teams around adoption numbers you don't trust — [5] cites 84% AI adoption against 3% high trust and declining delivery stability — while [7] describes a builder population growing by orders of magnitude and [1]/[4] describe the learning burden that lands on the engineers still on your team.

## Companies (most sessions first)

Netflix 11, LinkedIn 8, OpenAI 7, Databricks 5, DoorDash 5, Datadog 4, Google 4, Meta 4, Anthropic 3, Antithesis 3, BBC 3, Doubleword 3, Google Cloud 3, Imprint 3, Klaviyo 3, Lucidic AI 3, Spotify 3, Tessl 3, Unblocked 3, Adobe Photoshop 2, Airbnb 2, Baseten 2, Booking.com 2, Duolingo 2, Dynatrace 2
