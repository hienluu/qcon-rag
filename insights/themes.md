# Theme review — 29 themes, generated 2026-12-24

Model momento/zai-org/GLM-5.3-Flash-Fast. Sessions listed most typical first; ⚠ marks ones the model thinks don't belong.

## 0. Agent Platform Architecture  ·  16 sessions (BOS 10, SF 1, NYC 4, LDN 1)

Area: **Agent Production Systems**

*How do we take agents from demos to reliable, cost-controlled, multi-tenant production systems?*

These sessions describe the gap between a working agent prototype and a hardened production system: state that survives crashes, unpredictable latency and cost, context bloat, and repetitive infrastructure every team rebuilds. They matter now because agentic workloads are turning inference into a continuous, distributed-systems problem where tokens, not GPUs, dominate cost. The group spans runtime design, platform/gateway patterns, and workflow decomposition, mostly described by teams at large-scale consumer and enterprise companies.

Nearby: Agent Reliability Operations, Agent Control Planes, LLM Serving at Scale

**Sessions**
- Building Agents for Production: Lessons from a LangChain SRE Agent in Production (NYC)
- Building an AI Gateway Without Frameworks: One Platform, Many Agents (LDN)
- Beyond the Prototype: Scaling Framework Agnostic AI Agent Infrastructure with Ray (BOS)
- Beyond Sandboxes: Architecting Durable Runtimes for AI Agents (BOS)
- Building GenAI Platform at DoorDash (BOS)
- Multi-Agent Patterns from Spotify’s AI Powered Advertising Platform (BOS)
- Batch Intelligence at Scale: Cost-Efficient Multi-Agent LLM Workflows with Built-In Resilience (BOS)
- Open Source Agentic Inference: Unlocking the Harness with vLLM (NYC)
- Autonomous Marketing at Klaviyo: Architecting Composer and 1:1 Personalization at Scale (BOS)
- Actors for Agents: Patterns for Production AI (BOS)
- Bring AI Agents to Millions of People Where They Already Text (SF)
- From Models to Agents: Building Context-Aware Consumer AI at Scale at DoorDash (BOS)
- Put Inference in Its Place: Decomposing AI Workflows That Behave the Same on Run 1,000 (NYC)
- Make Each Token Count: Compression, Caching, and Retrieval for Production LLM Context (NYC)
- Klaviyo Customer Agent: Building Bi-Directional Conversational Commerce at Scale (BOS)
- Solving Context Bloat: Semantic Tool Routing in Multi-Server MCP Environments (BOS)

**Approaches**
- **Durable runtimes and execution primitives**: [1] describes rebuilding agent infrastructure on the actor model with supervision trees and write-through state; [5] argues sandboxing protects tools but not the agent loop, and describes durable execution history, replay and recovery; [15] describes a workflow runtime that confines inference to judgment-only steps and runs everything else as deterministic code. — Actors for Agents: Patterns for Production AI (BOS); Beyond Sandboxes: Architecting Durable Runtimes for AI Agents (BOS); Put Inference in Its Place: Decomposing AI Workflows That Behave the Same on Run 1,000 (NYC)
- **Shared platforms and gateways**: [6] describes DoorDash's LLM Gateway, batch inference platform and agent development kit to stop duplicated plumbing; [16] describes Zoox's framework-free AI gateway owning the agent loop behind an API contract; [2] describes Klaviyo's autonomous marketing architecture on a shared data platform with MCP interoperability; [11] describes a distribution layer for running agents natively across messaging channels; [10] describes an MCP gateway that routes only semantically relevant tools into context to fight context bloat. — Autonomous Marketing at Klaviyo: Architecting Composer and 1:1 Personalization at Scale (BOS); Building GenAI Platform at DoorDash (BOS); Building an AI Gateway Without Frameworks: One Platform, Many Agents (LDN); Bring AI Agents to Millions of People Where They Already Text (SF); Solving Context Bloat: Semantic Tool Routing in Multi-Server MCP Environments (BOS)
- **Multi-agent decomposition and orchestration**: [9] describes Spotify's pattern catalog for drawing agent boundaries between reasoning, tools and deterministic code; [3] describes a batched, cost-optimized multi-agent pipeline with structured outputs and grounding; [12] describes narrow subagents, read/write splits and human-in-the-loop gating in a LangGraph SRE agent; [4] describes a framework-agnostic Ray-based deployment layer decoupling orchestration from execution. — Batch Intelligence at Scale: Cost-Efficient Multi-Agent LLM Workflows with Built-In Resilience (BOS); Multi-Agent Patterns from Spotify’s AI Powered Advertising Platform (BOS); Building Agents for Production: Lessons from a LangChain SRE Agent in Production (NYC); Beyond the Prototype: Scaling Framework Agnostic AI Agent Infrastructure with Ray (BOS)
- **Context and cost engineering**: [13] describes treating context as a managed resource via compression, cache-aware prompt alignment and tiered retrieval; [14] describes open-weight agentic inference serving where the API contract, tool lifecycle and cost-per-task economics are architectural concerns; [7] describes balancing LLM flexibility with deterministic orchestration and policy enforcement in conversational commerce; [8] describes shifting consumer personalization from static models to context-aware agentic experiences with evaluation strategies. — Make Each Token Count: Compression, Caching, and Retrieval for Production LLM Context (NYC); Open Source Agentic Inference: Unlocking the Harness with vLLM (NYC); Klaviyo Customer Agent: Building Bi-Directional Conversational Commerce at Scale (BOS); From Models to Agents: Building Context-Aware Consumer AI at Scale at DoorDash (BOS)

**Lenses**
- Staff: Concrete patterns for the hardest build problems: durable state, agent boundaries, context management and tool routing you can apply directly.
- Architect: Tradeoffs between frameworks and primitives, determinism vs. agent flexibility, and where to place the agent loop, gateway and execution boundaries in your architecture.
- Director: Platform-vs-team-ownership decisions, token cost as a budget line, and governance/safety mechanisms (human-in-the-loop, evaluation) that determine whether agents can be trusted at scale.

## 1. Agent Reliability Operations  ·  17 sessions (BOS 5, SF 7, NYC 3, LDN 2)

Area: **Agent Production Systems**

*Your agents demo well but fail silently, drift, and burn tokens in production — and nobody agrees on which knob to turn when quality drops.*

A wave of 2026 sessions tackles the gap between impressive agent demos and agents that hold up under real traffic: non-determinism, silent failures, compounding errors in long-running runs, and security exposure that content moderation doesn't cover ([4], [10], [16], [9]). The emerging consensus is that agents are a systems-and-control problem, not a model problem — the surrounding harness, context pipeline, evaluation loop, and memory matter more than the model itself ([2], [4], [6], [17]). Several talks describe closing the loop: turning production failures into evals, replayable lessons, and even trained harness improvements ([7], [8], [10], [11], [15]). For leaders, this is the playbook for getting past the 90%-stuck-in-POC problem ([1]).

Nearby: Agent Control Planes, Agent Platform Architecture, Scaling Agentic Engineering

**Sessions**
- Skills, Memory, or Fine-Tuning? The Engineering Loop Behind Production Agents (SF)
- From Demo to Production: Why Agentic AI Systems Fail—and How to Fix Them (BOS)
- The Right 300 Tokens Beat 100k Noisy Ones: The Architecture of Context Engineering (LDN)
- Async Agents in Production: Failure Modes and Fixes (LDN)
- Silent Agent Failures: Detect and Fix Them Before Your Customers Notice (SF)
- Adaptive Systems in Production: What Recommendation Systems Can Teach Us About Agents (SF)
- From Signal To Impact: The Eval Loop Behind Doordash’s Agentic Ordering System (NYC)
- Data-Driven Optimization of AI Agents: From Hand-Tuned Harnesses to Model-Harness Co-Training (SF)
- AI Agents Have a Day Job, Too: Lessons from an Online Shop (NYC)
- From AI Agent Demo to Production: Automated Testing and Evaluation (BOS)
- Your Agents Lack Context: Here's How to Fix 'You're absolutely right!"' (SF)
- How Airbnb Guardrailed Its AI Customer Support Agent (SF)
- From Consumers to Builders: Turning 200 of our Team into Agent Creators in 2 Weeks (BOS)
- Dreams on Paper: How Agents Learn from Experience (SF)
- Beyond Prompting: Context Engineering for Production-Grade AI (BOS)
- Opening the Black Box: Critical Explainability for AI Agent Tool Selection with Kiji Inspector (BOS)
- Resets and Partial States: Practical Lessons for Post-Training Long-Horizon Agents (NYC)

**Approaches**
- **Evaluation and simulation harnesses**: Multi-turn simulation, calibrated LLM judges, intent-aware rubrics, and evals that prove context choices work — making quality measurable before and after launch ([1], [15], [17]). — From AI Agent Demo to Production: Automated Testing and Evaluation (BOS); Silent Agent Failures: Detect and Fix Them Before Your Customers Notice (SF); AI Agents Have a Day Job, Too: Lessons from an Online Shop (NYC); From Signal To Impact: The Eval Loop Behind Doordash’s Agentic Ordering System (NYC); The Right 300 Tokens Beat 100k Noisy Ones: The Architecture of Context Engineering (LDN)
- **Failure detection and attribution**: Taxonomies of silent failures, disagreement-across-reruns, anomaly detection on traces, and heuristics for deciding whether the prompt, skill, memory, tool, or architecture is at fault ([10], [11], [16]). — From Demo to Production: Why Agentic AI Systems Fail—and How to Fix Them (BOS); Silent Agent Failures: Detect and Fix Them Before Your Customers Notice (SF); Skills, Memory, or Fine-Tuning? The Engineering Loop Behind Production Agents (SF); Async Agents in Production: Failure Modes and Fixes (LDN)
- **Context and memory engineering**: Treating context as an designed architectural resource: dynamic loading, pruning, persistent memory, organizational context engines, and turning traces into replayable lessons ([2], [8], [12], [17]). — Beyond Prompting: Context Engineering for Production-Grade AI (BOS); Dreams on Paper: How Agents Learn from Experience (SF); Silent Agent Failures: Detect and Fix Them Before Your Customers Notice (SF); Your Agents Lack Context: Here's How to Fix 'You're absolutely right!"' (SF); The Right 300 Tokens Beat 100k Noisy Ones: The Architecture of Context Engineering (LDN)
- **Learning loops and training the harness**: Moving beyond hand-editing prompts to data-driven harness optimization, replay-based validation of lessons, and RL-style post-training with resets and partial states ([7], [8], [14]). — Data-Driven Optimization of AI Agents: From Hand-Tuned Harnesses to Model-Harness Co-Training (SF); Dreams on Paper: How Agents Learn from Experience (SF); Skills, Memory, or Fine-Tuning? The Engineering Loop Behind Production Agents (SF); Resets and Partial States: Practical Lessons for Post-Training Long-Horizon Agents (NYC)
- **Guardrails and defense in depth**: Layered safety stacks — input sanitization, jailbreak classifiers, history scrubbing, shadow testing — plus runtime configuration so behavior can change without redeployment ([9], [13]). — How Airbnb Guardrailed Its AI Customer Support Agent (SF); AI Agents Have a Day Job, Too: Lessons from an Online Shop (NYC)

**Lenses**
- Staff: Concrete patterns for the daily work: eval harnesses, validators in the harness, memory primitives, and failure taxonomies to build against ([1], [10], [15], [17]).
- Architect: The core tradeoff is treating context, memory, and evaluation as first-class architectural resources rather than prompt afterthoughts — with real choices between RAG, MCP, lookup, and training regimes ([2], [14], [17]).
- Director: Adoption, cost, and risk: how to unblock the POC-to-production pipeline, democratize agent building across the org, bound token costs of async agents, and centralize AI risk ([3], [9], [16]).

## 2. Agent Memory & Context  ·  11 sessions (BOS 4, SF 2, NYC 1, LDN 4)

Area: **Agent Production Systems**

*Your agents are only as good as the data, context, and memory you give them — and none of your existing infrastructure was built for that consumer.*

As AI agents move from prototypes to production, the bottleneck is shifting from models to the data and knowledge layers underneath them: enterprise data platforms, semantic models, organizational context, and long-term agent memory [1][2][9]. These sessions describe why traditional data lakes, transactional systems, and context windows weren't designed for non-deterministic, token-hungry reasoning loops [1][9], and how teams are building context engines, knowledge graphs, semantic layers, and memory platforms to close the gap [2][4][6][7][8][11]. The theme matters now because agents acting autonomously amplify every data quality, governance, and cost problem — and because token economics and hallucinations quietly kill agent projects that get the data layer wrong [1][3][5].

Nearby: Agent Reliability Operations, Agent Platform Architecture, Agent Control Planes

**Sessions**
- Building the Context Engine AI Agents Need (BOS)
- Context Engineering: Building the Knowledge Engine AI Agents Need (LDN)
- Architecting the Data Layer for AI Agents: From Transactional Systems to MCP and Semantic Models (BOS)
- From Retrieval to Reasoning: Building Production-Ready Agentic AI Systems with Knowledge Graphs (BOS)
- Better Models Need Better Memory: Building a Context Graph for Users and Agents (NYC)
- Beyond Context Windows: Building Cognitive Memory for AI Agents (LDN)
- Your Agents Have Amnesia: Lessons from Building a Memory Layer for Multi-Agent Systems (SF)
- Explicit Semantics for AI Applications: Ontologies in Practice (LDN)
- Avoid AI Concept Creep with a Knowledge Graph Created in Hours (LDN)
- From Natural Language to Trusted AI: A Hybrid Architecture for Safe, Accurate, and Context-Aware AI Query Generation (BOS)
- From Datasets to Data Products: Powering Trusted AI for Social Impact (SF)

**Approaches**
- **Agent-ready data platform architecture**: Architect the enterprise data layer for agents: route between transactional systems and data lakes, add low-latency serving, design scalable MCP servers, and manage token economics [1]. — Architecting the Data Layer for AI Agents: From Transactional Systems to MCP and Semantic Models (BOS)
- **Explicit semantics and knowledge graphs**: Make meaning explicit with ontologies and knowledge graphs — semantic layers, GraphRAG, and formal semantics to ground LLMs, reduce hallucinations, and enable reasoning [1][3][4][8][11]. — Architecting the Data Layer for AI Agents: From Transactional Systems to MCP and Semantic Models (BOS); From Natural Language to Trusted AI: A Hybrid Architecture for Safe, Accurate, and Context-Aware AI Query Generation (BOS); From Retrieval to Reasoning: Building Production-Ready Agentic AI Systems with Knowledge Graphs (BOS); Avoid AI Concept Creep with a Knowledge Graph Created in Hours (LDN); Explicit Semantics for AI Applications: Ontologies in Practice (LDN)
- **Organizational context engines**: Build context engines that synthesize organizational knowledge (decisions, Slack threads, review conventions) into queryable, permission-scoped understanding beyond naive RAG [2][10]. — Building the Context Engine AI Agents Need (BOS); Context Engineering: Building the Knowledge Engine AI Agents Need (LDN)
- **Agent memory platforms**: Build persistent memory platforms for agents: layered memory (semantic, episodic, working, procedural), shared multi-agent memory, and self-updating context graphs [6][7][9]. — Your Agents Have Amnesia: Lessons from Building a Memory Layer for Multi-Agent Systems (SF); Better Models Need Better Memory: Building a Context Graph for Users and Agents (NYC); Beyond Context Windows: Building Cognitive Memory for AI Agents (LDN)
- **Data products and ownership**: Curate data as owned data products so both people and AI can trust what agents act on [5]. — From Datasets to Data Products: Powering Trusted AI for Social Impact (SF)

**Lenses**
- Staff: This is the new systems-building frontier: designing memory tiers, query surfaces across vector/graph/relational stores, and deterministic/non-deterministic boundaries that hold up in production [1][6][9].
- Architect: The core tradeoffs are where to draw the semantic layer, which store owns which kind of knowledge, and how to route agent traffic across consistency, latency, and cost budgets [1][3][4].
- Director: Token economics, data ownership culture, and governance determine whether agent initiatives are financially viable and trustworthy — or quietly bankrupting the team [1][5][8].

## 3. LLM Evaluation Systems  ·  7 sessions (BOS 2, SF 1, NYC 2, LDN 2)

Area: **Agent Production Systems**

*Your LLM demo works, but you have no reliable way to know whether it's safe and effective for real users in production.*

Shipping an AI prototype is now easy; knowing whether it actually works — and keeping it working — is the hard part ([3], [7]). These sessions describe evaluation as an engineering discipline spanning offline testing, LLM-as-judge, tracing, human labeling, and online/A-B evaluation ([1], [2], [3], [7]). The stakes are highest in domains like health where failures carry real consequences ([7]), and the gap between benchmark scores and real-world reliability is widening as systems move to production ([7]).

Nearby: Agent Reliability Operations, Agent Control Planes, Agent Platform Architecture

**Sessions**
- Beyond Benchmarks: How Evaluations Ensure Safety at Scale in LLM Applications (LDN)
- The Revenge of the Data Scientist: Why Reliable AI Needs Evals, Traces, and Metrics (SF)
- Decision-Driven Evaluation for Generative AI (BOS)
- Building Reusable Evaluation Frameworks for Agentic AI Products (BOS)
- Architecting AI Driven Game Creation: From Research to Production Scale Systems (LDN)
- Building On-Device Health Models With Small, Medium, and Massive Datasets (NYC)
- Audio Processing with Large Language Models (NYC)

**Approaches**
- **Reusable eval frameworks and tooling**: [1] describes a centralized testing framework reusable across GenAI products, combining LLM-as-Judge, rules-based evaluations, and ML metrics, with patterns for dataset creation, tracing, and offline/live scoring. — Building Reusable Evaluation Frameworks for Agentic AI Products (BOS)
- **Decision-driven evaluation**: [2] describes tying every evaluation to a specific product/engineering decision (ship, invest, pivot), separating content quality from product impact, and prioritizing the riskiest uncertainties rather than accumulating 'metrics of convenience'. — Decision-Driven Evaluation for Generative AI (BOS)
- **Data-science rigor: error analysis and validated judges**: [3] describes treating LLM judges as classifiers validated against human labels, avoiding generic metrics, and building a harness of traces, labels, test sets, and experiments around the model. — The Revenge of the Data Scientist: Why Reliable AI Needs Evals, Traces, and Metrics (SF)
- **Full-lifecycle offline/online evaluation flywheel**: [7] describes an end-to-end framework covering pre-release evaluation (automated and human) and production evaluation (observability, A/B testing), motivated by safety-critical health AI. — Beyond Benchmarks: How Evaluations Ensure Safety at Scale in LLM Applications (LDN)

**Lenses**
- Staff: This is about building the testing, tracing, and scoring infrastructure that makes non-deterministic AI systems debuggable and continuously improvable ([1], [3], [7]).
- Architect: Evaluation shapes system structure — where tracing hooks live, how offline and online eval pipelines integrate, and how frameworks stay reusable across products ([1], [7]).
- Director: Evaluation is the gate for ship/invest/pivot decisions, controlling the risk and cost of AI adoption in safety-sensitive domains ([2], [7]).

## 4. Production Retrieval & Ranking  ·  6 sessions (BOS 3, SF 1, NYC 1, LDN 1)

Area: **Agent Production Systems**

*How to move retrieval and ranking beyond prototypes into latency-, cost- and eval-constrained production systems.*

These sessions describe the engineering of retrieval, ranking and recommendation pipelines that must operate under strict latency, cost and reliability constraints [1][3][4][5]. They cover the full stack: embedding and model training choices [2], retrieval and candidate-generation architecture [4][5][6], inference optimization [1][3][4], and evaluation frameworks [1][2][6]. The common thread is that model quality alone is insufficient — system design, serving infrastructure and trustworthy evals determine whether these systems deliver business value [1][2][6].

Nearby: Agent Platform Architecture, Agent Reliability Operations, Enterprise AI Platforms

**Sessions**
- Scaling LLM-Based Ranking Systems for Latency-Critical Search & Recommendation Workloads (BOS)
- Bridging Retrieval and Ranking: From LLM Embeddings and Graph Features to a GPU-Served DLRM (SF)
- Adaptive Recommenders in the Real World: Inference, Evals, and System Design (BOS)
- The New Architecture for Generative Search and Recommendations (NYC)
- Reliable Retrieval for Production AI Systems (LDN)
- Finetuning Your Embedding Model for Better Search: Learning from Agentic Search at Dell (BOS)

**Approaches**
- **Multi-stage retrieval-then-ranking pipelines**: Candidate generation narrows a huge corpus before expensive ranking; [4] describes pushing a full DLRM into the retrieval stage itself ('retrieval-as-ranking') on GPUs, while [1] describes hybrid embedding-based candidate generation plus multi-signal ranking. — Adaptive Recommenders in the Real World: Inference, Evals, and System Design (BOS); Bridging Retrieval and Ranking: From LLM Embeddings and Graph Features to a GPU-Served DLRM (SF); The New Architecture for Generative Search and Recommendations (NYC)
- **LLM-based scoring and generative architectures**: [3] describes a prefill-only LLM ranking architecture on SGLang for latency-critical workloads; [5] describes generative retrieval, sequence-aware ranking and end-to-end slate generation with semantic item tokens and constrained decoding. — Scaling LLM-Based Ranking Systems for Latency-Critical Search & Recommendation Workloads (BOS); The New Architecture for Generative Search and Recommendations (NYC)
- **Embedding model training and fine-tuning**: [2] describes contrastive training, negative sampling and when fine-tuning embeddings is justified; [4] describes where LLM embeddings capture semantics well and where explicit graph/edge features are needed. — Finetuning Your Embedding Model for Better Search: Learning from Agentic Search at Dell (BOS); Bridging Retrieval and Ranking: From LLM Embeddings and Graph Features to a GPU-Served DLRM (SF)
- **Retrieval reliability engineering for RAG**: [6] describes document parsing, chunking decisions, temporal scoring and agentic search as the levers that make RAG retrieval reliable. — Reliable Retrieval for Production AI Systems (LDN)

**Lenses**
- Staff: Concrete patterns for serving models under millisecond budgets — caching, quantization, prefill-only LLM scoring, sharded GPU indexes [1][3][4].
- Architect: Tradeoffs between retrieval depth, model size, latency and cost, and when generative architectures justify replacing proven retrieval-and-ranking designs [3][4][5].
- Director: These systems tie model investment directly to measurable business outcomes and A/B-tested value, with eval infrastructure as the gating factor for safe iteration and adoption [1][2][6].

## 5. Enterprise AI Platforms  ·  6 sessions (BOS 2, SF 2, NYC 2)

Area: **Agent Production Systems**

*Moving AI past the demo into governed, cost-aware, production platforms that real users depend on.*

These sessions describe the gap between AI that works in a demo and AI that survives production at enterprise scale. They cover platform architectures that separate data, intelligence and applications ([3]), infrastructure and governance for document processing ([4]), inference capacity planning at a global bank ([1]), and operationalizing safety-critical ML in a real-time marketplace ([2]). A panel rounds out the build-vs-orchestrate question for high-stakes domains ([6]). The common thread is that scale, trust, and cost—not model quality—are the hard problems.

Nearby: ML Inference Infrastructure, Agent Platform Architecture, Organizational AI Readiness

**Sessions**
- Inside Asimov: BlackRock’s Platform Architecture for Applied AI at Scale (SF)
- Why Your Document AI Fails in Production — And How to Fix the Infrastructure Underneath It (SF)
- Panel: The Frontier Is Coming for Your Workflows. Now What? (NYC)
- SafeChat: Building AI-Powered Safety Systems at Scale in a Real-Time Marketplace (BOS)
- Inferencing for Enterprises (BOS)
- Bring the Power of On-Device AI to Life with Google AI Edge and Gemma (NYC)

**Approaches**
- **Layered platform architecture**: [3] describes separating data, intelligence/context, and application/agent layers so capabilities evolve independently while sharing enterprise security and controls. — Inside Asimov: BlackRock’s Platform Architecture for Applied AI at Scale (SF)
- **Deterministic infrastructure and governance under AI**: [4] proposes deterministic document processing, confidence-based routing that escalates uncertain cases, and audit trails as the foundation for production document AI. — Why Your Document AI Fails in Production — And How to Fix the Infrastructure Underneath It (SF)
- **Layered ML with explicit speed/cost/accuracy tradeoffs**: [2] describes balancing speed, cost, and accuracy through layered ML systems for real-time moderation. — SafeChat: Building AI-Powered Safety Systems at Scale in a Real-Time Marketplace (BOS)
- **Build vs. orchestrate frontier models with domain expertise**: [6] describes Intuit's approach of pairing general models with domain training, a product harness, and permissioned customer data, deciding where to build own intelligence vs. orchestrate external models. — Panel: The Frontier Is Coming for Your Workflows. Now What? (NYC)
- **Enterprise-owned inference capacity**: [1] describes how a large enterprise evaluates owning inferencing at scale, where capacity demand comes from, and where technical challenges concentrate. — Inferencing for Enterprises (BOS)

**Lenses**
- Staff: This is about the unglamorous production engineering—routing, audit trails, layered ML, capacity—that makes AI systems actually run.
- Architect: The recurring structural question is where to draw layers and boundaries: data vs. intelligence vs. apps ([3]), deterministic infra vs. probabilistic models ([4]), build vs. orchestrate ([6]).
- Director: These talks frame the board-level decisions: owning vs. renting inference capacity ([1]), cost/speed/accuracy tradeoffs ([2]), and what survives the next frontier model ([6]).

## 6. AI Code Review & Impact  ·  14 sessions (BOS 2, SF 4, NYC 2, LDN 6)

Area: **AI-Assisted Engineering**

*AI now writes a large share of our code — how do we verify it, ground it in real context, and prove it's worth the spend?*

AI coding tools have moved from pilots to production infrastructure, with agents writing, reviewing, and shipping code at scale [4][3]. The bottleneck has shifted from adoption to verification, context, and trust: developers generate code faster than they can review it [3][7], and generic models miss each codebase's unwritten architectural rules [13]. These sessions describe how organizations measure real impact [4][11], engineer the context agents depend on [1][10], and rebuild review and governance practices for AI-generated code [5][8][14].

Nearby: Scaling Agentic Engineering, AI-Era Engineering Organizations, Agentic SDLC Harnesses

**Sessions**
- High-Signal AI Code Review That Adapts to Your Codebase at Scale (NYC)
- What 25 Trillion Tokens Reveal About How Developers Actually Adopt AI Agents (BOS)
- Code is abundant, Confidence is Scarce: What 1K Devs Say about Coding with Agents (SF)
- Code is abundant, Confidence is Scarce: What 1K Devs Say about Coding with Agents (NYC)
- Teaching Engineers, Trusting AI: How Education Enabled Autonomous Code Review (LDN)
- Feeling Faster Isn’t a Metric: Measuring AI’s Real Engineering Impact (SF)
- Refreshing Stale Code Intelligence (LDN)
- How To Kill the Code Review (SF)
- Context Is the New Code (LDN)
- From Pilot to Impact: How AI Is Transforming Large‑Scale Engineering (LDN)
- Making AI Reliable in the SDLC: The Role of Deterministic Context at Scale (BOS)
- Shipping Faster, Understanding Less (SF)
- State of Play: AI Coding Assistants (LDN)
- From Prompt to Production: How Spotify Builds Internal Tools in Days with AI and Platform Engineering (LDN)

**Approaches**
- **Grounding agents in engineered context**: Providing deterministic, machine-consumable representations of architecture and dependencies [1], treating context with full lifecycle rigor like code [10], and surfacing a repo's unwritten rules so tools respect them [13]. — Making AI Reliable in the SDLC: The Role of Deterministic Context at Scale (BOS); Context Is the New Code (LDN); Refreshing Stale Code Intelligence (LDN)
- **Rebuilding review and verification for AI code**: Guiding agents before code is written and verifying after [3], layered trust models replacing manual review [5], multi-agent review pipelines with validation filtering [8], and risk-scored auto-approval built on cultural groundwork [14]. — Code is abundant, Confidence is Scarce: What 1K Devs Say about Coding with Agents (SF); How To Kill the Code Review (SF); High-Signal AI Code Review That Adapts to Your Codebase at Scale (NYC); Teaching Engineers, Trusting AI: How Education Enabled Autonomous Code Review (LDN)
- **Measuring real impact and adoption**: Token-scale data on where developers stall in the adoption ladder [2], survey research showing most orgs can't measure AI's impact [4], and enterprise rollout with productivity measurement at scale [11]. — What 25 Trillion Tokens Reveal About How Developers Actually Adopt AI Agents (BOS); Feeling Faster Isn’t a Metric: Measuring AI’s Real Engineering Impact (SF); From Pilot to Impact: How AI Is Transforming Large‑Scale Engineering (LDN)
- **Building literacy and shared norms**: Deliberate training, dogfooding, and observability to build trust before expanding AI into high-stakes workflows [14], and the cultural/operational transformation behind enterprise-wide adoption [11]. — From Pilot to Impact: How AI Is Transforming Large‑Scale Engineering (LDN); Teaching Engineers, Trusting AI: How Education Enabled Autonomous Code Review (LDN)
- **Surveying the landscape**: Annual state-of-practice data on verification bottlenecks [3][7] and a high-altitude synthesis of the past year's shifts [9]. — Code is abundant, Confidence is Scarce: What 1K Devs Say about Coding with Agents (SF); Code is abundant, Confidence is Scarce: What 1K Devs Say about Coding with Agents (NYC); State of Play: AI Coding Assistants (LDN)

**Lenses**
- Staff: Concrete patterns for building context pipelines, multi-agent review systems, and evaluation harnesses that make AI output trustworthy in daily work [1][8][10][13].
- Architect: How to structure verification, context lifecycles, and trust models so AI-accelerated development doesn't erode system health and intent [5][6][10].
- Director: How to justify AI spend with real metrics, roll out adoption across thousands of engineers, and manage the cultural and governance risks of agent-driven development [4][11][14].

## 7. Agentic SDLC Harnesses  ·  10 sessions (BOS 3, SF 5, LDN 2)

Area: **AI-Assisted Engineering**

*Agents generate code faster than we can review it — how do we build the gates, harnesses and verification that make their output trustworthy?*

Every abstract here starts from the same premise: code generation is no longer the bottleneck, but review, governance and quality control haven't scaled to match ([3], [7], [10]). Agents fail differently from humans — they drift and confidently do the wrong thing rather than crash ([2]) — and they amplify whatever inconsistency already exists in the codebase ([5]). The talks collectively describe the emerging discipline of building 'harnesses': context pipelines, verification gates, observability and human checkpoints that bound agent autonomy. This matters now because organizations are under pressure to adopt AI-first workflows while the failure modes are still being discovered ([1], [6]).

Nearby: Scaling Agentic Engineering, Agent Control Planes, AI Code Review & Impact

**Sessions**
- Beyond the Model: Engineering the Agent Harness for Autonomous Software Delivery (SF)
- Make Quality Executable: Verification Gates for Agentic Engineering at Scale (BOS)
- Trust, but Verify: Delivering Quality with Agentic Workflows (SF)
- How Netflix Retrofitted Its SDLC for AI Coding Agents (SF)
- Observability: The Missing Control Plane for Agentic Engineering (SF)
- Beyond the Harness: Canvas for AI Agents (BOS)
- AI First, Quality Always: Agentic SDLC Adoption Case Study (BOS)
- You Steer, Agents Execute: Developer-Led Modernization with Agentic AI (SF)
- Beyond Observability: Implementing Runtime Guardrails for Production AI Agents (LDN)
- Learning to Trust your AI Agents (LDN)

**Approaches**
- **Process and governance harnesses**: Embed quality gates across the SDLC — planning, generation, review, CI ([3]); design feedforward controls, feedback loops and quality gates as a coherent system ([2]); structure adoption across org, team and individual layers with human checkpoints ([1], [4]). — AI First, Quality Always: Agentic SDLC Adoption Case Study (BOS); Beyond the Harness: Canvas for AI Agents (BOS); Make Quality Executable: Verification Gates for Agentic Engineering at Scale (BOS); Beyond the Model: Engineering the Agent Harness for Autonomous Software Delivery (SF)
- **Codebase and context as the agent's runtime**: Pick canonical patterns, seed every agent session with architecture decisions, and run pre-review and documentation agents so drift is caught before humans open the diff ([5]). — How Netflix Retrofitted Its SDLC for AI Coding Agents (SF)
- **Observability and runtime evidence**: Reconcile an as-designed specification against as-built production telemetry so agents act autonomously only when evidence supports it ([6]); feed agents function-level runtime telemetry as ground truth for root-cause work ([9]). — Observability: The Missing Control Plane for Agentic Engineering (SF); Beyond Observability: Implementing Runtime Guardrails for Production AI Agents (LDN)
- **Verification-first testing**: Deterministic simulation testing explores the system's state space to give fast, legible correctness feedback that steers both agents and humans ([7], [10]). — Trust, but Verify: Delivering Quality with Agentic Workflows (SF); Learning to Trust your AI Agents (LDN)

**Lenses**
- Staff: Concretely what a harness contains — task decomposition, subagents, MCP tool access, verification gates — and where you plug in ([3], [4]).
- Architect: Whether to centralize standards as executable context, retrofit canonical patterns into a brownfield codebase, or reconcile spec vs. telemetry — different structural bets on controlling drift ([3], [5], [6]).
- Director: Adoption is organizational change with metrics and incentives to get right, not a tool purchase; the cost/risk question is deciding what agents may decide without a human ([1], [6]).

## 8. AI Delivery Pipelines  ·  5 sessions (SF 2, LDN 3)

Area: **AI-Assisted Engineering**

*AI is generating more code than our delivery pipelines and human checkpoints can absorb, so velocity gains are evaporating into rework and burnout.*

Multiple abstracts describe the same pattern: AI-assisted development accelerates code generation while delivery processes built for a slower era become the bottleneck [2][4]. Teams see a 'Perception Gap' where developers feel faster but sprint velocity stays flat [4], and high deployment frequency can mask off-hours firefighting and instability [2]. The proposed responses range from incremental blueprints for 'software factories' [1] to fully autonomous, agent-driven delivery with automated guardrails and verification [2][4][5].

Nearby: AI Code Review & Impact, Agentic SDLC Harnesses, Scaling Agentic Engineering

**Sessions**
- The Fast, The Furious and The Fatigued (SF)
- Fix Nothing, Build Boldly: The Rise of Agentic Mobile Workflows (LDN)
- Move Fast, Don’t Break Trust: Shipping Constantly with Humans and Beyond (LDN)
- From Code to Runtime: Bringing Observability into the Flow (LDN)
- Drawing the Rest of the Owl: A Blueprint for Your Software Factory (SF)

**Approaches**
- **Incremental factory blueprint**: [1] describes a step-by-step blueprint for building a software factory—preparing the codebase, deciding what to build first, and shifting the team's output from code to the factory itself. — Drawing the Rest of the Owl: A Blueprint for Your Software Factory (SF)
- **Automated governance and progressive delivery**: [2] describes strategies for automated governance, deployment verification, and progressive rollouts to remove human bottlenecks from pipelines. — The Fast, The Furious and The Fatigued (SF)
- **Agentic closed-loop remediation**: [4] describes an 'Agentic Loop' where autonomous systems detect, triage, resolve, and release fixes with human-in-the-loop oversight. — Fix Nothing, Build Boldly: The Rise of Agentic Mobile Workflows (LDN)
- **Paved-road guardrails for humans and agents**: [5] describes automated guardrails across 3000+ microservices and a monorepo that keep both human and agent contributions on best practices, plus investments to make agent feedback loops fast and reliable. — Move Fast, Don’t Break Trust: Shipping Constantly with Humans and Beyond (LDN)
- **Observability in the developer workflow**: [3] describes embedding runtime telemetry and AI-powered root-cause analysis into the IDE via MCP so developers debug without leaving their workflow. — From Code to Runtime: Bringing Observability into the Flow (LDN)

**Lenses**
- Staff: How to keep debugging, verification, and release in flow when agents and AI assistants generate most of the code [3][4][5].
- Architect: Whether to structure delivery as incremental factory build-out, automated governance, or paved-road guardrails—and where the bottleneck moves when code becomes instantaneous [1][2][5].
- Director: The risk that AI acceleration is masking burnout and instability, and the organizational investment required for autonomous delivery [2][4][5].

## 9. Rethinking PR Workflows  ·  3 sessions (SF 2, NYC 1)

Area: **AI-Assisted Engineering**

*When AI writes most of the code, do our feature- and PR-centric workflows still capture what matters?*

These sessions question whether long-standing development practices still fit an AI-augmented world. [2] and [3] (same talk, two venues) argue that PRs were designed for human open-source collaboration and that AI-generated diffs lose the intent behind changes, proposing a 'semantic change graph' that records intent, acceptance criteria and agent sessions as the change happens. [1] frames the economics: software's value is current features plus the optionality of future change, and asks what augmented development would look like if teams deliberately balanced both instead of tracking features alone. Together they matter now because agent-driven development is forcing teams to re-examine what to measure and what process scaffolding to keep.

Nearby: AI Code Review & Impact, Verifying AI-Generated Code, AI Delivery Pipelines

**Sessions**
- Wait, You're Still Doing PRs? (SF)
- Wait, You're Still Doing PRs? (NYC)
- Features With Futures (SF)

**Approaches**
- **Capture intent structurally, not from diffs**: Record intent, acceptance criteria and agent sessions as a connected 'semantic change graph' during the change, enabling triage and graph-driven merge decisions rather than post-hoc diff summaries. — Wait, You're Still Doing PRs? (SF); Wait, You're Still Doing PRs? (NYC)
- **Reframe value as features plus optionality**: Treat future change as an explicit part of software value and design augmented development practices around balancing feature delivery with optionality. — Features With Futures (SF)

**Lenses**
- Staff: How day-to-day practices (PRs, feature tracking) need to change when agents write code, and what tooling captures intent alongside diffs [1][2][3].
- Architect: Whether to keep PR-based gates or adopt structured change graphs, weighed against the goal of preserving optionality in the codebase [1][2][3].
- Director: What to measure and invest in as augmented development scales — feature throughput vs. long-term changeability, and the cost of adopting new workflow tooling [1][2][3].

## 10. Scaling Agentic Engineering  ·  11 sessions (BOS 2, SF 5, NYC 3, LDN 1)

Area: **AI-Assisted Engineering**

*AI now writes most of the code — the hard part is building the platform, verification, and cost controls to trust and govern it at organizational scale.*

These sessions describe the shift from individual AI coding assistants to organization-wide agentic engineering platforms. The bottleneck has moved from generating code to verifying, reviewing, governing, and paying for it: [2] frames this as a 'Productivity Paradox' where shipping time stagnates despite more generated code, and [3] states the hard part is 'knowing which ones to trust.' Sessions describe the infrastructure being built — context layers [1], orchestration harnesses [6][9], verification pipelines [2][3][4], and cost/governance controls [7][8] — plus concrete operating models [5] and applications like continuous migration [11] and open-model factories [10]. This matters now because adoption is compounding fast: [7] describes 9.4x growth in weekly agent requests at Uber, and [3] describes thousands of agent-authored PRs per day.

Nearby: Agentic SDLC Harnesses, AI Code Review & Impact, Agent Control Planes

**Sessions**
- Lessons from Building a $100M Product in Six Weeks at OpenAI (SF)
- From One Agent to a Software Factory: Scaling AI Coding Agents Across Your Org (NYC)
- Generation Got Cheap, Trust Didn’t: Scaling Agentic Changes from Prompt to Prod at Roblox (SF)
- Running Software Factory Efficiently at Uber Scale: Holding Agent Spend Steady While Requests Grew 9X (SF)
- Prompt to Prod: Engineering an Autonomous SDLC at Scale (BOS)
- Into the Labyrinth: What Distributed Systems Have Taught Us About Guardrails (SF)
- With Great Tooling Comes Great Responsibilities (NYC)
- Rewriting All of Spotify's Code Base, All the Time (LDN)
- Context Engineering at LinkedIn: How We Built an Organizational Context Layer for AI Agents with MCP (BOS)
- Multi-Agent Coding with Omnigent (SF)
- The Software Factory: How a Swarm of Open Models Can Out-Code the Frontier (NYC)

**Approaches**
- **Organizational context and platform layers**: Build shared infrastructure so agents know the company: [1] describes an MCP-based two-layer system (meta-tools for discovering internal tools, plus executable 'skills' encoding institutional knowledge), and [9] describes a common orchestration layer with a model gateway, MCP servers, policy enforcement, and cloud sandboxes. — Context Engineering at LinkedIn: How We Built an Organizational Context Layer for AI Agents with MCP (BOS); From One Agent to a Software Factory: Scaling AI Coding Agents Across Your Org (NYC)
- **Encoded expert judgment and autonomous verification**: Replace human review bottlenecks with systems that encode senior-engineer judgment: [2] describes 'Exemplar Alignment' and agentic guardrails to maintain architectural integrity, [3] describes multi-agent review with exemplars plus a risk-aware autonomous merge system, and [4] argues decades of distributed-systems correctness techniques can be repurposed to keep agents on the rails. — Prompt to Prod: Engineering an Autonomous SDLC at Scale (BOS); Generation Got Cheap, Trust Didn’t: Scaling Agentic Changes from Prompt to Prod at Roblox (SF); Into the Labyrinth: What Distributed Systems Have Taught Us About Guardrails (SF)
- **Cost decomposition and model routing**: Treat agent spend as a measurable system: [7] describes splitting spend into six terms (users, sessions, turns, requests, tokens, price) with a lever for each and a benchmark built from 1,075 merged PRs to pick models per workload; [8] describes cost tracking, guardrails, and model-routing strategies (open-weight and proprietary) that reduced cost per interaction 3x; [5] separates 'tokenmaxxing' from token economics, spending inference only when verification shows it improves accepted production throughput. — Lessons from Building a $100M Product in Six Weeks at OpenAI (SF); Running Software Factory Efficiently at Uber Scale: Holding Agent Spend Steady While Requests Grew 9X (SF); With Great Tooling Comes Great Responsibilities (NYC)
- **Multi-agent orchestration harnesses**: Unify the sprawl of agent tools: [6] describes Omnigent as a single interface for running Claude Code, Codex, and Cursor side by side with shared live sessions, and [9] extends this to 'software factories' where role-based agent teams take work from a shared board and involve engineers only for decisions that are theirs. — Multi-Agent Coding with Omnigent (SF); From One Agent to a Software Factory: Scaling AI Coding Agents Across Your Org (NYC)
- **Open-model swarms and parallel verification**: Challenge frontier-model dependence: [10] describes exploiting coding's parallelism and test-verifiability to run many open-model candidates in parallel and keep only passing ones, grounded in two case studies. — The Software Factory: How a Swarm of Open Models Can Out-Code the Frontier (NYC)
- **Agentic maintenance and migration**: Aim agents at existing code rather than new code: [11] describes an Agentic Migrator at Spotify with over 3,000 merged PRs performing repeatable code migrations across thousands of repositories. — Rewriting All of Spotify's Code Base, All the Time (LDN)

**Lenses**
- Staff: This is your build problem: context layers [1], orchestration harnesses [6][9], verification pipelines [2][3], and cost instrumentation [7] are new platform components you'll design and operate.
- Architect: The core tradeoffs are where to encode judgment (exemplars and guardrails [2][3] vs. correctness tooling [4]), how much merge autonomy to grant at which risk levels [3], and whether to standardize on one platform layer [1][9] or a swarm of open models [10].
- Director: Adoption is outpacing control: you need governance, spend visibility, and ROI clarity [7][8], a plan for the human review bottleneck [9], and a decision on whether agent capacity replaces or reshapes your team structure [2][9].

## 11. Verifying AI-Generated Code  ·  4 sessions (SF 2, NYC 2)

Area: **AI-Assisted Engineering**

*When agents write most of your changes, human code review breaks down and you need a new trust model before you can ship.*

Coding agents have made code cheap to produce, so teams are shipping far more changes than human-speed review was designed for ([1], [2]). The bottleneck has shifted from authoring to verification, and reviewers are handed artifacts built for writing code, not checking it ([2]). The sessions describe how to build automated 'software factories' with layered verification ([1], [4]) and how to evaluate whether such a factory can be trusted with production work ([3]). This matters now because the rational default — skim the diff and ship on vibes — is exactly how regressions reach customers ([2]).

Nearby: Agentic SDLC Harnesses, Scaling Agentic Engineering, AI Delivery Pipelines

**Sessions**
- Building a Safe Software Factory (SF)
- Running Evals on Factories: How to Trust your Software Factory (NYC)
- A Software Factory Build Report: What Worked, What Broke, What I'd Do Again (NYC)
- You Can't Read the Code Anymore - Verifying Software in the Age of AI (SF)

**Approaches**
- **Layered verification inside the factory**: [1] describes layers of verification across the system; [4] describes deterministic gates and versioned review lenses, with maturity earned layer by layer rather than trusted in one shot. — Building a Safe Software Factory (SF); A Software Factory Build Report: What Worked, What Broke, What I'd Do Again (NYC)
- **Behavior-level review artifacts**: [2] describes having the agent generate and maintain runnable tests for every externally visible behavior, so reviewers approve behaviors in plain English instead of reading diffs. — You Can't Read the Code Anymore - Verifying Software in the Age of AI (SF)
- **Empirical evaluation of the whole factory**: [3] describes replaying historical tickets in an 'eval internet' of stateful services and measuring correctness, side effects, human intervention, review effort and cost across repeated runs. — Running Evals on Factories: How to Trust your Software Factory (NYC)

**Lenses**
- Staff: Verification becomes a systems-design problem: building runnable behavior specs, deterministic gates and eval harnesses instead of reviewing diffs ([1],[2],[3],[4]).
- Architect: Choosing where trust boundaries live — which stages are autonomous, which need human gates, and how to structure verification layers across the pipeline ([1],[3],[4]).
- Director: Adoption hinges on measurable trust: cost, review effort and reliability metrics decide whether the factory gets production work, and developer roles shift toward architecting changes ([3],[4]).

## 12. AI-Era Engineering Organizations  ·  12 sessions (BOS 2, SF 5, NYC 2, LDN 3)

Area: **Engineering Organizations & Leadership**

*AI is changing how engineering orgs adopt tools, grow talent, structure teams, and hire — and most existing org practices no longer fit.*

AI coding tools are spreading faster than the organizational capabilities needed to make them effective, so leaders see high adoption without clear productivity or delivery gains [1][2]. At the same time, AI disrupts the talent pipeline: juniors ship like mids but can't debug like them, career ladders lose their rungs, and hiring signals are distorted [3][11][12]. Code volume outpaces human review capacity, forcing a rethink of review, roles, and measurement [6]. The talks describe maturity models, training playbooks, org structures, and honest report-outs on what actually changes when AI is embedded in engineering workflows [1][8][9][10].

Nearby: Organizational AI Readiness, AI Code Review & Impact, Scaling Agentic Engineering

**Sessions**
- From Copilots to Orchestrators: A 12 Week Playbook for Training Engineering Teams Using AI (LDN)
- The Five Stages of AI Maturity in Engineering Organizations — Where and Why Teams Get Stuck (BOS)
- The Future of the Engineering Org (NYC)
- Reflections on the 2x Initiative at Honeycomb (NYC)
- Use AI to Multiply Your Team as a Staff Engineer (SF)
- Growing Engineers in the Era of Agentic Coding (SF)
- The Ladder Is Missing Rungs: Engineering Progression When AI Ate the Middle (LDN)
- Rethinking Your Engineering Hiring Process & Signals for the AI Era (LDN)
- From Hype to Habit: Conquering AI Adoption at Zoox (BOS)
- No More Small Systems, How AI May Bring Large System Problems to Everyone (SF)
- Product Engineering: When code costs nothing, what's next? (SF)
- Nobody Knows Everything (and That's OK): Building Alignment in Complex, Rapidly Changing Environments (SF)

**Approaches**
- **Adoption as organizational capability and behavior change**: [1] describes a five-stage maturity model arguing gains depend on capabilities built around tools, not the tools themselves; [2] describes treating adoption as a behavior-change problem with feedback loops and engineering leaders as the lever; [10] describes a structured 12-week training program using change-management models and leadership-facing metrics. — The Five Stages of AI Maturity in Engineering Organizations — Where and Why Teams Get Stuck (BOS); From Hype to Habit: Conquering AI Adoption at Zoox (BOS); From Copilots to Orchestrators: A 12 Week Playbook for Training Engineering Teams Using AI (LDN)
- **Reworking talent: growth, ladders, and hiring**: [3] describes adapting scoping, pairing, and feedback loops for engineers learning through agents; [11] describes rebuilding progression frameworks when AI eliminates traditional learning rungs; [12] describes reframing hiring as a measurement problem with per-stage decisions on AI use. — Growing Engineers in the Era of Agentic Coding (SF); The Ladder Is Missing Rungs: Engineering Progression When AI Ate the Middle (LDN); Rethinking Your Engineering Hiring Process & Signals for the AI Era (LDN)
- **Restructuring work, roles, and the org itself**: [4] describes how AI-generated scale brings large-system problems to everyone; [6] describes the review bottleneck and the emerging 'product engineer' role; [7] describes staff-level leverage through shared skills, defaults, and migration systems; [8] describes emerging org structures, team shapes, and rituals from frontier companies. — No More Small Systems, How AI May Bring Large System Problems to Everyone (SF); Product Engineering: When code costs nothing, what's next? (SF); Use AI to Multiply Your Team as a Staff Engineer (SF); The Future of the Engineering Org (NYC)
- **Measure honestly, amplify what exists**: [9] describes an eighteen-month report-out arguing AI amplifies existing practices — autonomy, ownership, feedback loops — with careful calibration of throughput claims. — Reflections on the 2x Initiative at Honeycomb (NYC)

**Lenses**
- Staff: Staff engineers must find new leverage beyond personal output — encoding judgment into shared tools and defaults [7] and leading alignment across domains they aren't experts in [5].
- Architect: AI-generated code volume brings large-system problems — more stuff to manage — to every org [4], and review becomes the bottleneck that determines what architecture of verification you need [6].
- Director: Leaders must decide where to invest: training and change management [10][2], restructured ladders and hiring [11][12], or org redesign [8] — while being honest about what AI gains are real [9].

## 13. Organizational AI Readiness  ·  12 sessions (BOS 2, SF 3, NYC 2, LDN 5)

Area: **Engineering Organizations & Leadership**

*AI doesn't fix how your organization works — it amplifies it, and your cost, platform, and team structures decide whether that's a good thing.*

These sessions describe the organizational and economic consequences of adopting AI across the software delivery lifecycle. They argue that AI acts as an amplifier of existing team strengths and dysfunctions ([3], [6], [8]), that platform engineering must be rethought for AI-native and agentic consumption ([4], [5], [12]), and that AI cost behaves unlike cloud cost and needs engineering-first controls ([2], [7]). The theme matters now because adoption is near-universal while outcomes are highly variable, and leaders are being asked whether any of it moved the needle for the business ([4]).

Nearby: AI-Era Engineering Organizations, AI Code Review & Impact, Scaling Agentic Engineering

**Sessions**
- AI is an Amplifier: Scale High Performance, Not Dysfunction (LDN)
- Building in the AI-First World: Scale Brilliance, Not Bottlenecks (NYC)
- AI Amplifies Everything, Including Your Mess: Lessons from Delivering with AI at Global Scale (SF)
- Platform Engineering’s Second Act: From Vending Machine to Passport Control (SF)
- Team Topologies as the 'Infrastructure for Agency' with AI (LDN)
- You Can't Trust Your AI Bill. And Neither Can I. (BOS)
- Why Platform Teams Fail: From Developer Platforms to Agentic AI (SF)
- Blurring the Lines: Engineering & Data Teams in the Age of AI (LDN)
- Every AI Feature Has a Unit Cost: Tokenomics and FinOps Engineering at Scale (NYC)
- The Realities of Building an AI Native Fintech Startup (LDN)
- A Few Predicted Talks From QConAI 2030 (BOS)
- Ethical AI Is an Engineering Problem (LDN)

**Approaches**
- **Diagnose and invest in organizational capabilities**: Treat AI as an amplifier: use DORA's AI Capabilities Model and delivery-process redesign to diagnose maturity and fix dysfunctions before scaling AI ([6], [8]), with real delivery lessons from rebuilding the SDLC around AI ([3]). — AI Amplifies Everything, Including Your Mess: Lessons from Delivering with AI at Global Scale (SF); Building in the AI-First World: Scale Brilliance, Not Bottlenecks (NYC); AI is an Amplifier: Scale High Performance, Not Dysfunction (LDN)
- **Re-architect platforms for AI-native and agentic consumption**: Move from 'vending machine' infrastructure to capability APIs, lifecycle contracts, and scoped agent access ([4]); own adoption rather than assuming it ([5]); and apply Team Topologies principles as guardrails for AI agency ([12]). — Platform Engineering’s Second Act: From Vending Machine to Passport Control (SF); Why Platform Teams Fail: From Developer Platforms to Agentic AI (SF); Team Topologies as the 'Infrastructure for Agency' with AI (LDN)
- **Engineering-first AI cost management**: Treat AI cost as a product-quality attribute: cost-aware gateways, attribution from invoice line to code commit, model routing by margin, and circuit breakers for agents ([2], [7]). — You Can't Trust Your AI Bill. And Neither Can I. (BOS); Every AI Feature Has a Unit Cost: Tokenomics and FinOps Engineering at Scale (NYC)
- **Dissolve engineering/data boundaries**: Shared ownership of data quality, data contracts, and observability applied to data as AI collapses the engineering/data split ([9]). — Blurring the Lines: Engineering & Data Teams in the Age of AI (LDN)

**Lenses**
- Staff: This is about what you'll actually build and operate: cost-aware gateways, agent circuit breakers, data contracts, and lifecycle contracts between infrastructure and autonomous agents ([2], [4], [7], [9]).
- Architect: The structural tradeoffs are where agents get scoped access vs. all-or-nothing keys, how platforms expose capability APIs, and how cost and data quality become first-class architectural attributes ([2], [4], [7], [9]).
- Director: Adoption, budget, and org design: diagnosing which dysfunctions AI will worsen, whether platforms get used or bypassed, and whether AI spend is explainable before it eats the P&L ([2], [5], [6], [8]).

## 14. Staff+ Influence & Strategy  ·  10 sessions (SF 3, LDN 7)

Area: **Engineering Organizations & Leadership**

*How staff+ engineers and leaders get things done through people, strategy and culture, not just code.*

This group is about the non-technical half of senior engineering roles: aligning organisations behind technical strategy, building trust and ownership, onboarding into context fast, and treating the organisation itself as a system to debug. The pressure is intensifying because AI-generated code is raising complexity and debt faster than ever ([4], [5]) and is destabilising the traditional dev team composition itself ([9]). Several sessions argue that execution failures are usually human, not technical ([1], [3], [8], [10]).

Nearby: AI-Era Engineering Organizations, Organizational AI Readiness, AI Code Review & Impact

**Sessions**
- The Socio-Technical Staff+ Engineer: Architecture, Culture and Organisational Change (LDN)
- Orienting, Understanding, Playing, Thriving: Debugging your Organisation (LDN)
- Scaling Tech by Aligning Humans (SF)
- The Influence Toolkit (LDN)
- The Reinvention of the Dev Team (LDN)
- The Hidden Power of Boring Problems (LDN)
- All Tech Debt is NOT Created Equal (LDN)
- Learning What’s Already There: A Breadth-Based Approach To Onboarding (SF)
- The Execution Muscle: Why Great Teams Are Built, Not Hired (SF)
- Complexity and Creativity in Software Engineering (LDN)

**Approaches**
- **Deliberate trust and ownership habits**: [1] describes training execution as a muscle via trust-building, shifting ownership, and daily feedback habits. — The Execution Muscle: Why Great Teams Are Built, Not Hired (SF)
- **Shared technical strategy and north stars**: [3] describes company-wide north stars, strategy bets, tiger teams and 'rings of support' to align a whole company. — Scaling Tech by Aligning Humans (SF)
- **Hands-on context building**: [2] describes a breadth-based onboarding method of embedding with scattered teams and shipping changes to production in 2-3 weeks. — Learning What’s Already There: A Breadth-Based Approach To Onboarding (SF)
- **Sociotechnical systems thinking**: [8] and [10] describe toolkits for 'debugging' organisations and treating architecture, culture and org structure as one system. — Orienting, Understanding, Playing, Thriving: Debugging your Organisation (LDN); The Socio-Technical Staff+ Engineer: Architecture, Culture and Organisational Change (LDN)
- **Influence and business-case craft**: [7] describes an influence toolkit from a large re-architecture; [4] describes building business cases for tech debt; [5] describes creativity as a means for senior ICs to retain agency. — All Tech Debt is NOT Created Equal (LDN); Complexity and Creativity in Software Engineering (LDN); The Influence Toolkit (LDN)

**Lenses**
- Staff: This is the craft of operating at staff+: influencing without authority ([1], [7]), onboarding into context fast ([2]), and keeping agency as AI scales complexity ([5]).
- Architect: Architecture decisions are organisational decisions — [3] and [10] argue local optimisation happens without shared strategy, and [4] frames debt prioritisation as a business case, not an engineering purity contest.
- Director: These talks are about execution capacity: trust and ownership habits ([1]), aligning teams behind one north star ([3]), and rethinking team composition and cost structure as AI changes developer output ([9]).

## 15. Agent Control Planes  ·  14 sessions (BOS 3, SF 3, NYC 7, LDN 1)

Area: **Agent Trust & Security**

*How do we run agents that touch real systems and real customers without losing determinism, auditability, or organizational control?*

Across these sessions, the recurring problem is that agents are easy to demo and hard to operate: reliability, governance, and evaluation have to be engineered around a probabilistic core ([1], [3], [7]). Several talks describe platform-level answers — control planes, registries, guardrails, runtime policy enforcement — rather than per-team hacks ([1], [9], [10], [12], [14]). Others tackle the supporting disciplines: context management ([4]), testing at scale ([6]), and organizational operating models ([5], [11], [13]). This matters now because teams are moving from single agents to fleets of governed, parallel, business-critical agent workloads ([10], [13], [14]).

Nearby: Agent Reliability Operations, Agentic SDLC Harnesses, Agent-Native Platform Design

**Sessions**
- The Agent Harness: Control Planes, Invariants, and Approval Boundaries for Production AI Agents (BOS)
- The Trust Lifecycle for Safe, Secure and Reliable AI Agents (BOS)
- Be Your Toughest Customer: Shipping Collaborative Agents Twice, to Our Own Org and to Lawyers (NYC)
- Maximising an Agentic AI Ecosystem: Trust, Control and Scale (LDN)
- Don't Build Agents, Summon Them: Capabilities and Primitives of the New Agent Platform (NYC)
- From Intent to Enforcement: Open-Source Evaluation and Governance for AI Agents (NYC)
- Building an AgentOps Stack for Financial Services (NYC)
- Panel: Stop Babysitting Your Agents - Running AI Workflows in Parallel (NYC)
- Agent Evals Your Whole Org Can Write and Keep Running (NYC)
- Simulating the Universe, 100 Times Over: Engineering Highly- Concurrent Agent Testing (SF)
- Decision Models in Agentic Architectures: From Production to Agent Skills (BOS)
- How AI Reshapes Organizations: Lessons from Enterprise Adoption (NYC)
- Builder-Driven Development: Rebuilding the Organization Around the Builder (SF)
- Avoiding Prompt Debt & Other Context Failures (SF)

**Approaches**
- **Harness and control-plane engineering**: Treat the scaffolding around the model as the product: control planes owning sessions and state, single-writer execution, approval boundaries, and durable runs ([1], [8]). Rules that must hold are enforced outside the model in CI/CD and policy layers ([13], [12]). — The Agent Harness: Control Planes, Invariants, and Approval Boundaries for Production AI Agents (BOS); Be Your Toughest Customer: Shipping Collaborative Agents Twice, to Our Own Org and to Lawyers (NYC); Panel: Stop Babysitting Your Agents - Running AI Workflows in Parallel (NYC); From Intent to Enforcement: Open-Source Evaluation and Governance for AI Agents (NYC)
- **Continuous trust lifecycle: evals, guardrails, observability**: Frame trust as a lifecycle — pre-deployment testing, runtime guardrails, production observability feeding back into improvement ([3], [7]). Evaluation must distinguish capability from containment, use statistically meaningful metrics like pass^k rather than one green run, and survive model deprecations and engineer turnover ([7], [12]). — The Trust Lifecycle for Safe, Secure and Reliable AI Agents (BOS); Agent Evals Your Whole Org Can Write and Keep Running (NYC); From Intent to Enforcement: Open-Source Evaluation and Governance for AI Agents (NYC)
- **Enterprise agent platforms and registries**: Move from bespoke, hand-rolled agents to first-class, governed workloads on shared platforms with runtimes, gateways, registries, skills hubs, and memory primitives ([9], [10], [14]). Layered build orders matter: models interface first, then evals/guardrails, then registry, then governance ([9]). — Building an AgentOps Stack for Financial Services (NYC); Don't Build Agents, Summon Them: Capabilities and Primitives of the New Agent Platform (NYC); Maximising an Agentic AI Ecosystem: Trust, Control and Scale (LDN)
- **Hybrid deterministic/probabilistic architectures**: Split the work: agents handle unstructured, probabilistic interpretation, while decision models and rule engines handle decisions that must be deterministic, explainable, and individually testable ([2]). — Decision Models in Agentic Architectures: From Production to Agent Skills (BOS)
- **Organizational and delivery-model redesign**: Restructure teams and workflows around agents: builder-driven development with demos as prioritization ([5]), parallel unattended workflows with versioned context and human review as the new bottleneck ([13]), and staged enterprise adoption from individual use to software factories ([11]). — Builder-Driven Development: Rebuilding the Organization Around the Builder (SF); Panel: Stop Babysitting Your Agents - Running AI Workflows in Parallel (NYC); How AI Reshapes Organizations: Lessons from Enterprise Adoption (NYC)

**Lenses**
- Staff: This is the new systems engineering: state, concurrency, single-writer execution, context management, and test infrastructure for non-deterministic components ([1], [4], [6]).
- Architect: The key tradeoffs are where to draw the deterministic/probabilistic boundary ([2]), which controls live in context vs. in enforcement layers ([13], [12]), and whether to build shared platforms vs. per-team harnesses ([10], [8]).
- Director: Adoption is as much organizational as technical: decision rights, eval toil that must outlive its authors, governance for auditors and risk committees, and review capacity as the new delivery bottleneck ([5], [7], [9], [13]).

## 16. Agent-Native Platform Design  ·  11 sessions (BOS 3, SF 6, LDN 2)

Area: **Agent Trust & Security**

*Agents are becoming your API consumers, your coders, and your runtime — and your current platforms, contracts, and governance weren't designed for them.*

Across these talks, the shift is from AI as a feature to agents as first-class users of software systems: they call APIs, write code, operate UIs, and generate behavior at runtime. The recurring problem is that infrastructure built for human developers — docs, schemas, IDEs, governance processes — quietly fails when the consumer is probabilistic and autonomous. Several sessions describe replacing prompt-level fixes with architectural layers: harnesses, connector APIs, deterministic artifacts, and codified protocols. This matters now because organizations are scaling agent usage past prototypes, where reliability, cost, and governance risks compound.

Nearby: Agent Control Planes, Agent Reliability Operations, Scaling Agentic Engineering

**Sessions**
- Everything I Knew About Developer Experience Is Wrong for Agents (SF)
- APIs for Agents: Rethinking API Programs in the MCP Era (LDN)
- No New Backend: The API Layer Behind 800+ Agent-Built Apps at Duolingo (SF)
- The Schema Was Never Enough: The World in Protocols (SF)
- The Harness Is the New Operating System (SF)
- Legacy vs. AI-Native Is the Wrong Question: Architecting the Modern Platform (SF)
- RIIIR: Rewrite It In *Idiomatic* Rust (with AI) (BOS)
- From Prompt Hacking to Architectural Determinism: Engineering Reliable GenAI Systems (BOS)
- Vibecoding your Own Multi-Agent Workstation (BOS)
- Next level SAP experiences with Agentic Systems Engineering (SF)
- Computer Use Agents: The Frontier of Vision-Based Automation (LDN)

**Approaches**
- **Architectural layers around the model**: [1] describes codifying validated reasoning into deterministic artifacts and a skill store; [4] describes the harness as an OS-like layer providing tasks, state, permissions, and feedback loops; [9] describes agent harnesses as executors of protocols with LLM-supplied judgement. — From Prompt Hacking to Architectural Determinism: Engineering Reliable GenAI Systems (BOS); The Harness Is the New Operating System (SF); The Schema Was Never Enough: The World in Protocols (SF)
- **Agent-first API and contract design**: [5] describes a framework for measuring API usability for agents; [8] describes connector APIs designed with the agent as primary reader; [10] describes evolving API programs and governance for MCP-era agent consumers. — Everything I Knew About Developer Experience Is Wrong for Agents (SF); No New Backend: The API Layer Behind 800+ Agent-Built Apps at Duolingo (SF); APIs for Agents: Rethinking API Programs in the MCP Era (LDN)
- **Agent-augmented developer tooling**: [2] describes Symposium and ACP for making agents idiomatic Rust developers; [3] describes vibecoding a personalized multi-agent workstation. — RIIIR: Rewrite It In *Idiomatic* Rust (with AI) (BOS); Vibecoding your Own Multi-Agent Workstation (BOS)
- **Governed integration with enterprise systems**: [6] describes evaluation frameworks for combining deterministic platforms with probabilistic AI; [7] describes governed agentic access to SAP via OutSystems; [11] describes vision-based computer-use agents as an alternative to APIs. — Legacy vs. AI-Native Is the Wrong Question: Architecting the Modern Platform (SF); Next level SAP experiences with Agentic Systems Engineering (SF); Computer Use Agents: The Frontier of Vision-Based Automation (LDN)

**Lenses**
- Staff: Concretely changes what you build: connector contracts, harnesses, skill stores, and error designs that let an agent recover on the next try [4,5,8].
- Architect: Forces explicit decisions about where determinism vs. probabilistic judgement lives, and whether your API surface is designed for agents or merely tolerated by them [1,6,9,10].
- Director: Frames the investment case: platform foundations (connector layers, governance-as-code, skill libraries) determine whether agent adoption scales reliably or becomes the next generation of technical debt [6,8,10].

## 17. Securing Agentic AI  ·  8 sessions (BOS 3, SF 2, NYC 2, LDN 1)

Area: **Agent Trust & Security**

*Your agents hold legitimate credentials and can act faster than your controls were designed for — how do you authorize, contain and audit them?*

Tool-calling agents are effectively new insiders: they act with real privileges, at machine speed, often on behalf of users, and traditional identity and perimeter models don't fit them [2][3][6]. The talks here converge on the same diagnosis — securing prompts is a design flaw, and enforcement must move to the execution, tool, API and network layers [2][3][7]. They cover identity and delegated authority for non-human principals [4][6][8], data-leak prevention into AI context windows [1], and audit-ready observability for regulated environments [3]. This matters now because agents are already writing code and touching production data, while standards for agent authorization are still being formed [5][8].

Nearby: Agent Control Planes, Agent-Native Platform Design, Agent Reliability Operations

**Sessions**
- Zero Trust Agent Systems that Pass Audits and Still Ship (BOS)
- Zero Trust for AI Agents: Moving Security into the Network (NYC)
- Agentic Trust: Securing AI Agents in Production (SF)
- Your Newest Employee Has Sudo Access: Blueprints to Stop AI Insider Threats (BOS)
- Architecting Security into the Agentic SDLC (SF)
- Your Agent Sandbox Doesn't Know My Authz Model: A Standard-Shaped Hole (LDN)
- When Software Becomes a User: Identity and Authorization for Agents in Production (NYC)
- Leverage AI to Protect Your Data Assets... from AI (BOS)

**Approaches**
- **Enforce at the tool/execution layer, not the prompt**: Policy-enforced boundaries at tool and API integration layers, least privilege at the tool layer, and moving identity, credentials and policy into the network via agentic gateways rather than checking tools in the prompt loop [2][3][7]; intent-based scoping and secure orchestration [4]. — Your Newest Employee Has Sudo Access: Blueprints to Stop AI Insider Threats (BOS); Zero Trust Agent Systems that Pass Audits and Still Ship (BOS); Agentic Trust: Securing AI Agents in Production (SF); Zero Trust for AI Agents: Moving Security into the Network (NYC)
- **Rethink identity and delegated authority for agents**: Treating agents as first-class identities with scoped, delegable authority that narrows across subagent chains, audit trails through multi-hop calls, and new authorization primitives (granularity, attribution, leakage, cardinality) [3][6][8]. — Agentic Trust: Securing AI Agents in Production (SF); When Software Becomes a User: Identity and Authorization for Agents in Production (NYC); Your Agent Sandbox Doesn't Know My Authz Model: A Standard-Shaped Hole (LDN)
- **Protect data before it reaches the model**: Automated masking, deterministic ETLs and synthetic data stand-ins to stop PII entering AI context windows or over-permissioned pipelines [1]. — Leverage AI to Protect Your Data Assets... from AI (BOS)
- **Monitor and audit agent behavior**: Detecting compromised agents via logic paths, data-access patterns and tool-use frequencies, plus audit-ready observability to prove control effectiveness for SOC 2/ISO [2][3]. — Your Newest Employee Has Sudo Access: Blueprints to Stop AI Insider Threats (BOS); Zero Trust Agent Systems that Pass Audits and Still Ship (BOS)
- **Govern AI in the SDLC itself**: Governing the coding agents developers already use and orchestrating security agents, with build-vs-buy decisions and predictable token spend at scale [5]. — Architecting Security into the Agentic SDLC (SF)

**Lenses**
- Staff: Concrete patterns for where to put enforcement — tool layer, network gateways, sandboxes — and how to monitor agent behavior in production [2][3][7].
- Architect: Structural decisions with real tradeoffs: agent-as-user vs. agent-as-service, enforcement placement, and missing authorization primitives/standards you'll have to design around [6][7][8].
- Director: How to ship agent features without failing SOC 2/ISO audits, containing insider-threat and data-leak risk, and keeping token spend predictable as agent usage scales [1][3][5].

## 18. LLM Serving at Scale  ·  11 sessions (BOS 2, SF 4, NYC 4, LDN 1)

Area: **AI Infrastructure & Operations**

*AI workloads are breaking our serving assumptions — latency budgets, GPU economics, and stateless-request infrastructure all need rethinking.*

This group is about the infrastructure layer underneath production AI: making LLM inference fast and cheap, and hosting agent workloads whose shape (long-lived sessions, unpredictable traffic, millions of sandboxes) breaks conventional web serving. The talks span the full critical path — from KV cache and disaggregated prefill/decode, to voice pipelines with sub-500ms budgets, to sandbox density and fleet-scale self-remediation. It matters now because agentic development is simultaneously increasing load and increasing the velocity at which regressions appear, so the performance and capacity feedback loop has to keep up.

Nearby: Agent Platform Architecture, ML Inference Infrastructure, Agent Reliability Operations

**Sessions**
- Efficient GPU Agents: Infra for Autonomous LLM Perf Optimization (SF)
- Fixing the AI Infra Scale Problem by Stuffing 1M Sandboxes in a Single Server (LDN)
- Keeping ChatGPT Fast as AI Development Accelerates (BOS)
- From Speech Models to Voice Agents (NYC)
- When Your Users Are Agents: Lessons from a Distributed Postgres Platform (SF)
- Building Ultrafast LLM Inference at Scale: Disaggregated Inference across GPUs and Cerebras WSEs​ (SF)
- How to Build a Real-Time Voice Agent (SF)
- Session-Tenant Compute & Sandbox Density with AX & Substrate (NYC)
- Serving LLMs at Scale: The Hidden KV Cache Advantage (BOS)
- Building Pinterest’s VLM Serving Stack on NVIDIA Dynamo (NYC)
- Supercomputers and AI Agents for Self-Remediation at Azure High Performance Computing (NYC)

**Approaches**
- **Disaggregated, cache-aware inference**: Split prefill from decode onto hardware pools suited to each, route requests KV-cache-aware, and offload cache state (LMCache, multi-modal routers) to raise utilization and cut TTFT. — Serving LLMs at Scale: The Hidden KV Cache Advantage (BOS); Building Ultrafast LLM Inference at Scale: Disaggregated Inference across GPUs and Cerebras WSEs​ (SF); Building Pinterest’s VLM Serving Stack on NVIDIA Dynamo (NYC)
- **Session-tenant compute and sandbox density**: Treat the agent session — not the HTTP request — as the unit of compute: hibernate/snapshot idle sessions, use unikernels and MicroVMs for millisecond starts and extreme per-server density. — Session-Tenant Compute & Sandbox Density with AX & Substrate (NYC); Fixing the AI Infra Scale Problem by Stuffing 1M Sandboxes in a Single Server (LDN)
- **End-to-end latency engineering of the critical path**: Treat AI latency as a whole-system problem (client, networking, orchestration, tokenization, streaming), decompose the latency budget across multi-model pipelines, and benchmark components against end-to-end conversational quality. — Keeping ChatGPT Fast as AI Development Accelerates (BOS); How to Build a Real-Time Voice Agent (SF); From Speech Models to Voice Agents (NYC)
- **Autonomous agents operating the infrastructure**: Let agents run the perf-optimization and remediation loops — time-boxed GPU leases, traffic mirroring, canaries with rollback, closed action sets and graduated autonomy with human escalation. — Efficient GPU Agents: Infra for Autonomous LLM Perf Optimization (SF); Supercomputers and AI Agents for Self-Remediation at Azure High Performance Computing (NYC); Keeping ChatGPT Fast as AI Development Accelerates (BOS)
- **Guardrails for agentic workloads on shared infra**: Admission control, backpressure, quotas, and isolation to contain unpredictable agent traffic (retry storms, connection fan-out) before it becomes a fleet-wide failure. — When Your Users Are Agents: Lessons from a Distributed Postgres Platform (SF)

**Lenses**
- Staff: Concrete patterns for the AI serving stack — KV cache behavior, prefill/decode splits, latency budgets, and sandbox mechanics you'll actually tune.
- Architect: The unit of compute is shifting from request to session, forcing choices about disaggregation, hardware specialization, isolation primitives, and where state lives.
- Director: These talks are about GPU cost per token, compute density, and how much operational autonomy to delegate — the levers that determine whether AI features are economically viable.

## 19. Production Ops in AI Era  ·  8 sessions (SF 4, NYC 1, LDN 3)

Area: **AI Infrastructure & Operations**

*AI is changing how software gets built and shipped faster than our incident response, observability, and production guardrails can adapt.*

These sessions describe how the operational side of engineering — deploying, observing, diagnosing, and learning from failures — is being strained by AI-accelerated change. Several describe how non-deterministic components, agents with permissions, and rapidly shifting system behavior make traditional incident analysis and resilience practices harder to apply ([1], [2], [4]). Others describe using AI itself as an operational tool: agents querying production telemetry, assisting incident response, or acting as a first responder ([3], [6], [7]). The group matters now because the bottleneck is described as shifting from writing code to operating it safely ([4]), while the systems being operated no longer sit still long enough to be understood ([2]).

Nearby: Agent Reliability Operations, Organizational AI Readiness, Scaling Agentic Engineering

**Sessions**
- When Everyone Can Code, Who Owns Production? (SF)
- Are We All on the Same Page? Let’s Fix That - With AI Assistance (LDN)
- It's Never the Thing That Broke: Learning From Incidents at (AI) Speed (SF)
- The More Configuration Changes, The More It Stays The Same (NYC)
- Can Claude Fix Itself? Using LLMs for Incident Response (LDN)
- Adapt or Drift: Resilience Engineering When AI Moves the Operating Point (SF)
- Ontology‐Driven Observability: Building the E2E Knowledge Graph at Netflix Scale (LDN)
- Making Production Legible to Agents: Lessons From Building an Observability MCP (SF)

**Approaches**
- **Adapt resilience and incident-learning practices**: [1] describes using Rasmussen's Dynamic Safety Model to detect organizational drift as AI accelerates change; [2] describes extending Learning From Incidents practice to systems that change before investigations conclude. — Adapt or Drift: Resilience Engineering When AI Moves the Operating Point (SF); It's Never the Thing That Broke: Learning From Incidents at (AI) Speed (SF)
- **Make production legible to humans and agents**: [3] describes building an observability MCP server so agents can test hypotheses against real telemetry; [8] describes an end-to-end knowledge graph with a unified ontology to correlate user experience with system performance. — Making Production Legible to Agents: Lessons From Building an Observability MCP (SF); Ontology‐Driven Observability: Building the E2E Knowledge Graph at Netflix Scale (LDN)
- **AI as incident-response teammate**: [6] describes AI reducing cognitive load during paging by correlating signals and surfacing remediations; [7] describes a candid evaluation of throwing an LLM at production incidents. — Are We All on the Same Page? Let’s Fix That - With AI Assistance (LDN); Can Claude Fix Itself? Using LLMs for Incident Response (LDN)
- **Platform guardrails as the safety default**: [4] describes assigning production responsibilities across platform and application layers with deployment policies and rollback conditions; [5] describes rebuilding configuration infrastructure with policy-compliant rollouts, approvals, and audit trails to support agentic workflows. — When Everyone Can Code, Who Owns Production? (SF); The More Configuration Changes, The More It Stays The Same (NYC)

**Lenses**
- Staff: This is about the day-to-day reality of operating systems where agents, prompts, and models are deployable artifacts and incidents may be investigated by AI before a human understands them ([1], [2], [3], [7]).
- Architect: The tradeoffs are where non-determinism belongs in the control plane, how to design ontologies and MCP interfaces that stay legible, and how to split production responsibilities between platform and application ([1], [3], [4], [8]).
- Director: The concerns are cost and capacity discipline as token usage becomes capacity planning, ownership and staffing of production as AI-generated change volume grows, and the risk of silent drift while appearing to operate normally ([1], [4]).

## 20. Kubernetes at AI Scale  ·  5 sessions (SF 1, NYC 1, LDN 3)

Area: **AI Infrastructure & Operations**

*How do we run and secure massive Kubernetes fleets — now hosting GPUs and AI agents — without exposing raw complexity to developers?*

Several teams describe operating very large Kubernetes-based compute platforms (500k+ nodes, 5M+ pods, millions of GPU containers) and the layers, tooling and guardrails needed to make them usable and safe [1][2][3][5]. The pressure is new: AI workloads bring extreme networking demands and a threat landscape traditional cloud native security wasn't designed for [3][5]. The common thread is curating what developers and agents can do, rather than handing over raw infrastructure [1][2].

Nearby: LLM Serving at Scale, ML Inference Infrastructure, Enterprise AI Platforms

**Sessions**
- Inside LinkedIn's Kubernetes Ops Agent: Skills, Tools, and Guardrails (NYC)
- How LinkedIn Runs Compute: Self-Managed Kubernetes on 500,000+ Bare-Metal Servers (SF)
- Exploding GPUs (LDN)
- Accelerating Container Networking: Fun with Fastpathing (LDN)
- Enchant Your AI and APIs with eBPF Magic 🪄 (LDN)

**Approaches**
- **Platform layering**: Layered platform abstraction: extend Kubernetes with curated APIs and contracts so developers never touch raw Kubernetes, enabling gradual fleet-wide migrations without app changes [1]. — How LinkedIn Runs Compute: Self-Managed Kubernetes on 500,000+ Bare-Metal Servers (SF)
- **AI-assisted ops**: Agent-friendly operations: make every operational CLI agent-consumable and decompose platform knowledge into composable skills with server-side guardrails and human approval [2]. — Inside LinkedIn's Kubernetes Ops Agent: Skills, Tools, and Guardrails (NYC)
- **Kernel networking**: Bespoke kernel-level networking: stack Linux drivers (bridges, VLAN/VXLAN, MACVLAN/IPVLAN) while preserving hardware offloads and RDMA fastpathing for GPU interconnects [3]. — Accelerating Container Networking: Fun with Fastpathing (LDN)
- **Governance mapping**: Security and governance mapping: treat AI on Kubernetes as Kubernetes security with new crown jewels, mapping controls via the FINOS AI Readiness Governance Framework [5]. — Exploding GPUs (LDN)

**Lenses**
- Staff: Concrete patterns for extending Kubernetes, building agent-consumable ops tooling, and stacking kernel networking drivers under real load [1][2][3].
- Architect: Tradeoffs around what to expose vs. extend vs. leave out of Kubernetes, and where contracts between platform layers pay off [1][2].
- Director: How to keep 110k deploys/week safe and debuggable with thousands of developers, and where AI agents reduce operational toil without adding risk [1][2][5].

## 21. ML Inference Infrastructure  ·  6 sessions (BOS 1, SF 2, NYC 1, LDN 2)

Area: **AI Infrastructure & Operations**

*AI workloads are outgrowing the platforms, hardware, and org structures we built for human-speed traffic — and the bill is coming due.*

These sessions describe the infrastructure layer beneath AI/ML: serving platforms that must handle millions of predictions per second across wildly different latency regimes ([2],[4],[5]), the application and data infrastructure that agentic workloads stress ([3]), and hardware/supply-chain economics that determine what scaling even costs ([1],[6]). The problem is timely because AI adoption is mandatory while budgets are scarce, production costs overrun pilots ([3]), and inference — not training — is where most systems actually live. Several talks describe multi-year platform journeys, so the lessons are about architecture and organization, not model quality.

Nearby: LLM Serving at Scale, Enterprise AI Platforms, Organizational AI Readiness

**Sessions**
- One Infrastructure, Every Model: How Netflix Scales ML & GenAI (NYC)
- Failing in Layers: Lessons from Rebuilding Netflix's ML Serving Platform (SF)
- Why Optimized Application Infrastructure (not just GPUs and LLMs) Can Scale Your AI Investments (SF)
- Behind Booking.com's AI Evolution: The Unpolished Story (LDN)
- From Fab To Token - The State Of The Market (BOS)
- Machine Learning at the Edge of Scale and Speed: Nanosecond Inference at the CERN Large Hadron Collider (LDN)

**Approaches**
- **Consolidated internal ML serving platforms**: Build one shared inference platform supporting sync and async modes, many latency regimes, and multi-tenancy, so teams stop rebuilding bespoke serving infrastructure ([2],[4]); evolve it incrementally over years from ad-hoc scripts ([5]). — Failing in Layers: Lessons from Rebuilding Netflix's ML Serving Platform (SF); One Infrastructure, Every Model: How Netflix Scales ML & GenAI (NYC); Behind Booking.com's AI Evolution: The Unpolished Story (LDN)
- **Optimize the existing application/runtime layer**: Absorb AI-driven traffic growth in the Java/data infrastructure you already run — faster runtime, patching, and lower cloud spend — without re-architecture ([3]). — Why Optimized Application Infrastructure (not just GPUs and LLMs) Can Scale Your AI Investments (SF)
- **Hardware-aware extreme-scale inference**: Co-design models and hardware (quantization, sparsity, FPGA/ASIC tiers) to make real-time filtering feasible under hard physical limits ([6]). — Machine Learning at the Edge of Scale and Speed: Nanosecond Inference at the CERN Large Hadron Collider (LDN)
- **Buy vs. build on external GPU/cloud economics**: Choose between hyperscalers and specialized Neoclouds based on cost-performance benchmarks and supply-chain ground truth ([1]). — From Fab To Token - The State Of The Market (BOS)

**Lenses**
- Staff: Concrete patterns for serving models in production: admission control, concurrency limits, latency regimes, and debugging inference failures at scale ([2],[4],[6]).
- Architect: Trade-offs between platform consolidation and local optimization, multi-tenancy costs, and where to draw the line between business logic and model logic ([2],[3],[4]).
- Director: AI infrastructure is a budget and org problem: cost overruns, Neocloud vs. hyperscaler economics, and how team structure shapes platform outcomes ([1],[2],[3]).

## 22. Architecture Under Hypergrowth  ·  14 sessions (SF 6, LDN 8)

Area: **Architecture at Scale**

*Your architecture that worked at one product, one market, and predictable traffic is now the constraint on the business — how do you evolve it without stopping the company?*

These sessions describe what happens when business growth — new products, new countries, new traffic patterns, new kinds of customers — outpaces the architectural assumptions a system was built on ([5], [7], [12]). They cover the resulting work: re-drawing domain and service boundaries ([5], [8], [11]), migrating and consolidating infrastructure ([3], [4]), designing APIs that stay correct and fast under pressure ([2], [9], [10]), and treating platforms and even multicloud as products with golden paths and guardrails ([4], [12], [13], [14]). The reason this matters now is that several describe this shift happening under regulatory, latency, and cost constraints that don't allow maintenance windows or clean redesigns ([2], [3], [7]).

Nearby: Resilience Under Load, ML Inference Infrastructure, Organizational AI Readiness

**Sessions**
- One-to-Many Products, One-to-Many Countries: Scaling Nubank to 127 Million Customers (LDN)
- Architecting Nubank's Global Financial Infrastructure (SF)
- Scaling the Unknown: How monday.com Built Performance Guardrails for AI and Custom Apps (LDN)
- From DVDs to Global Streaming: How Netflix’s Commerce Architecture Actually Evolved (LDN)
- Game Time: How to (Unsuccessfully) 10x in a Week & (Successfully) 10x in a Year (SF)
- Stop Fighting the Remodel: API Design for Models That Outgrew Their Boundaries (SF)
- Building a Migration Platform: Moving 100+ Netflix RDBMS Workloads to Aurora PostgreSQL (SF)
- Evolving Wise Architecture to Power a Global Account (LDN)
- Modernising Retail at Scale: Architecting a Cloud‑to‑Edge Platform for a Global Enterprise (LDN)
- Managing Asynchronous APIs at Scale (LDN)
- Transitioning From a Startup to a Mature Platform (SF)
- From Fan-Out to Fast: Sub-100ms API Design in Distributed Systems (LDN)
- APIs That Can't Afford to Be Wrong: Lessons from Moving Money (SF)
- Your Multicloud Strategy Is a Product Problem - Treat It Like One (LDN)

**Approaches**
- **Incremental evolution over clean redesign**: Evolving architecture through pragmatic, in-flight changes while the business keeps running, and recognizing when early assumptions break ([7], [11], [12]). — Transitioning From a Startup to a Mature Platform (SF); From DVDs to Global Streaming: How Netflix’s Commerce Architecture Actually Evolved (LDN); Modernising Retail at Scale: Architecting a Cloud‑to‑Edge Platform for a Global Enterprise (LDN); One-to-Many Products, One-to-Many Countries: Scaling Nubank to 127 Million Customers (LDN)
- **Platform-as-product with golden paths and escape hatches**: Turning migrations, deployment, and performance guardrails into reusable internal products that hide complexity without becoming blocking gates ([4], [12], [13], [14]). — Building a Migration Platform: Moving 100+ Netflix RDBMS Workloads to Aurora PostgreSQL (SF); One-to-Many Products, One-to-Many Countries: Scaling Nubank to 127 Million Customers (LDN); Scaling the Unknown: How monday.com Built Performance Guardrails for AI and Custom Apps (LDN); Your Multicloud Strategy Is a Product Problem - Treat It Like One (LDN)
- **Re-drawing domain and service boundaries**: When core entities and coupling break down — treating subsystems as products sold to internal clients, and remodeling domains when invariants invert ([5], [8], [11]). — Stop Fighting the Remodel: API Design for Models That Outgrew Their Boundaries (SF); Evolving Wise Architecture to Power a Global Account (LDN); Modernising Retail at Scale: Architecting a Cloud‑to‑Edge Platform for a Global Enterprise (LDN)
- **API and data correctness under hard constraints**: Idempotency, reconciliation, latency budgets, and schema governance for systems where being slow or wrong is expensive ([2], [3], [9], [10]). — APIs That Can't Afford to Be Wrong: Lessons from Moving Money (SF); Architecting Nubank's Global Financial Infrastructure (SF); From Fan-Out to Fast: Sub-100ms API Design in Distributed Systems (LDN); Managing Asynchronous APIs at Scale (LDN)
- **Organizational and mindset change alongside architecture**: Aligning people, metrics, and product-management discipline with the technical transition ([1], [6], [14]). — Game Time: How to (Unsuccessfully) 10x in a Week & (Successfully) 10x in a Year (SF); Transitioning From a Startup to a Mature Platform (SF); Your Multicloud Strategy Is a Product Problem - Treat It Like One (LDN)

**Lenses**
- Staff: Concrete patterns for the work you'll actually do: latency budgets, idempotency, migration tooling, and spotting coupling before it hardens ([2], [4], [8], [9]).
- Architect: How to decide when domain invariants have broken, when to remodel vs overload abstractions, and how to trade purity against speed while the business runs ([5], [7], [8]).
- Director: How to sequence high-risk infrastructure change across hundreds of stakeholders, fund platforms as products, and avoid turning platform teams into blocking approval gates ([4], [6], [12], [14]).

## 23. Resilience Under Load  ·  11 sessions (SF 5, LDN 6)

Area: **Architecture at Scale**

*How do we keep small failures from becoming outages while still shipping changes at speed?*

These sessions describe how organizations design, operate, and govern systems that must not fail — payments, broadcasting, ticketing, streaming. They cover the mechanics of failure containment (load shedding, cascading-failure mitigation, multi-cloud failover) alongside the organizational machinery (deployment risk controls, governance, resilience narratives) that determines whether resilience actually holds. The theme matters now because regulators, traffic spikes, and cloud concentration risk are pushing resilience from a best-effort practice to an explicit architectural and organizational requirement.

Nearby: Architecture Under Hypergrowth, Production Ops in AI Era, Rebuilding the Software Stack

**Sessions**
- Critical Path: Nine Reliability Patterns from Processing 350 Million Payments a Day (SF)
- The Freeze Paradox: Why Stopping Deployments Doesn't Stop Failures (SF)
- Understanding Progressive Collapse: How To Avoid A Cascading Failure (LDN)
- Shielding the Core: Architecting Resilience with Multi-Layer Defenses (LDN)
- Saturation: How Your Software Will Fail at Scale (SF)
- How To Run on Three Clouds at Once, and When Not To (LDN)
- How to Find Resilience Bugs in Systems that Don't Exist (LDN)
- Why Governance Matters: The Key to Reducing Risk Without Slowing Down (LDN)
- Keeping the Nation On-Air: How We Think About Resilience at the BBC (LDN)
- Legacy as Leverage: How Brownfield Work Builds Technical Judgment (SF)
- What Is Incident Severity, but a Lie Agreed Upon? (SF)

**Approaches**
- **Layered failure containment in architecture**: [1] describes nine patterns for a deliberately designed 'critical path' across faults, capacity, and change; [9] describes multi-layer shields (edge caching, admission control, rate limiting, Kubernetes policies) to survive traffic spikes; [10] describes three techniques to prevent progressive collapse; [4] explores saturation and preparing for overload. — Critical Path: Nine Reliability Patterns from Processing 350 Million Payments a Day (SF); Shielding the Core: Architecting Resilience with Multi-Layer Defenses (LDN); Understanding Progressive Collapse: How To Avoid A Cascading Failure (LDN); Saturation: How Your Software Will Fail at Scale (SF)
- **Resilience through redundancy and platform design**: [7] describes an active/active/active multi-cloud architecture built to survive a cloud provider failure; [8] describes the BBC's architecture for always-on, no-downtime services. — How To Run on Three Clouds at Once, and When Not To (LDN); Keeping the Nation On-Air: How We Think About Resilience at the BBC (LDN)
- **Risk-based change and governance**: [2] describes replacing blanket deployment freezes with service-aware risk controls and pipeline gates; [11] describes governance as automated policies and clear expectations that reduce risk without slowing teams. — The Freeze Paradox: Why Stopping Deployments Doesn't Stop Failures (SF); Why Governance Matters: The Key to Reducing Risk Without Slowing Down (LDN)
- **Formal verification of failure modes**: [6] describes using formal methods — abstract specifications and explicit properties — to find resilience bugs in distributed systems. — How to Find Resilience Bugs in Systems that Don't Exist (LDN)

**Lenses**
- Staff: Concrete patterns to implement — load shedding, staged rollouts, admission control, formal specifications — that keep local failures local ([1],[9],[10],[6]).
- Architect: Tradeoffs between redundancy cost, blast radius, and simplicity: centralized critical paths vs. multi-cloud active/active/active vs. layered shields ([1],[7],[9]).
- Director: Resilience is as much organizational as technical — deployment risk policy, governance, and regulator-driven resilience narratives shape team autonomy and cost ([2],[11],[7],[8]).

## 24. Observability at Scale  ·  5 sessions (SF 1, LDN 4)

Area: **Architecture at Scale**

*Where should telemetry live, who pays for it, and how do you get signal that actually finds the bottleneck?*

These sessions describe different layers of the observability problem: where the stack runs ([1], [5]), how to sample and instrument so you capture what matters ([2], [3]), and how deep down the stack you can see ([4]). The common thread is that observability is an architectural and cost decision, not just a tooling choice — SaaS vs self-hosted vs customer-hosted, full fidelity vs sampling, standard metrics vs hardware counters. As bills grow and systems get more distributed, leaders are being forced to treat telemetry as first-class infrastructure.

Nearby: Production Ops in AI Era, Rebuilding the Software Stack, Resilience Under Load

**Sessions**
- Wrangling Telemetry at Scale: A Guide to Self-Hosted Observability (LDN)
- Uncorking Queueing Bottlenecks with OpenTelemetry (LDN)
- How Eve Online Leverages Head Based Sampling to Observe "Fun" (LDN)
- Notes From 300 Installs Inside Someone Else's Cloud (SF)
- Understanding and Tuning System Performance with CPU Hardware Counters (LDN)

**Approaches**
- **Own the observability infrastructure yourself**: [5] describes running a self-hosted open source stack when SaaS bills and auditor questions bite; [1] describes the inverse-but-related model of running your data plane inside customers' VPCs, with all the deployment and debugging pain that entails. — Notes From 300 Installs Inside Someone Else's Cloud (SF); Wrangling Telemetry at Scale: A Guide to Self-Hosted Observability (LDN)
- **Sample smartly to keep cost down**: [2] describes a 100% head-based sampling ecosystem blending dynamic and deterministic techniques to observe a game universe 'without breaking the bank'. — How Eve Online Leverages Head Based Sampling to Observe "Fun" (LDN)
- **Trace-driven debugging of distributed flows**: [3] describes using OpenTelemetry distributed tracing to connect producers and consumers in queue-based systems and move from dashboards to trace-driven debugging. — Uncorking Queueing Bottlenecks with OpenTelemetry (LDN)
- **Go deeper than application metrics**: [4] describes using CPU hardware counters (cache hits, RAM accesses, instructions) as metrics and profiles, newly accessible on cloud infrastructure. — Understanding and Tuning System Performance with CPU Hardware Counters (LDN)

**Lenses**
- Staff: Concrete techniques for getting actionable signal — sampling strategies, OTel tracing of queues, hardware counters — that you can apply to your own debugging workflow ([2], [3], [4]).
- Architect: Where telemetry infrastructure lives (SaaS, self-hosted, customer VPC) shapes deployment, security and debugging constraints across the whole system ([1], [5]).
- Director: Observability is a cost and risk line item: SaaS bills, auditor questions, vendor roadblocks, and the staffing cost of running it yourself ([1], [5]).

## 25. Streamhouse & Real-Time Data  ·  16 sessions (SF 7, LDN 9)

Area: **Data Infrastructure**

*Your batch lake, your streaming pipeline, and your serving layer are three copies of the same truth — and AI workloads are making the latency gap between them untenable.*

These sessions describe a convergence in data infrastructure: collapsing the traditional separation between batch/ETL systems, low-latency streaming, and serving layers into unified platforms. The drivers described are AI agents and ML workloads that need fresh, consistent, queryable data at millisecond latencies ([4], [5], [12]), plus the operational cost of maintaining duplicated data and fractured truth across systems ([14]). Sessions describe both engine-level evolution ([1], [6], [11], [13], [15]) and architectural patterns for unification ([4], [7], [14], [8]). This matters now because, as [5] argues, agents consume data with an analyst's context needs at an application's latency — a position no existing stack was built for.

Nearby: LLM Serving at Scale, ML Inference Infrastructure, Agent Memory & Context

**Sessions**
- Building a StreamHouse: Turning Kafka Streams into a Millisecond Query Layer (SF)
- One Does Not Simply Add Synchronous Writes - Bridging Batch and Real Time with Apache Iceberg (SF)
- The Rise of the Streamhouse: Idea, Trade-Offs, and Evolution (LDN)
- Apache Spark: Structured Streaming Real-Time Mode (SF)
- Looking Under the Hood: Data Processing Systems Performance Tricks (and How to Apply Them to Your Code) (LDN)
- Chronon - Mixed-Workload Data Processing Framework (LDN)
- Iceberg V4: The Next Chapter in Table Formats (SF)
- Building an AI Ready Global Scale Data Platform (LDN)
- Not Just I/O: Using Async/Await for Computational Scheduling (LDN)
- From S3 to GPU in One Copy: Rethinking Data Loading for ML Training (LDN)
- Building a Data Platform with AI (SF)
- Vector Search on Columnar Storage (LDN)
- Multi-Cloud Distributed databases for Agentic AI (LDN)
- Breaking Down the Walls to Python & Big Data + AI Performance with Transpilation and LLMs (SF)
- The Context Gap: Why Correct Agents Fail (SF)
- Introducing Tansu.io -- Rethinking Kafka for Lean Operations (LDN)

**Approaches**
- **Table-centric unification (streamhouse / lakehouse as source of truth)**: Treat tables (Iceberg/Delta) as the primary primitive, model real-time as freshness tiers rather than separate systems ([14]), make the table format the source of truth for correctness ([7]), and write streams directly into open table formats ([10]). Iceberg V4 extends this toward AI workloads with vector and file types ([6]). — Building a StreamHouse: Turning Kafka Streams into a Millisecond Query Layer (SF); One Does Not Simply Add Synchronous Writes - Bridging Batch and Real Time with Apache Iceberg (SF); The Rise of the Streamhouse: Idea, Trade-Offs, and Evolution (LDN); Iceberg V4: The Next Chapter in Table Formats (SF); Introducing Tansu.io -- Rethinking Kafka for Lean Operations (LDN)
- **Extend proven engines to new latency/workload envelopes**: Rather than new systems, push existing ones: Spark Structured Streaming into millisecond territory ([1]), Chronon unifying batch and low-latency serving behind one API ([9]), vector search on columnar storage instead of specialized vector databases ([16]), and a columnar format enabling S3-to-GPU streaming for ML training ([15]). — Apache Spark: Structured Streaming Real-Time Mode (SF); Chronon - Mixed-Workload Data Processing Framework (LDN); Vector Search on Columnar Storage (LDN); From S3 to GPU in One Copy: Rethinking Data Loading for ML Training (LDN)
- **Purpose-built low-latency serving and query layers**: Design streaming computation and serving state together ([4]), or architect for shared/live/semantic context under one snapshot ([5]). Underneath, performance comes from engine internals: async/await-based cooperative scheduling ([13]) and CPU-level tricks like vectorized execution and late materialization ([11]). — Building a StreamHouse: Turning Kafka Streams into a Millisecond Query Layer (SF); The Context Gap: Why Correct Agents Fail (SF); Not Just I/O: Using Async/Await for Computational Scheduling (LDN); Looking Under the Hood: Data Processing Systems Performance Tricks (and How to Apply Them to Your Code) (LDN)
- **AI-assisted platform operations and global platform design**: Use AI to operate the platform itself — incident summaries, self-service, validation boundaries ([3]) — while designing globally distributed, multi-cloud platforms that serve analytics, vector search, and inference without new vendor lock-in ([8], [12]). — Building a Data Platform with AI (SF); Building an AI Ready Global Scale Data Platform (LDN); Multi-Cloud Distributed databases for Agentic AI (LDN)

**Lenses**
- Staff: These talks go deep on the mechanics you'll actually build with: engine internals ([11], [13]), format and protocol design ([6], [15], [10]), and concrete patterns for correctness and migration ([7]).
- Architect: The core tradeoff is consolidation vs. specialization — one platform with freshness tiers ([14], [1]) versus purpose-built serving layers ([4], [5]) — plus where truth lives and what consistency guarantees each tier gets.
- Director: Consolidating batch, streaming, and serving onto fewer systems promises lower operational overhead and less duplicated storage ([1], [14]), but AI-era requirements (GPU costs, multi-cloud data gravity, agentic latency) introduce new cost and vendor lock-in risks ([8], [12], [15]).

## 26. Sharded Key-Value Fleets  ·  4 sessions (SF 4)

Area: **Data Infrastructure**

*Your datastore fleet has to grow, shrink, and cut costs while serving live traffic — and resharding, compression, and storage-layer choices decide whether that's safe.*

These sessions describe the operational realities of running large sharded key-value and data platforms at scale: resharding under load, autoscaling stateful fleets, compressing data without breaking latency, and rebuilding on cheaper storage primitives. The problem space matters now because stateful services resist the autoscaling patterns that solved stateless capacity, and storage costs at petabyte scale force architectural rethinking. [1] describes autoscaling hundreds of Valkey clusters; [2] describes the mechanics of atomic slot migration; [3] describes adaptive compression at Netflix; [4] describes object storage as a foundation for online systems.

Nearby: Streamhouse & Real-Time Data, Architecture Under Hypergrowth, Resilience Under Load

**Sessions**
- Autoscaling 800 Valkey Clusters: Distributed Systems Lessons from Scaling Stateful Fleets (SF)
- Live Resharding Without Regret: Lessons from Building Valkey's Atomic Slot Migration (SF)
- Orderly Keys, Wild Values: Adaptive Compression for Distributed Key-Value Storage (SF)
- You Should Be Building on Object Storage (SF)

**Approaches**
- **Resharding and autoscaling stateful fleets**: [1] describes a single decision engine combining reactive scaling, scheduled pre-scaling, and circuit breakers with safety rules; [2] describes resharding architectures including client redirection (MOVED/ASK), fork-based slot snapshotting, and rollback staging. — Autoscaling 800 Valkey Clusters: Distributed Systems Lessons from Scaling Stateful Fleets (SF); Live Resharding Without Regret: Lessons from Building Valkey's Atomic Slot Migration (SF)
- **Data encoding and compression**: [3] describes binary tuple encoding for keys and dynamic dictionary-based compression for values, with verification and safe rollout controls. — Orderly Keys, Wild Values: Adaptive Compression for Distributed Key-Value Storage (SF)
- **Replatforming onto object storage**: [4] describes building online systems on object storage to gain cost, durability, and replication benefits while managing latency and immutability. — You Should Be Building on Object Storage (SF)

**Lenses**
- Staff: Understanding slot migration, compression tradeoffs, and storage-layer internals is directly relevant to anyone operating or building on sharded datastores [1][2][3][4].
- Architect: These talks frame structural tradeoffs: resharding architecture choices [2], compression vs. latency guardrails [3], and object storage vs. purpose-built stores [4] vs. [1].
- Director: Fleet autoscaling and object storage economics translate directly into capacity cost and headcount reduction, while safe rollout controls manage operational risk [1][3][4].

## 27. Rebuilding the Software Stack  ·  10 sessions (BOS 1, LDN 9)

Area: **Foundations & Skills**

*When the layers we inherited — memory-unsafe runtimes, centralized clouds, fragile supply chains — become the bottleneck, how do we replace them without rewriting everything?*

This cluster is about going back to the bedrock of computing: CPU-level memory safety, language runtimes, decentralized protocols, and the security of the layers beneath our applications. The common thread is that the industry's accumulated complexity at the bottom of the stack is now a source of risk — security vulnerabilities, geopolitical dependence, and maintenance drag — and several teams are proposing structural alternatives rather than incremental patches. Several talks explicitly argue for retrofitting safety or capability onto existing systems (C/C++ codebases, C interpreters, US cloud dependence) instead of costly rewrites. This matters now because hardware support (CHERI), regulation (CRA), and geopolitical shifts are turning these long-standing research agendas into near-term engineering decisions.

Nearby: Resilience Under Load, Architecture Under Hypergrowth, AI-Era Developer Skills

**Sessions**
- Building on Bedrock: A Security Philosophy from Bootloader to Runtime (LDN)
- Engineering for the Long Haul: Operating Open Source at Scale (LDN)
- Adopting Memory-Safety and Fine-Grained Compartmentalisation With CHERI (LDN)
- Spritely: Infrastructure for the Future of the Internet (LDN)
- From Chaos to Clarity: Modern SBOM Practices That Actually Work (LDN)
- The MCP Megalith: Surviving the 1,000-Tool Explosion and Auth Fragmentation (BOS)
- Mitigating Geopolitical Risks with Local-First Software and atproto (LDN)
- A Deterministic Simulation Testing (DST) Journey: From WASM in Go to State Machines in Rust (LDN)
- Automatically Retrofitting JIT Compilers (LDN)
- Use<’lifetimes> For<’what> (LDN)

**Approaches**
- **Retrofit safety onto existing systems**: [3] describes CHERI achieving memory safety for existing C/C++ via recompile rather than rewrite; [4] describes automatically deriving JIT compilers from existing C interpreters rather than hand-writing them; [10] describes mastering Rust's lifetime system to make safe systems programming more tractable. — Adopting Memory-Safety and Fine-Grained Compartmentalisation With CHERI (LDN); Automatically Retrofitting JIT Compilers (LDN); Use<’lifetimes> For<’what> (LDN)
- **Redesign the architecture for decentralization and user control**: [2] describes local-first software and atproto as routes to provider portability and sovereignty; [9] describes Spritely's actor-model and object-capability stack to make secure peer-to-peer applications the default. — Mitigating Geopolitical Risks with Local-First Software and atproto (LDN); Spritely: Infrastructure for the Future of the Internet (LDN)
- **Harden the layers beneath the application**: [5] describes a philosophy of simplifying and securing bootloader/kernel/driver layers; [6] describes practical SBOM lifecycle management ahead of regulation like the Cyber Resilience Act; [7] describes deterministic simulation testing to find correctness bugs before production. — Building on Bedrock: A Security Philosophy from Bootloader to Runtime (LDN); From Chaos to Clarity: Modern SBOM Practices That Actually Work (LDN); A Deterministic Simulation Testing (DST) Journey: From WASM in Go to State Machines in Rust (LDN)

**Lenses**
- Staff: These talks offer concrete techniques — deterministic simulation [7], advanced lifetime reasoning [10], memory-safe recompilation [3] — that change how you build and test systems software day to day.
- Architect: The core tradeoff is retrofit vs. redesign: adopting CHERI [3] or auto-derived JITs [4] versus rearchitecting for decentralization [2,9] or rewriting in Rust [7], each with different complexity and migration costs.
- Director: These are bet-the-decade infrastructure decisions: geopolitical cloud risk [2], regulatory pressure from the CRA [6], hardware availability for CHERI [3], and the team cost of maintaining fragile legacy layers [8] all carry budget and risk implications.

## 28. AI-Era Developer Skills  ·  7 sessions (SF 2, LDN 5)

Area: **Foundations & Skills**

*AI is changing who builds software, what we trust, and how we keep our skills relevant — and our teams aren't ready.*

These sessions describe the disruption AI tooling is causing to developer practice, skills, and supply chains. [5] and [7] describe how AI adoption is reshaping who builds software and what breaks in production, while [1]/[4] and [3] describe the human side: learning under pressure and questioning industry narratives. [2] and [6] describe concrete technical responses around dependency security and local inference. This matters now because adoption is outpacing trust and stability, per the research cited in [5].

Nearby: AI Code Review & Impact, Rebuilding the Software Stack, Staff+ Influence & Strategy

**Sessions**
- Panel: Who Builds the Frontend Now? (And What Breaks When They Do) (LDN)
- Learning Out Loud (Under Near-Existential Pressure) (SF)
- Learning Out Loud (Under Near-Existential Pressure) (LDN)
- Tools That Enable the Next 1B Developers (LDN)
- The Free-Lunch Guide to Idea Circularity (LDN)
- The Men in Black Know What's in Your JavaScript and How to Fix it! (SF)
- Running AI at the Edge: Running Real Workloads Directly in the Browser (LDN)

**Approaches**
- **Human adaptation and learning**: [1]/[4] describe reframes for learning under pressure; [3] describes a critical look at industry hype cycles and economics. — Learning Out Loud (Under Near-Existential Pressure) (SF); Learning Out Loud (Under Near-Existential Pressure) (LDN); The Free-Lunch Guide to Idea Circularity (LDN)
- **Ground-truth panels on AI impact**: [5] describes practitioners debating what's real vs hype in production data and skills. — Panel: Who Builds the Frontend Now? (And What Breaks When They Do) (LDN)
- **New platform and tooling models**: [6] describes local in-browser inference; [7] describes platforms redesigned for non-traditional builders; [2] describes SBOMs for supply-chain visibility. — Running AI at the Edge: Running Real Workloads Directly in the Browser (LDN); Tools That Enable the Next 1B Developers (LDN); The Men in Black Know What's in Your JavaScript and How to Fix it! (SF)

**Lenses**
- Staff: How to keep skills valuable and debug code you didn't write when AI scaffolds most of it [1,5,6].
- Architect: Whether to build for AI agents, run inference locally vs cloud, and how platforms must change for a new class of builders [5,6,7].
- Director: Hiring, delivery stability, and trust risks of mass AI adoption — plus supply-chain exposure via dependencies [2,5,7].

## Companies (most sessions first)

Netflix 11, LinkedIn 8, OpenAI 6, Databricks 5, DoorDash 5, Datadog 4, Google 4, Meta 4, Antithesis 3, BBC 3, Doubleword 3, Google Cloud 3, Imprint 3, Klaviyo 3, Lucidic AI 3, Sonar 3, Spotify 3, Tessl 3, Unblocked 3, Adobe Photoshop 2, Airbnb 2, Anthropic 2, Baseten 2, Booking.com 2, Duolingo 2
