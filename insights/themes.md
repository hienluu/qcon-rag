# Theme review — 29 themes, generated 2026-12-24

Model momento/zai-org/GLM-5.3-Flash-Fast. Sessions listed most typical first; ⚠ marks ones the model thinks don't belong.

## 0. Agent Platform Architecture  ·  17 sessions (BOS 10, SF 1, NYC 4, LDN 2)

Area: **Agent Production Systems**

*How do we take agents from demos to reliable, cost-controlled, multi-tenant production systems?*

This group is about the infrastructure layer under AI agents: orchestration, state, gateways, and cost control once agents leave the prototype stage. Sessions describe how large platforms (DoorDash, Klaviyo, Zoox, Apple, Walmart, Spotify) built shared agent platforms, durable runtimes, and multi-agent architectures to handle non-determinism, long-running workflows, and token economics. The common thread is that the hard problems are no longer model calls but state management, reliability, cost attribution, and governance.

Nearby: Agent Reliability Operations, Agent Control Planes, LLM Serving at Scale

**Sessions**
- Building Agents for Production: Lessons from a LangChain SRE Agent in Production (NYC)
- Building an AI Gateway Without Frameworks: One Platform, Many Agents (LDN)
- Beyond the Prototype: Scaling Framework Agnostic AI Agent Infrastructure with Ray (BOS)
- Building GenAI Platform at DoorDash (BOS)
- Beyond Sandboxes: Architecting Durable Runtimes for AI Agents (BOS)
- Multi-Agent Patterns from Spotify’s AI Powered Advertising Platform (BOS)
- Batch Intelligence at Scale: Cost-Efficient Multi-Agent LLM Workflows with Built-In Resilience (BOS)
- Open Source Agentic Inference: Unlocking the Harness with vLLM (NYC)
- Autonomous Marketing at Klaviyo: Architecting Composer and 1:1 Personalization at Scale (BOS)
- Actors for Agents: Patterns for Production AI (BOS)
- Bring AI Agents to Millions of People Where They Already Text (SF)
- Put Inference in Its Place: Decomposing AI Workflows That Behave the Same on Run 1,000 (NYC)
- From Models to Agents: Building Context-Aware Consumer AI at Scale at DoorDash (BOS)
- Make Each Token Count: Compression, Caching, and Retrieval for Production LLM Context (NYC)
- Klaviyo Customer Agent: Building Bi-Directional Conversational Commerce at Scale (BOS)
- Architecting AI Driven Game Creation: From Research to Production Scale Systems (LDN)
- Solving Context Bloat: Semantic Tool Routing in Multi-Server MCP Environments (BOS)

**Approaches**
- **Durable runtimes and orchestration**: Treat the agent loop as a distributed-systems problem: actor models, durable execution history, replay and recovery, and framework-agnostic deployment layers so agents survive crashes and long waits. — Actors for Agents: Patterns for Production AI (BOS); Beyond Sandboxes: Architecting Durable Runtimes for AI Agents (BOS); Beyond the Prototype: Scaling Framework Agnostic AI Agent Infrastructure with Ray (BOS); Put Inference in Its Place: Decomposing AI Workflows That Behave the Same on Run 1,000 (NYC)
- **Shared gateways and platform teams**: Centralize LLM routing, quota/failover, cost attribution, prompt caching and tool invocation in a gateway or platform, so individual teams stop rebuilding retry logic and observability. — Building GenAI Platform at DoorDash (BOS); Building an AI Gateway Without Frameworks: One Platform, Many Agents (LDN); Solving Context Bloat: Semantic Tool Routing in Multi-Server MCP Environments (BOS); Open Source Agentic Inference: Unlocking the Harness with vLLM (NYC)
- **Multi-agent decomposition patterns**: Split monolithic agents into narrow specialized subagents with clear boundaries between reasoning, tools, and deterministic code, coordinated sequentially or in parallel. — Multi-Agent Patterns from Spotify’s AI Powered Advertising Platform (BOS); Building Agents for Production: Lessons from a LangChain SRE Agent in Production (NYC); Batch Intelligence at Scale: Cost-Efficient Multi-Agent LLM Workflows with Built-In Resilience (BOS)
- **Domain agent products at scale**: Concrete agent products (marketing automation, conversational commerce, consumer personalization, messaging channels, game creation) showing how grounding, evaluation, and brand/trust constraints are engineered in production. — Autonomous Marketing at Klaviyo: Architecting Composer and 1:1 Personalization at Scale (BOS); Klaviyo Customer Agent: Building Bi-Directional Conversational Commerce at Scale (BOS); From Models to Agents: Building Context-Aware Consumer AI at Scale at DoorDash (BOS); Bring AI Agents to Millions of People Where They Already Text (SF); Architecting AI Driven Game Creation: From Research to Production Scale Systems (LDN)

**Lenses**
- Staff: This is the new distributed-systems toolkit — durable state, supervision, routing, caching and cost control for non-deterministic workloads ([1], [5], [13], [10]).
- Architect: The key tradeoffs are where to draw agent boundaries, what runs in the model vs. code, and whether to centralize on a gateway or let teams own their stacks ([9], [15], [6], [17]).
- Director: Platform consolidation, token economics and evaluation/governance determine whether agent investment compounds or fragments into duplicated plumbing and unpredictable bills ([6], [3], [14], [16]).

## 1. Agent Reliability Operations  ·  13 sessions (BOS 4, SF 6, NYC 2, LDN 1)

Area: **Agent Production Systems**

*Your agents demo well but fail silently, drift, and burn tokens in production — and nobody agrees on which knob to turn when quality drops.*

A wave of sessions addresses the gap between an agent that demos well and one that runs reliably for customers at scale. They describe the surrounding systems — evaluation, guardrails, observability, memory, and feedback loops — as the real determinant of success, not model choice [2][5][9]. Several describe concrete failure taxonomies and detection strategies for agents that complete every tool call yet still fail the user [8][9][13]. Others describe structured improvement loops: deciding whether a failure calls for a prompt change, a skill, memory, or fine-tuning, and validating fixes via replay rather than luck [6][7][10]. This matters now because long-running, autonomous agents compound early mistakes and costs in ways request-response systems never did [13].

Nearby: Agent Control Planes, Agent Platform Architecture, LLM Evaluation Systems

**Sessions**
- Skills, Memory, or Fine-Tuning? The Engineering Loop Behind Production Agents (SF)
- From Demo to Production: Why Agentic AI Systems Fail—and How to Fix Them (BOS)
- Async Agents in Production: Failure Modes and Fixes (LDN)
- Silent Agent Failures: Detect and Fix Them Before Your Customers Notice (SF)
- Adaptive Systems in Production: What Recommendation Systems Can Teach Us About Agents (SF)
- Data-Driven Optimization of AI Agents: From Hand-Tuned Harnesses to Model-Harness Co-Training (SF)
- How Airbnb Guardrailed Its AI Customer Support Agent (SF)
- From Consumers to Builders: Turning 200 of our Team into Agent Creators in 2 Weeks (BOS)
- AI Agents Have a Day Job, Too: Lessons from an Online Shop (NYC)
- Dreams on Paper: How Agents Learn from Experience (SF)
- From Prompt Hacking to Architectural Determinism: Engineering Reliable GenAI Systems (BOS)
- Opening the Black Box: Critical Explainability for AI Agent Tool Selection with Kiji Inspector (BOS)
- Resets and Partial States: Practical Lessons for Post-Training Long-Horizon Agents (NYC)

**Approaches**
- **Architectural determinism and constrained pipelines**: Constraining LLM output into validated intermediate artifacts executed by deterministic generators, treating reliability as a systems-and-control problem rather than a prompting problem [2][4]. — From Demo to Production: Why Agentic AI Systems Fail—and How to Fix Them (BOS); From Prompt Hacking to Architectural Determinism: Engineering Reliable GenAI Systems (BOS)
- **Layered guardrails and pre-launch measurement**: Deterministic input sanitization, fine-tuned classifiers on inputs and drafts, multi-turn history hygiene, and scoring guardrails via LLM-as-judge, golden datasets, and shadow runs before enforcement [8]. — How Airbnb Guardrailed Its AI Customer Support Agent (SF)
- **Failure detection and observability**: Detecting silent failures via rerun disagreement, validators in the harness, and anomaly detection on traces [9]; design patterns to bound error compounding and token cost in async agents [13]; mechanistic interpretability to explain tool-selection decisions [3]. — Silent Agent Failures: Detect and Fix Them Before Your Customers Notice (SF); Async Agents in Production: Failure Modes and Fixes (LDN); Opening the Black Box: Critical Explainability for AI Agent Tool Selection with Kiji Inspector (BOS)
- **Data-driven improvement loops**: Training the harness from failure data and model-harness co-training [6]; turning traces into labeled, replayable lessons [7]; heuristics for failure attribution and choosing what to update [10]; runtime configuration and LLM-as-judge evaluation decoupled from deployments [11]. — Data-Driven Optimization of AI Agents: From Hand-Tuned Harnesses to Model-Harness Co-Training (SF); Dreams on Paper: How Agents Learn from Experience (SF); Skills, Memory, or Fine-Tuning? The Engineering Loop Behind Production Agents (SF); AI Agents Have a Day Job, Too: Lessons from an Online Shop (NYC)
- **Borrowed playbooks from adaptive systems**: Applying years of recommendation-systems practice — feedback loops, drift, exploration/exploitation, evaluation under changing behavior — to agent architectures [5]. — Adaptive Systems in Production: What Recommendation Systems Can Teach Us About Agents (SF)

**Lenses**
- Staff: This is the day-to-day craft: instrumenting agents, building validators and evals into the harness, and knowing which layer to change when a trace goes wrong [9][10][13].
- Architect: The core tradeoff is how much determinism to build in — constrained pipelines and guardrails versus adaptive systems — and how to structure evaluation and memory so behavior is auditable and evolvable [2][4][5][8].
- Director: Adoption hinges on operational risk and cost: guardrail coverage before launch, bounding token spend in async agents, and whether your org can staff the evaluation and improvement loops these systems demand [8][11][13].

## 2. Agent Memory & Context  ·  17 sessions (BOS 5, SF 5, NYC 1, LDN 6)

Area: **Agent Production Systems**

*Your agents are only as good as the data, context, and memory you give them — and none of your existing infrastructure was built for that consumer.*

A wave of 2026 sessions argues that the bottleneck in production AI has moved from prompting to context: what the model sees, what it remembers, and whether it understands the meaning of your data. Sessions describe context pipelines ([2], [17]), organizational context engines ([3], [10], [14]), persistent memory layers ([9], [11], [13]), semantic/ontology foundations ([1], [5], [12], [16]), and the operational discipline to manage context like code ([6], [15]). The reason this matters now: agents consume context at machine latency and token cost, and naive RAG, stuffed prompts and stale data quietly degrade reliability and economics ([1], [6], [7], [17]).

Nearby: Agent Reliability Operations, Agent Platform Architecture, Agent Control Planes

**Sessions**
- Building the Context Engine AI Agents Need (BOS)
- Your Agents Lack Context: Here's How to Fix 'You're absolutely right!"' (SF)
- Context Engineering: Building the Knowledge Engine AI Agents Need (LDN)
- The Right 300 Tokens Beat 100k Noisy Ones: The Architecture of Context Engineering (LDN)
- Beyond Prompting: Context Engineering for Production-Grade AI (BOS)
- Architecting the Data Layer for AI Agents: From Transactional Systems to MCP and Semantic Models (BOS)
- Avoiding Prompt Debt & Other Context Failures (SF)
- Context Is the New Code (LDN)
- Better Models Need Better Memory: Building a Context Graph for Users and Agents (NYC)
- Beyond Context Windows: Building Cognitive Memory for AI Agents (LDN)
- From Retrieval to Reasoning: Building Production-Ready Agentic AI Systems with Knowledge Graphs (BOS)
- The Context Gap: Why Correct Agents Fail (SF)
- Your Agents Have Amnesia: Lessons from Building a Memory Layer for Multi-Agent Systems (SF)
- Explicit Semantics for AI Applications: Ontologies in Practice (LDN)
- Avoid AI Concept Creep with a Knowledge Graph Created in Hours (LDN)
- From Natural Language to Trusted AI: A Hybrid Architecture for Safe, Accurate, and Context-Aware AI Query Generation (BOS)
- From Datasets to Data Products: Powering Trusted AI for Social Impact (SF)

**Approaches**
- **Context engineering as a discipline**: Treat the context window as an engineered, versioned, evaluated resource: dynamic loading, compaction, tool selection, evals, and a Context Development Lifecycle instead of hand-edited prompts ([2], [15], [17]). [6] adds a diagnostic vocabulary for context failures (distraction, confusion, clash, poisoning) with concrete fixes. — Beyond Prompting: Context Engineering for Production-Grade AI (BOS); Avoiding Prompt Debt & Other Context Failures (SF); Context Is the New Code (LDN); The Right 300 Tokens Beat 100k Noisy Ones: The Architecture of Context Engineering (LDN)
- **Organizational context engines**: Build a reasoning layer that synthesizes org knowledge (decisions, Slack threads, review norms) into queryable understanding, with identity-scoped permissions and personalization — going beyond naive RAG ([3], [10], [14]). — Building the Context Engine AI Agents Need (BOS); Your Agents Lack Context: Here's How to Fix 'You're absolutely right!"' (SF); Context Engineering: Building the Knowledge Engine AI Agents Need (LDN)
- **Persistent agent memory architectures**: Layered memory platforms (semantic, episodic, working, procedural) with ingestion and retrieval orchestration ([13]); shared multi-agent memory with per-agent vs shared knowledge separation ([9]); always-on self-updating context graphs ([11]). — Your Agents Have Amnesia: Lessons from Building a Memory Layer for Multi-Agent Systems (SF); Better Models Need Better Memory: Building a Context Graph for Users and Agents (NYC); Beyond Context Windows: Building Cognitive Memory for AI Agents (LDN)
- **Explicit semantics via ontologies and knowledge graphs**: Make data meaning explicit with semantic layers, ontologies and GraphRAG so agents reason over firm definitions instead of guessing ([1], [5], [12], [16]). — Architecting the Data Layer for AI Agents: From Transactional Systems to MCP and Semantic Models (BOS); From Retrieval to Reasoning: Building Production-Ready Agentic AI Systems with Knowledge Graphs (BOS); Avoid AI Concept Creep with a Knowledge Graph Created in Hours (LDN); Explicit Semantics for AI Applications: Ontologies in Practice (LDN)
- **Hybrid deterministic + LLM architectures**: Split deterministic from non-deterministic computation, route agents to the right data stores, and keep aggregations outside the LLM for trust ([1], [4]); close the 'context gap' with shared, live, semantic snapshots ([7]). — Architecting the Data Layer for AI Agents: From Transactional Systems to MCP and Semantic Models (BOS); From Natural Language to Trusted AI: A Hybrid Architecture for Safe, Accurate, and Context-Aware AI Query Generation (BOS); The Context Gap: Why Correct Agents Fail (SF)

**Lenses**
- Staff: This is the new systems programming: designing context pipelines, memory tiers, retrieval strategies and failure diagnostics ([2], [6], [9], [13], [17]).
- Architect: Key structural decisions: where to draw the deterministic/non-deterministic boundary, which store serves which context, and whether semantics live in ontologies, graphs or semantic layers ([1], [4], [5], [7], [16]).
- Director: Token economics, data ownership and governance determine whether agent projects stay financially viable and trustworthy — plus the team practice shift of treating context as shared, reviewed engineering artifact ([1], [8], [12], [15]).

## 3. LLM Evaluation Systems  ·  9 sessions (BOS 3, SF 2, NYC 3, LDN 1)

Area: **Agent Production Systems**

*Your LLM demo works, but you have no reliable way to know whether it's safe and effective for real users in production.*

Most enterprise agents stall in POC because teams lack a systematic way to evaluate multi-turn, stateful, tool-using agents before and after deployment [1]. These sessions describe the emerging discipline of agent evaluation: building harnesses of traces, metrics, labels, judges and test sets around the model [4], reusing evaluation frameworks across GenAI products [2], and tying every eval to a concrete ship/invest/pivot decision [3]. The problem is acute now because agents take on complex, stateful work that breaks traditional software testing approaches [5], and because evaluation practice must survive across an organisation and model deprecations, not just one engineer's setup [6].

Nearby: Agent Reliability Operations, Agent Control Planes, Agentic SDLC Harnesses

**Sessions**
- Building Reusable Evaluation Frameworks for Agentic AI Products (BOS)
- From Signal To Impact: The Eval Loop Behind Doordash’s Agentic Ordering System (NYC)
- From AI Agent Demo to Production: Automated Testing and Evaluation (BOS)
- Agent Evals Your Whole Org Can Write and Keep Running (NYC)
- Beyond Benchmarks: How Evaluations Ensure Safety at Scale in LLM Applications (LDN)
- The Revenge of the Data Scientist: Why Reliable AI Needs Evals, Traces, and Metrics (SF)
- Decision-Driven Evaluation for Generative AI (BOS)
- From Intent to Enforcement: Open-Source Evaluation and Governance for AI Agents (NYC)
- Simulating the Universe, 100 Times Over: Engineering Highly- Concurrent Agent Testing (SF)

**Approaches**
- **Simulation and synthetic multi-turn testing**: Multi-turn agent simulation to reduce manual testing pre-production [1]; running many concurrent, isolated, stateful agent sessions with curated test data and fixed tool responses for reproducibility [5, 8]. — From AI Agent Demo to Production: Automated Testing and Evaluation (BOS); Simulating the Universe, 100 Times Over: Engineering Highly- Concurrent Agent Testing (SF); From Signal To Impact: The Eval Loop Behind Doordash’s Agentic Ordering System (NYC)
- **Reusable eval frameworks and harnesses**: Centralised, customisable testing frameworks spanning LLM-as-Judge, rules-based evals and ML metrics [2]; the harness of traces, metrics, labels and validated judges [4]; a four-component harness with rubrics, transcript builders, simulators and calibrated judges [8]. — Building Reusable Evaluation Frameworks for Agentic AI Products (BOS); The Revenge of the Data Scientist: Why Reliable AI Needs Evals, Traces, and Metrics (SF); From Signal To Impact: The Eval Loop Behind Doordash’s Agentic Ordering System (NYC)
- **Decision-driven and domain-specific evaluation**: Tie every evaluation to a product/engineering decision, separate content quality from product impact, and evaluate the riskiest uncertainty first [3]; avoid generic metrics in favour of error analysis and domain-specific metrics [4]; end-to-end offline/online lifecycle including A/B testing, drawn from safety-critical health AI [9]. — Decision-Driven Evaluation for Generative AI (BOS); The Revenge of the Data Scientist: Why Reliable AI Needs Evals, Traces, and Metrics (SF); Beyond Benchmarks: How Evaluations Ensure Safety at Scale in LLM Applications (LDN)
- **Org-wide and governance-oriented evals**: Making evals writable and maintainable across an organisation, with correct metrics (pass@k vs pass^k) and failure taxonomy including containment [6]; open-source specification-driven evaluation (ASSERT) plus runtime policy enforcement (ACS) forming a continuous governance loop [7]. — Agent Evals Your Whole Org Can Write and Keep Running (NYC); From Intent to Enforcement: Open-Source Evaluation and Governance for AI Agents (NYC)

**Lenses**
- Staff: This is the new testing discipline for non-deterministic, stateful systems — you'll need to build harnesses, simulators and validated judges rather than rely on unit tests and benchmarks [1, 4, 5, 8].
- Architect: Key structural choices: reusable vs product-specific eval frameworks [2], mirroring the eval harness on the agent architecture [8], and whether governance/eval is a lifecycle stage or a runtime enforcement layer [7].
- Director: Evaluation is the gate between POC spend and production ROI [1]; it's unsexy, ongoing toil that must be staffed and survive personnel and model changes [6], and in regulated or safety-critical domains it's a non-negotiable risk control [9].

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

These sessions describe the gap between AI that works in a demo or R&D setting and AI that runs reliably in production at enterprise scale. They cover the infrastructure, governance, and architectural layering needed to serve models under real constraints—latency, cost, permissions, and trust. This matters now because many organizations have proven use cases but struggle to operationalize them safely and economically.

Nearby: ML Inference Infrastructure, Agent Platform Architecture, Organizational AI Readiness

**Sessions**
- Inside Asimov: BlackRock’s Platform Architecture for Applied AI at Scale (SF)
- Why Your Document AI Fails in Production — And How to Fix the Infrastructure Underneath It (SF)
- Panel: The Frontier Is Coming for Your Workflows. Now What? (NYC)
- SafeChat: Building AI-Powered Safety Systems at Scale in a Real-Time Marketplace (BOS)
- Inferencing for Enterprises (BOS)
- Building On-Device Health Models With Small, Medium, and Massive Datasets (NYC)

**Approaches**
- **Layered platform architecture**: [1] describes what enterprises consider important when owning inferencing at scale; [3] describes a layered architecture separating data, intelligence/context, and applications/agents so each can evolve independently with shared security and controls. — Inferencing for Enterprises (BOS); Inside Asimov: BlackRock’s Platform Architecture for Applied AI at Scale (SF)
- **Layered ML and confidence-based routing for safety and reliability**: [2] describes balancing speed, cost, and accuracy with layered ML systems for real-time moderation; [4] describes deterministic processing, confidence-based routing that escalates uncertain cases, and audit trails. — SafeChat: Building AI-Powered Safety Systems at Scale in a Real-Time Marketplace (BOS); Why Your Document AI Fails in Production — And How to Fix the Infrastructure Underneath It (SF)
- **Data-scale-aware model development**: [5] describes how label collection, validation, and deployment strategies must change from small expert-labeled datasets to massive production data, and how to split inference across device and cloud. — Building On-Device Health Models With Small, Medium, and Massive Datasets (NYC)
- **Domain expertise plus frontier model orchestration**: [6] describes pairing general models with domain training, a product harness, and permissioned customer data, and deciding where to build proprietary intelligence versus orchestrate external models. — Panel: The Frontier Is Coming for Your Workflows. Now What? (NYC)

**Lenses**
- Staff: Concrete patterns for making AI systems production-grade: layered architectures, confidence-based routing, inference placement, and testing for silent model divergence [2,3,4,5].
- Architect: How to structure AI platforms so data, intelligence, and applications evolve independently, and where to draw the line between owned infrastructure and orchestrated external models [1,3,6].
- Director: Where capacity, cost, and governance risks concentrate when running AI at scale, and what it takes organizationally to move models from R&D to launch [1,2,4,5,6].

## 6. AI Code Review & Impact  ·  13 sessions (BOS 2, SF 4, NYC 2, LDN 5)

Area: **AI-Assisted Engineering**

*AI now writes a large share of our code — how do we verify it, ground it in real context, and prove it's worth the spend?*

AI coding tools have moved from pilots to production infrastructure, with agents now writing, reviewing, and shipping code at scale [4][7]. The bottleneck has shifted from adoption and speed to verification, governance, and trust: developers report generating code faster than they can review it [3][7], and most organizations cannot measure AI's actual impact [4]. Sessions describe how large enterprises (ING, LinkedIn, Duolingo, Spotify) rolled out AI across thousands of engineers and redesigned workflows like code review around it [8][10][13]. A recurring theme is that success depends less on model choice than on grounding AI in architectural context, building verification systems, and investing in cultural and educational groundwork [1][12][13].

Nearby: Scaling Agentic Engineering, AI-Era Engineering Organizations, Agentic SDLC Harnesses

**Sessions**
- High-Signal AI Code Review That Adapts to Your Codebase at Scale (NYC)
- Code is abundant, Confidence is Scarce: What 1K Devs Say about Coding with Agents (SF)
- Code is abundant, Confidence is Scarce: What 1K Devs Say about Coding with Agents (NYC)
- What 25 Trillion Tokens Reveal About How Developers Actually Adopt AI Agents (BOS)
- Teaching Engineers, Trusting AI: How Education Enabled Autonomous Code Review (LDN)
- Feeling Faster Isn’t a Metric: Measuring AI’s Real Engineering Impact (SF)
- Refreshing Stale Code Intelligence (LDN)
- How To Kill the Code Review (SF)
- From Pilot to Impact: How AI Is Transforming Large‑Scale Engineering (LDN)
- Shipping Faster, Understanding Less (SF)
- Making AI Reliable in the SDLC: The Role of Deterministic Context at Scale (BOS)
- State of Play: AI Coding Assistants (LDN)
- From Prompt to Production: How Spotify Builds Internal Tools in Days with AI and Platform Engineering (LDN)

**Approaches**
- **Grounding AI in architectural context**: Providing deterministic, machine-consumable representations of architecture, dependencies, and unwritten repo rules to make AI outputs predictable and reduce hallucinations [1][12]. — Making AI Reliable in the SDLC: The Role of Deterministic Context at Scale (BOS); Refreshing Stale Code Intelligence (LDN)
- **Systematic verification and review redesign**: Replacing or augmenting manual code review with trust models, multi-agent AI review with noise filtering, and guiding agents before code is written [3][5][8]. — Code is abundant, Confidence is Scarce: What 1K Devs Say about Coding with Agents (SF); How To Kill the Code Review (SF); Code is abundant, Confidence is Scarce: What 1K Devs Say about Coding with Agents (NYC); High-Signal AI Code Review That Adapts to Your Codebase at Scale (NYC)
- **Measurement and adoption analytics**: Tracking real adoption ladders, productivity impact, and cost per unit of work rather than relying on self-reported feelings of speed [2][4][10]. — What 25 Trillion Tokens Reveal About How Developers Actually Adopt AI Agents (BOS); Feeling Faster Isn’t a Metric: Measuring AI’s Real Engineering Impact (SF); From Pilot to Impact: How AI Is Transforming Large‑Scale Engineering (LDN)
- **Cultural and educational enablement**: Deliberate training, dogfooding, and shared norms as the prerequisite for trusting AI in high-stakes workflows [10][13]. — From Pilot to Impact: How AI Is Transforming Large‑Scale Engineering (LDN); Teaching Engineers, Trusting AI: How Education Enabled Autonomous Code Review (LDN)
- **Landscape synthesis**: Stepping back to map the broad shifts in AI-assisted software delivery over the past year [9]. — State of Play: AI Coding Assistants (LDN)

**Lenses**
- Staff: How to build the context pipelines, review agents, and evaluation harnesses that make AI output reliable in a real codebase [1][8][12].
- Architect: How to structure trust models, customization tiers, and governance layers so AI-accelerated development doesn't erode architectural integrity [1][5][8].
- Director: How to justify AI spend with real metrics, scale adoption across thousands of engineers, and manage the cultural and verification risks [4][10][13].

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

## 12. AI-Era Engineering Organizations  ·  13 sessions (BOS 2, SF 5, NYC 2, LDN 4)

Area: **Engineering Organizations & Leadership**

*AI is changing how engineering orgs adopt tools, grow talent, structure teams, and hire — and most existing org practices no longer fit.*

These sessions describe how AI adoption is forcing engineering organizations to rethink themselves end to end: not which tools to buy, but what capabilities, structures and people practices make them effective. Several describe adoption as a behavior-change and organizational-capability problem rather than a tooling rollout ([1], [2], [10]). Others describe the downstream effects: code volume outpacing human review ([6]), hollowed-out career ladders ([4], [11]), distorted hiring signals ([13]), and team compositions and org structures that no longer fit ([8], [12]). The reason this matters now is that the gap between tool adoption and organizational readiness is where productivity gains are being lost ([1], [9]).

Nearby: Organizational AI Readiness, AI Code Review & Impact, Scaling Agentic Engineering

**Sessions**
- The Future of the Engineering Org (NYC)
- From Copilots to Orchestrators: A 12 Week Playbook for Training Engineering Teams Using AI (LDN)
- The Five Stages of AI Maturity in Engineering Organizations — Where and Why Teams Get Stuck (BOS)
- Reflections on the 2x Initiative at Honeycomb (NYC)
- Use AI to Multiply Your Team as a Staff Engineer (SF)
- Growing Engineers in the Era of Agentic Coding (SF)
- The Ladder Is Missing Rungs: Engineering Progression When AI Ate the Middle (LDN)
- Product Engineering: When code costs nothing, what's next? (SF)
- Rethinking Your Engineering Hiring Process & Signals for the AI Era (LDN)
- From Hype to Habit: Conquering AI Adoption at Zoox (BOS)
- No More Small Systems, How AI May Bring Large System Problems to Everyone (SF)
- Builder-Driven Development: Rebuilding the Organization Around the Builder (SF)
- The Reinvention of the Dev Team (LDN)

**Approaches**
- **Adoption as organizational capability and behavior change**: Diagnose maturity stages, treat adoption as habit formation with feedback loops, and run structured training programs with change-management frameworks rather than expecting tools to stick on their own. — The Five Stages of AI Maturity in Engineering Organizations — Where and Why Teams Get Stuck (BOS); From Hype to Habit: Conquering AI Adoption at Zoox (BOS); From Copilots to Orchestrators: A 12 Week Playbook for Training Engineering Teams Using AI (LDN)
- **Rebuild org structure, roles and team composition**: Reorganize around builders with new decision rights, study how frontier companies are restructuring agentic teams, and rethink the balanced-team model from first principles. — Builder-Driven Development: Rebuilding the Organization Around the Builder (SF); The Future of the Engineering Org (NYC); The Reinvention of the Dev Team (LDN)
- **Rework talent development and hiring signals**: Rebuild progression frameworks, pairing and scoping for the agentic loop, and treat hiring as a measurement problem where AI has corrupted traditional signals. — Growing Engineers in the Era of Agentic Coding (SF); The Ladder Is Missing Rungs: Engineering Progression When AI Ate the Middle (LDN); Rethinking Your Engineering Hiring Process & Signals for the AI Era (LDN)
- **Redefine individual leverage and review capacity**: Shift staff-level leverage from personal output to shared systems and defaults, move review work toward automated verifiers, and manage the scale problems that come from AI-generated code volume. — No More Small Systems, How AI May Bring Large System Problems to Everyone (SF); Product Engineering: When code costs nothing, what's next? (SF); Use AI to Multiply Your Team as a Staff Engineer (SF); Reflections on the 2x Initiative at Honeycomb (NYC)

**Lenses**
- Staff: Your leverage shifts from personal output to encoding judgment into shared tools, defaults and systems the whole team uses ([7]), while your review capacity and mentoring mechanics are being rewired ([4], [6]).
- Architect: AI-generated volume brings large-system problems — more stuff, more integration surface — that demand the practices of much bigger organizations ([5], [6]), and team topology itself is now an open design question ([8], [12]).
- Director: The core risk is spending on tools without building the organizational capabilities that convert usage into outcomes ([1], [2]), while career ladders, hiring signals and team size benchmarks all need rework with real cost and talent-pipeline implications ([6], [8], [11], [13]).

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

## 14. Staff+ Influence & Strategy  ·  11 sessions (SF 5, LDN 6)

Area: **Engineering Organizations & Leadership**

*How staff+ engineers and leaders get things done through people, strategy and culture, not just code.*

The talks in this group address the gap between technical skill and actual impact at senior levels: execution stalls, alignment fails, and legacy or tech-debt decisions go wrong for reasons that are organizational, not technical. Several describe how Staff+ engineers build influence without formal authority [4][9][11], while others focus on the habits, onboarding and trust that make execution fast [1][2]. A third thread is about where technical judgment comes from — living with legacy systems, prioritizing tech debt, and choosing which problems deserve deep investment [3][6][8]. This matters now because AI-generated code is increasing complexity and debt faster than ever, raising the stakes on these human and judgment-side skills [6][7].

Nearby: AI-Era Engineering Organizations, Organizational AI Readiness, Architecture Under Hypergrowth

**Sessions**
- The Socio-Technical Staff+ Engineer: Architecture, Culture and Organisational Change (LDN)
- Nobody Knows Everything (and That's OK): Building Alignment in Complex, Rapidly Changing Environments (SF)
- Orienting, Understanding, Playing, Thriving: Debugging your Organisation (LDN)
- Scaling Tech by Aligning Humans (SF)
- The Influence Toolkit (LDN)
- Legacy as Leverage: How Brownfield Work Builds Technical Judgment (SF)
- The Hidden Power of Boring Problems (LDN)
- Learning What’s Already There: A Breadth-Based Approach To Onboarding (SF)
- The Execution Muscle: Why Great Teams Are Built, Not Hired (SF)
- All Tech Debt is NOT Created Equal (LDN)
- Complexity and Creativity in Software Engineering (LDN)

**Approaches**
- **Influence without authority across boundaries**: Techniques for leading initiatives spanning orgs and disciplines you're not the deepest expert in [4], a toolkit of influence methods from a large-scale re-architecture [9], and shaping sociotechnical systems where architecture, culture and org structure interact [11]. — Nobody Knows Everything (and That's OK): Building Alignment in Complex, Rapidly Changing Environments (SF); The Influence Toolkit (LDN); The Socio-Technical Staff+ Engineer: Architecture, Culture and Organisational Change (LDN)
- **Shared strategy and alignment mechanisms**: Setting a company-wide north star and technical strategy — finding the problem, pitching it, running a tiger team, and scaling alignment through rings of support [5]. — Scaling Tech by Aligning Humans (SF)
- **Deliberate relationship and execution habits**: Training execution through trust-building, ownership-shifting and daily feedback habits [1], and a breadth-based, learning-by-doing onboarding method that bootstraps context and networks by embedding with scattered teams [2]. — The Execution Muscle: Why Great Teams Are Built, Not Hired (SF); Learning What’s Already There: A Breadth-Based Approach To Onboarding (SF)
- **Judgment from long-term ownership**: Building judgment by living with legacy systems and their consequences [3], framing tech debt prioritization and business cases [6], and investing in fundamental 'boring' problems whose expertise compounds across technology shifts [8]. — Legacy as Leverage: How Brownfield Work Builds Technical Judgment (SF); All Tech Debt is NOT Created Equal (LDN); The Hidden Power of Boring Problems (LDN)

**Lenses**
- Staff: How to convert technical skill into impact — influencing without authority, onboarding fast, and building judgment from the systems you maintain [2][3][9].
- Architect: Architecture decisions are sociotechnical: alignment mechanisms, shared north stars and legacy cost-of-ownership shape outcomes as much as design [3][5][11].
- Director: Execution friction is usually relational, not talent-based — investing in trust, ownership and strategy alignment is cheaper than re-hiring [1][5].

## 15. Agent Control Planes  ·  9 sessions (BOS 3, NYC 5, LDN 1)

Area: **Agent Trust & Security**

*How do we run agents that touch real systems and real customers without losing determinism, auditability, or organizational control?*

The sessions describe the systems work that surrounds the model once agents leave the prototype stage: control planes, harnesses, registries, guardrails, and approval boundaries ([1],[3],[5]). Several describe regulated or high-stakes deployments where explainability, audit trails, and deterministic decision components are non-negotiable ([2],[4],[5]). Others argue the real shift is organizational — treating agents as first-class platform workloads rather than per-team scripts ([6],[9]), and rethinking delivery pipelines and roles when agents do the work ([7],[8]). This matters now because teams are discovering that reliability, identity, and governance — not model quality — are what block production adoption.

Nearby: Agent Reliability Operations, Agent Platform Architecture, Agentic SDLC Harnesses

**Sessions**
- The Agent Harness: Control Planes, Invariants, and Approval Boundaries for Production AI Agents (BOS)
- Maximising an Agentic AI Ecosystem: Trust, Control and Scale (LDN)
- The Trust Lifecycle for Safe, Secure and Reliable AI Agents (BOS)
- Be Your Toughest Customer: Shipping Collaborative Agents Twice, to Our Own Org and to Lawyers (NYC)
- Don't Build Agents, Summon Them: Capabilities and Primitives of the New Agent Platform (NYC)
- Building an AgentOps Stack for Financial Services (NYC)
- Panel: Stop Babysitting Your Agents - Running AI Workflows in Parallel (NYC)
- Decision Models in Agentic Architectures: From Production to Agent Skills (BOS)
- How AI Reshapes Organizations: Lessons from Enterprise Adoption (NYC)

**Approaches**
- **Harness and control-plane engineering**: [1] describes a reusable blueprint of events, session keys, single-writer execution, throttling, and auditable approval paths; [3] describes a trust lifecycle of pre-deployment testing, runtime guardrails, and production observability feeding back into improvements. — The Agent Harness: Control Planes, Invariants, and Approval Boundaries for Production AI Agents (BOS); The Trust Lifecycle for Safe, Secure and Reliable AI Agents (BOS)
- **Deterministic components inside probabilistic systems**: [2] describes invoking rule-based decision models as agent skills so that high-stakes classifications stay deterministic, explainable, and individually testable while the agent handles unstructured inputs. — Decision Models in Agentic Architectures: From Production to Agent Skills (BOS)
- **Platform and registry buildout**: [5] describes a layered AgentOps stack — unified model interface, evals, canvas/SDK, registry, governance, skills hub, and bi-temporal memory; [6] describes agents as governed first-class workloads with shared primitives like runtimes, gateways, and memory. — Building an AgentOps Stack for Financial Services (NYC); Don't Build Agents, Summon Them: Capabilities and Primitives of the New Agent Platform (NYC)
- **Trust through evidence and internal dogfooding**: [4] describes shipping agents internally first, solving durability, per-user identity, information boundaries, and context engineering twice — once for engineers, once for lawyers — with honest metrics and eval gates. — Be Your Toughest Customer: Shipping Collaborative Agents Twice, to Our Own Org and to Lawyers (NYC)
- **Org and delivery-pipeline redesign**: [7] describes the progression from individual AI use to software factories and the role/handoff changes required; [8] describes unattended workflows with versioned context files, controls enforced in CI/CD outside the model, and review queues as the new bottleneck. — How AI Reshapes Organizations: Lessons from Enterprise Adoption (NYC); Panel: Stop Babysitting Your Agents - Running AI Workflows in Parallel (NYC)

**Lenses**
- Staff: Concrete patterns for the hard parts of agent engineering — state, concurrency, identity, context, and where to enforce invariants ([1],[4],[8]).
- Architect: Trade-offs between probabilistic and deterministic components, platform primitives vs. bespoke builds, and where autonomy boundaries belong ([2],[6],[9]).
- Director: What governance, audit, and eval infrastructure cost, how adoption actually rolls out, and which organizational bottlenecks to remove first ([3],[5],[7],[8]).

## 16. Agent-Native Platform Design  ·  11 sessions (BOS 3, SF 6, LDN 2)

Area: **Agent Trust & Security**

*Agents are becoming your API consumers, your coders, and your runtime — and your current platforms, contracts, and governance weren't designed for them.*

A wave of sessions describes what changes when software's main consumer shifts from human developers to autonomous agents and MCP clients. The problem space spans tool/auth fragmentation across MCP vendors [1], redesigning API programs and governance for agent workloads [5][10], building connector layers that make internal systems agent-consumable [7][8], and providing agents with a stable operating environment of tools, state, and permissions [4][9]. This matters now because MCP adoption is exploding faster than standards can settle [1], and enterprises inherit the resulting auth, security, and consistency debt directly [1][10].

Nearby: Agent Control Planes, Scaling Agentic Engineering, Agent Platform Architecture

**Sessions**
- APIs for Agents: Rethinking API Programs in the MCP Era (LDN)
- Everything I Knew About Developer Experience Is Wrong for Agents (SF)
- No New Backend: The API Layer Behind 800+ Agent-Built Apps at Duolingo (SF)
- The Schema Was Never Enough: The World in Protocols (SF)
- The Harness Is the New Operating System (SF)
- RIIIR: Rewrite It In *Idiomatic* Rust (with AI) (BOS)
- Vibecoding your Own Multi-Agent Workstation (BOS)
- Legacy vs. AI-Native Is the Wrong Question: Architecting the Modern Platform (SF)
- Next level SAP experiences with Agentic Systems Engineering (SF)
- The MCP Megalith: Surviving the 1,000-Tool Explosion and Auth Fragmentation (BOS)
- Computer Use Agents: The Frontier of Vision-Based Automation (LDN)

**Approaches**
- **Redesign API DX for machine consumers**: Treat the agent as the primary reader: agent-readable contracts, error design for self-recovery, SDKs/skills over prose [5], and uniform connector API patterns so agents can consume internal systems safely [8]. — Everything I Knew About Developer Experience Is Wrong for Agents (SF); No New Backend: The API Layer Behind 800+ Agent-Built Apps at Duolingo (SF)
- **Platform and governance layer**: Put a gateway or platform between agents and fragmented vendors — handling auth, routing, and state centrally [1] — and codify guardrails, compliance automation, and drift detection across large API estates [10]. — The MCP Megalith: Surviving the 1,000-Tool Explosion and Auth Fragmentation (BOS); APIs for Agents: Rethinking API Programs in the MCP Era (LDN)
- **Harness/protocol as the control layer**: Give agents a stable operating environment (tasks, permissions, memory, definition of done) [4] and treat workflows as explicit protocols that agents execute with judgement, rather than automating an ununderstood process [9]. — The Harness Is the New Operating System (SF); The Schema Was Never Enough: The World in Protocols (SF)
- **Governed bridges into enterprise systems**: Blend deterministic platforms with agentic access — deciding where deterministic execution stays in control [6] and building licensed, monitored agentic access into locked-down systems like SAP [7]. — Legacy vs. AI-Native Is the Wrong Question: Architecting the Modern Platform (SF); Next level SAP experiences with Agentic Systems Engineering (SF)

**Lenses**
- Staff: How to design APIs, errors, and contracts so an agent succeeds on the next try instead of hallucinating through retries [5][8].
- Architect: Where to place the control plane — gateway, harness, or governance layer — and where deterministic execution must stay in charge [1][4][6].
- Director: Governance at scale without gatekeeping, token/upgrade costs across 200+ APIs, and the risk of inheriting vendor auth fragmentation [1][10].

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

## 18. LLM Serving at Scale  ·  14 sessions (BOS 2, SF 4, NYC 6, LDN 2)

Area: **AI Infrastructure & Operations**

*AI workloads are breaking our serving assumptions — latency budgets, GPU economics, and stateless-request infrastructure all need rethinking.*

A wave of teams is discovering that LLM and agent workloads don't fit the assumptions of existing infrastructure: sessions are long-lived and mostly idle, agents fan out and retry unpredictably, and latency budgets are measured in milliseconds across multi-stage pipelines [5][6][10]. The talks here describe the emerging playbook — disaggregated prefill/decode, KV-cache-aware routing, session-tenant compute, and fleet-level self-remediation [2][3][9][12] — plus the economics of not simply buying more GPUs [4][13]. This matters now because agent adoption is compounding compute costs and operational load faster than headcount or data-center capacity [12][13].

Nearby: Agent Platform Architecture, ML Inference Infrastructure, Agent Reliability Operations

**Sessions**
- Efficient GPU Agents: Infra for Autonomous LLM Perf Optimization (SF)
- From Speech Models to Voice Agents (NYC)
- Fixing the AI Infra Scale Problem by Stuffing 1M Sandboxes in a Single Server (LDN)
- Keeping ChatGPT Fast as AI Development Accelerates (BOS)
- How to Build a Real-Time Voice Agent (SF)
- Building Ultrafast LLM Inference at Scale: Disaggregated Inference across GPUs and Cerebras WSEs​ (SF)
- Session-Tenant Compute & Sandbox Density with AX & Substrate (NYC)
- When Your Users Are Agents: Lessons from a Distributed Postgres Platform (SF)
- Serving LLMs at Scale: The Hidden KV Cache Advantage (BOS)
- Running AI at the Edge: Running Real Workloads Directly in the Browser (LDN)
- Building Pinterest’s VLM Serving Stack on NVIDIA Dynamo (NYC)
- Bring the Power of On-Device AI to Life with Google AI Edge and Gemma (NYC)
- Supercomputers and AI Agents for Self-Remediation at Azure High Performance Computing (NYC)
- Audio Processing with Large Language Models (NYC)

**Approaches**
- **Disaggregated, cache-aware inference serving**: Separate prefill from decode, route requests by KV cache state, and offload cache to memory tiers — described across vLLM/LMCache tuning [2], GPU+Cerebras heterogeneous clusters [3], and Pinterest's VLM stack on NVIDIA Dynamo [9]. — Serving LLMs at Scale: The Hidden KV Cache Advantage (BOS); Building Ultrafast LLM Inference at Scale: Disaggregated Inference across GPUs and Cerebras WSEs​ (SF); Building Pinterest’s VLM Serving Stack on NVIDIA Dynamo (NYC)
- **Session-tenant and sandbox compute for agents**: Treat agent sessions as hibernatable stateful actors rather than always-on pods [10], or push isolation density to the extreme with unikernel micro-VMs — 1M+ sandboxes per server [13]. — Session-Tenant Compute & Sandbox Density with AX & Substrate (NYC); Fixing the AI Infra Scale Problem by Stuffing 1M Sandboxes in a Single Server (LDN)
- **Autonomous performance and ops loops**: Let agents run the performance-optimization and remediation loops humans used to: time-boxed GPU leases, traffic mirroring, canary with rollback [4], agent-operated performance engineering on the full critical path [1], and self-remediation agents with guardrails and graduated autonomy [12]. — Keeping ChatGPT Fast as AI Development Accelerates (BOS); Efficient GPU Agents: Infra for Autonomous LLM Perf Optimization (SF); Supercomputers and AI Agents for Self-Remediation at Azure High Performance Computing (NYC)
- **Real-time multi-model pipelines**: Chain STT, LLM, and TTS under a sub-500ms latency budget, deciding what to colocate, how to scale stateful audio connections, and where tail latency hides [5][11]. — How to Build a Real-Time Voice Agent (SF); From Speech Models to Voice Agents (NYC)
- **Edge and on-device inference**: Move inference off the cloud entirely — browser-native inference via WebGPU/Transformers.js for privacy and cost [14], or on-device stacks like LiteRT and Gemma [8]. — Bring the Power of On-Device AI to Life with Google AI Edge and Gemma (NYC); Running AI at the Edge: Running Real Workloads Directly in the Browser (LDN)

**Lenses**
- Staff: This is the new systems engineering: latency budgets, KV cache hierarchies, session hibernation, and tail latency across multi-model pipelines [2][5][10][11].
- Architect: Core structural choices — prefill/decode disaggregation, colocate vs. API, session-tenant vs. pod-per-session, cloud vs. edge — directly determine cost and scalability [2][3][5][10][14].
- Director: Agent workloads multiply compute cost and operational load; the talks describe guardrails, autonomy policies, and density gains that keep fleet spend and headcount from scaling linearly [4][12][13].

## 19. Production Ops in AI Era  ·  7 sessions (SF 4, NYC 1, LDN 2)

Area: **AI Infrastructure & Operations**

*AI is changing how software gets built and shipped faster than our incident response, observability, and production guardrails can adapt.*

These sessions describe a shift in where engineering risk lives: not in writing code, but in operating, configuring, and learning from systems that AI is changing faster than traditional processes can absorb. [1] describes AI pushing non-deterministic behavior into the production control plane and accelerating organizational drift; [2] describes incident investigation racing against systems that change mid-analysis; [4] describes the bottleneck moving from coding to safely operating a growing volume of AI-assisted changes. In parallel, [3], [6], and [7] describe AI itself becoming part of the operational toolkit — querying telemetry, routing incidents, and investigating failures. For leaders, the group frames a two-sided question: how to keep production safe as AI multiplies change velocity, and how much operational work AI agents can responsibly take on.

Nearby: Agent Reliability Operations, Organizational AI Readiness, Scaling Agentic Engineering

**Sessions**
- When Everyone Can Code, Who Owns Production? (SF)
- It's Never the Thing That Broke: Learning From Incidents at (AI) Speed (SF)
- Are We All on the Same Page? Let’s Fix That - With AI Assistance (LDN)
- The More Configuration Changes, The More It Stays The Same (NYC)
- Can Claude Fix Itself? Using LLMs for Incident Response (LDN)
- Adapt or Drift: Resilience Engineering When AI Moves the Operating Point (SF)
- Making Production Legible to Agents: Lessons From Building an Observability MCP (SF)

**Approaches**
- **Resilience and learning practices adapted for AI-speed change**: [1] applies Rasmussen's Dynamic Safety Model to detect drift as AI accelerates change, drawing parallels to the cloud adoption curve; [2] examines where Learning From Incidents practice strains when models, prompts, and agent permissions change during an investigation. — Adapt or Drift: Resilience Engineering When AI Moves the Operating Point (SF); It's Never the Thing That Broke: Learning From Incidents at (AI) Speed (SF)
- **Platforms and guardrails as the safety mechanism**: [4] describes patterns across the production lifecycle (deploy, observe, operate, diagnose, mitigate) and deciding platform-vs-application responsibility; [5] describes rebuilding configuration infrastructure for policy-compliant rollouts, audit trails, two-party approvals, and safe autonomous release. — When Everyone Can Code, Who Owns Production? (SF); The More Configuration Changes, The More It Stays The Same (NYC)
- **AI as an operator and incident responder**: [3] describes building an observability MCP server so agents can test hypotheses against production telemetry; [6] describes AI as a teammate that correlates signals and surfaces remediations during paging; [7] describes candid experience using LLMs directly on production incidents, including failures. — Making Production Legible to Agents: Lessons From Building an Observability MCP (SF); Are We All on the Same Page? Let’s Fix That - With AI Assistance (LDN); Can Claude Fix Itself? Using LLMs for Incident Response (LDN)

**Lenses**
- Staff: Staff engineers get concrete design guidance: MCP tool/schema design for agent-legible telemetry [3], configuration and rollout infrastructure at trillions of evaluations per day [5], and lifecycle patterns for deploying and mitigating AI-generated changes [4].
- Architect: Architects must reckon with non-deterministic behavior entering the production control plane [1], decide which production responsibilities live in platform abstractions versus applications [4], and design configuration systems that remain policy-compliant under agentic velocity [5].
- Director: Directors face ownership and cost questions: where production responsibility sits as more people and agents ship code [4], how to structure teams and incident routing so the right people mobilize [6], and the risk of organizational drift and bill shock repeating the cloud transition at AI speed [1].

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

## 22. Architecture Under Hypergrowth  ·  13 sessions (SF 6, LDN 7)

Area: **Architecture at Scale**

*Your architecture that worked at one product, one market, and predictable traffic is now the constraint on the business — how do you evolve it without stopping the company?*

These sessions describe what happens when business growth — more customers, more products, more countries, more traffic — outpaces the architectural assumptions a system was built on ([1], [5], [7], [11]). They cover the spectrum from emergency scaling under pressure ([1]) to deliberate multi-year platform and migration programs ([4], [10], [11], [13]), and the organisational and governance structures that make evolution possible ([6], [9]). This matters now because hypergrowth, regulatory expansion, AI-driven unpredictable load and multicloud sprawl are forcing architecture decisions that can no longer be deferred.

Nearby: Resilience Under Load, ML Inference Infrastructure, Organizational AI Readiness

**Sessions**
- One-to-Many Products, One-to-Many Countries: Scaling Nubank to 127 Million Customers (LDN)
- Architecting Nubank's Global Financial Infrastructure (SF)
- From DVDs to Global Streaming: How Netflix’s Commerce Architecture Actually Evolved (LDN)
- Scaling the Unknown: How monday.com Built Performance Guardrails for AI and Custom Apps (LDN)
- Game Time: How to (Unsuccessfully) 10x in a Week & (Successfully) 10x in a Year (SF)
- Building a Migration Platform: Moving 100+ Netflix RDBMS Workloads to Aurora PostgreSQL (SF)
- Stop Fighting the Remodel: API Design for Models That Outgrew Their Boundaries (SF)
- Evolving Wise Architecture to Power a Global Account (LDN)
- Modernising Retail at Scale: Architecting a Cloud‑to‑Edge Platform for a Global Enterprise (LDN)
- Transitioning From a Startup to a Mature Platform (SF)
- Managing Asynchronous APIs at Scale (LDN)
- Your Multicloud Strategy Is a Product Problem - Treat It Like One (LDN)
- APIs That Can't Afford to Be Wrong: Lessons from Moving Money (SF)

**Approaches**
- **Incremental evolution of existing systems**: Pragmatic, iterative change rather than clean redesign: evolving commerce architecture through inflection points ([7]), deciding when to 'remodel' domain abstractions ([5]), refactoring service boundaries to fight coupling ([8]), and knowing when startup-era patterns must change ([6]). — Game Time: How to (Unsuccessfully) 10x in a Week & (Successfully) 10x in a Year (SF); Stop Fighting the Remodel: API Design for Models That Outgrew Their Boundaries (SF); Transitioning From a Startup to a Mature Platform (SF); From DVDs to Global Streaming: How Netflix’s Commerce Architecture Actually Evolved (LDN); Evolving Wise Architecture to Power a Global Account (LDN)
- **Platform-as-product and golden paths**: Turning repeated engineering work into reusable internal capabilities: a migration platform with standardized workflows and escape hatches ([4]), platform capabilities offered as products with opinionated golden paths ([11]), shared platform principles across domains and edge ([10]), performance guardrails built into the platform ([12]), and treating multicloud as a product with a roadmap ([13]). — Building a Migration Platform: Moving 100+ Netflix RDBMS Workloads to Aurora PostgreSQL (SF); Modernising Retail at Scale: Architecting a Cloud‑to‑Edge Platform for a Global Enterprise (LDN); One-to-Many Products, One-to-Many Countries: Scaling Nubank to 127 Million Customers (LDN); Scaling the Unknown: How monday.com Built Performance Guardrails for AI and Custom Apps (LDN); Your Multicloud Strategy Is a Product Problem - Treat It Like One (LDN)
- **Governance and standards for distributed systems**: Imposing discipline where teams can't rely on word-of-mouth: AsyncAPI, CloudEvents and schema registries for discovery and safe evolution of event-driven systems ([9]), and API design principles like idempotency, reconciliation and edge-case-first design for high-stakes integrations ([2]). — APIs That Can't Afford to Be Wrong: Lessons from Moving Money (SF); Managing Asynchronous APIs at Scale (LDN)
- **Scaling under hard constraints**: Architecting for extreme scale and availability where failure is expensive: zero-downtime designs and socio-technical trade-offs at massive transactional volume ([3]), and playbooks for metrics-driven scaling when growth arrives overnight ([1]). — Game Time: How to (Unsuccessfully) 10x in a Week & (Successfully) 10x in a Year (SF); Architecting Nubank's Global Financial Infrastructure (SF)

**Lenses**
- Staff: Concrete patterns for evolving live systems — migration tooling, decoupling red flags, idempotent APIs, guardrails — that you can apply without stopping the business ([2], [4], [8], [12]).
- Architect: How to reason about service and domain boundaries as products multiply, and the trade-offs between coupling, platform consistency, and team autonomy ([5], [8], [10], [11]).
- Director: How to sequence high-risk platform change across hundreds of stakeholders, minimise team churn, control cloud cost, and decide when organisational change must accompany architectural change ([3], [4], [6], [13]).

## 23. Resilience Under Load  ·  11 sessions (SF 4, LDN 7)

Area: **Architecture at Scale**

*How do we keep small failures from becoming outages while still shipping changes at speed?*

These sessions describe the problem of operating highly visible, always-on systems where failure is a certainty, not an anomaly. They cover designing critical paths and layered defenses [1][9], preventing small failures from cascading [3][10], surviving overload and grey failures [3][5][9], and the organizational side: deployment freezes, incident severity, governance, and regulatory-driven resilience [2][4][7][11]. The theme matters now because regulators are scrutinizing cloud concentration [7], traffic spikes and automated agents stress platforms [9], and blanket risk controls like deployment freezes create their own failure modes [2].

Nearby: Architecture Under Hypergrowth, Production Ops in AI Era, Rebuilding the Software Stack

**Sessions**
- Critical Path: Nine Reliability Patterns from Processing 350 Million Payments a Day (SF)
- The Freeze Paradox: Why Stopping Deployments Doesn't Stop Failures (SF)
- Understanding Progressive Collapse: How To Avoid A Cascading Failure (LDN)
- Shielding the Core: Architecting Resilience with Multi-Layer Defenses (LDN)
- Saturation: How Your Software Will Fail at Scale (SF)
- From Fan-Out to Fast: Sub-100ms API Design in Distributed Systems (LDN)
- How To Run on Three Clouds at Once, and When Not To (LDN)
- How to Find Resilience Bugs in Systems that Don't Exist (LDN)
- Keeping the Nation On-Air: How We Think About Resilience at the BBC (LDN)
- Why Governance Matters: The Key to Reducing Risk Without Slowing Down (LDN)
- What Is Incident Severity, but a Lie Agreed Upon? (SF)

**Approaches**
- **Architect the critical path and contain failure domains**: [1] describes nine patterns for a deliberately designed critical path across faults, capacity, and change; [10] describes three techniques to stop progressive collapse so small failures stay small; [8] describes the BBC's architecture for always-on services. — Critical Path: Nine Reliability Patterns from Processing 350 Million Payments a Day (SF); Keeping the Nation On-Air: How We Think About Resilience at the BBC (LDN); Understanding Progressive Collapse: How To Avoid A Cascading Failure (LDN)
- **Layered load shedding and latency engineering**: [9] describes multi-layer shielding — edge caching, admission control, rate limiting, and containment — to survive traffic stampedes; [5] describes latency budgets, bulkheads, circuit breakers, and idempotency to keep tail latency predictable under fan-out. — From Fan-Out to Fast: Sub-100ms API Design in Distributed Systems (LDN); Shielding the Core: Architecting Resilience with Multi-Layer Defenses (LDN)
- **Risk-based change management instead of blanket controls**: [2] describes replacing deployment freezes with service-aware risk controls, confidence scores, and canary rollouts; [11] describes governance as automated policy and clear expectations rather than red tape. — The Freeze Paradox: Why Stopping Deployments Doesn't Stop Failures (SF); Why Governance Matters: The Key to Reducing Risk Without Slowing Down (LDN)
- **Regulatory- and market-driven resilience architecture**: [7] describes an active/active/active multi-cloud architecture built in response to cloud concentration risk, and how it had to be re-evaluated for a new market. — How To Run on Three Clouds at Once, and When Not To (LDN)
- **Incident operations and organizational sense-making**: [3] explores saturation and preparing for overload; [4] examines how incident severity classifications mislead organizations and how to find ones that work. — Saturation: How Your Software Will Fail at Scale (SF); What Is Incident Severity, but a Lie Agreed Upon? (SF)

**Lenses**
- Staff: Concrete patterns for day-to-day design: latency budgets, bulkheads, admission control, and staged rollouts that keep p99 and failure blast radius bounded [1][5][9][10].
- Architect: Structural tradeoffs between centralized critical paths and layered defenses, cloud-agnostic vs. hosted services, and designing so small failures stay small [1][7][9][10].
- Director: Organizational risk and cost: replacing deployment freezes with risk-based controls, governance that doesn't slow teams, regulatory pressure on cloud concentration, and incident processes that actually work [2][4][7][11].

## 24. Observability at Scale  ·  6 sessions (SF 1, LDN 5)

Area: **Architecture at Scale**

*Where should telemetry live, who pays for it, and how do you get signal that actually finds the bottleneck?*

These sessions describe different facets of the observability problem at production scale: how to collect telemetry (self-hosted vs SaaS, in-customer-VPC data planes), how to sample and instrument it affordably, and how to connect siloed signals into end-to-end answers. They matter now because distributed, event-driven and multi-tenant architectures have outgrown dashboards and per-system metrics, while SaaS observability costs push teams toward self-hosting. Together they describe a spectrum from raw hardware counters to knowledge graphs.

Nearby: Production Ops in AI Era, Resilience Under Load, Architecture Under Hypergrowth

**Sessions**
- Wrangling Telemetry at Scale: A Guide to Self-Hosted Observability (LDN)
- Ontology‐Driven Observability: Building the E2E Knowledge Graph at Netflix Scale (LDN)
- Uncorking Queueing Bottlenecks with OpenTelemetry (LDN)
- How Eve Online Leverages Head Based Sampling to Observe "Fun" (LDN)
- Notes From 300 Installs Inside Someone Else's Cloud (SF)
- Understanding and Tuning System Performance with CPU Hardware Counters (LDN)

**Approaches**
- **Self-hosted / in-customer infrastructure**: [1] describes running a storage/query data plane inside customers' VPCs and the operational reality of deploying software you can't log into; [6] describes building and operating your own self-hosted observability stack when SaaS bills and limits run out of road. — Notes From 300 Installs Inside Someone Else's Cloud (SF); Wrangling Telemetry at Scale: A Guide to Self-Hosted Observability (LDN)
- **End-to-end correlation via graphs and tracing**: [3] describes building an ontology-driven knowledge graph unifying client telemetry, logs, traces and infra metrics to answer 'which layer caused this regression'; [4] describes using OpenTelemetry distributed tracing to connect producers and consumers in asynchronous queue-based systems. — Ontology‐Driven Observability: Building the E2E Knowledge Graph at Netflix Scale (LDN); Uncorking Queueing Bottlenecks with OpenTelemetry (LDN)
- **Cost-aware sampling and low-level instrumentation**: [2] describes 100% head-based sampling with dynamic/deterministic techniques and EMA to observe 'fun' affordably; [5] describes using CPU hardware counters (via Prometheus, Perf, etc.) for a detailed view of system performance. — How Eve Online Leverages Head Based Sampling to Observe "Fun" (LDN); Understanding and Tuning System Performance with CPU Hardware Counters (LDN)

**Lenses**
- Staff: How telemetry is actually built and deployed — from CPU counters [5] and OTel instrumentation [4] to running data planes you can't log into [1].
- Architect: Structural tradeoffs: split control/data planes [1], unified ontologies vs siloed signals [3], sampling vs full capture [2], self-host vs SaaS [6].
- Director: Cost and risk of the observability stack itself: SaaS bills and auditor pressure [6], vendor-hosted-in-customer-cloud support burden [1], and the cultural change required to make tracing stick [4].

## 25. Streamhouse & Real-Time Data  ·  15 sessions (SF 6, LDN 9)

Area: **Data Infrastructure**

*Your batch lake, your streaming pipeline, and your serving layer are three copies of the same truth — and AI workloads are making the latency gap between them untenable.*

This group is about the convergence of data infrastructure: table formats, streaming engines, and query systems that were once separate stacks are being merged so a single copy of data serves batch ETL, millisecond-latency serving, and AI workloads [1][4][13]. The drivers are operational debt from duplicated data and fractured truth across systems [13], and new latency demands from AI agents and ML pipelines [4][8][14]. A second thread is raw performance engineering—making the data path to CPUs and GPUs fast enough that consolidation doesn't cost throughput [2][10][12][14][15]. For leaders, this is a platform-strategy question: which systems to consolidate, what consistency and latency guarantees to promise, and what it costs to maintain.

Nearby: LLM Serving at Scale, ML Inference Infrastructure, Agent Platform Architecture

**Sessions**
- Building a StreamHouse: Turning Kafka Streams into a Millisecond Query Layer (SF)
- One Does Not Simply Add Synchronous Writes - Bridging Batch and Real Time with Apache Iceberg (SF)
- The Rise of the Streamhouse: Idea, Trade-Offs, and Evolution (LDN)
- Apache Spark: Structured Streaming Real-Time Mode (SF)
- Looking Under the Hood: Data Processing Systems Performance Tricks (and How to Apply Them to Your Code) (LDN)
- Chronon - Mixed-Workload Data Processing Framework (LDN)
- Iceberg V4: The Next Chapter in Table Formats (SF)
- Building an AI Ready Global Scale Data Platform (LDN)
- From S3 to GPU in One Copy: Rethinking Data Loading for ML Training (LDN)
- Not Just I/O: Using Async/Await for Computational Scheduling (LDN)
- Building a Data Platform with AI (SF)
- Vector Search on Columnar Storage (LDN)
- Breaking Down the Walls to Python & Big Data + AI Performance with Transpilation and LLMs (SF)
- Multi-Cloud Distributed databases for Agentic AI (LDN)
- Introducing Tansu.io -- Rethinking Kafka for Lean Operations (LDN)

**Approaches**
- **Consolidate on open table formats as the source of truth**: Iceberg (and Delta) as the canonical store: V4 extends the spec toward AI/search workloads [5]; Datadog redesigned a batch platform around Iceberg snapshots to support synchronous operational edits [6]; Tansu writes Kafka topics directly into table formats to connect streaming and analytics [9]. — Iceberg V4: The Next Chapter in Table Formats (SF); One Does Not Simply Add Synchronous Writes - Bridging Batch and Real Time with Apache Iceberg (SF); Introducing Tansu.io -- Rethinking Kafka for Lean Operations (LDN)
- **Extend one engine across latency tiers**: Rather than separate batch and streaming systems, treat freshness as a tier: Spark Real-time Mode brings millisecond latency into Spark [1]; Lightning Table makes Kafka the durable truth with recomputable serving state [4]; the Streamhouse models real-time as hot/warm/cold SLAs over one table-centric copy [13]. — Apache Spark: Structured Streaming Real-Time Mode (SF); Building a StreamHouse: Turning Kafka Streams into a Millisecond Query Layer (SF); The Rise of the Streamhouse: Idea, Trade-Offs, and Evolution (LDN)
- **Mixed-workload abstractions and global AI-ready platforms**: Higher-level platforms that hide batch/stream/serving plumbing behind one API (Chronon for features and metrics) [8], or span regions, clouds, and storage paradigms for AI workloads [7][11]. — Building an AI Ready Global Scale Data Platform (LDN); Chronon - Mixed-Workload Data Processing Framework (LDN); Multi-Cloud Distributed databases for Agentic AI (LDN)
- **Low-level performance engineering of the data path**: Making consolidated systems fast: CPU-level tricks in data systems [10], async/await as a scheduling model for query execution [12], single-copy S3-to-GPU loading via a new columnar format [14], LLM-assisted transpilation of Python UDFs [2], and vector search on columnar storage [15]. — Breaking Down the Walls to Python & Big Data + AI Performance with Transpilation and LLMs (SF); Looking Under the Hood: Data Processing Systems Performance Tricks (and How to Apply Them to Your Code) (LDN); Not Just I/O: Using Async/Await for Computational Scheduling (LDN); From S3 to GPU in One Copy: Rethinking Data Loading for ML Training (LDN); Vector Search on Columnar Storage (LDN)

**Lenses**
- Staff: This is where the internals you'll own are heading: latency-tiered engines [1][4], table-format snapshot semantics [6], and CPU/GPU-level data-path engineering [10][12][14].
- Architect: The core tradeoff is one copy of data with tiered freshness vs. purpose-built systems per workload—consistency guarantees, state placement, and tier boundaries are the decisions that stick [4][13][15].
- Director: Consolidation promises lower operational overhead and less duplicated storage, but requires betting on evolving specs (Iceberg V4), new formats, and migration risk across production systems [5][6][9][13].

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

## 27. Rebuilding the Software Stack  ·  10 sessions (SF 1, LDN 9)

Area: **Foundations & Skills**

*When the layers we inherited — memory-unsafe runtimes, centralized clouds, fragile supply chains — become the bottleneck, how do we replace them without rewriting everything?*

This group is about the unglamorous substrate beneath application code: instruction sets, bootloaders, dependency graphs, runtimes, and hosting models. Several sessions describe retrofitting safety or performance onto existing systems rather than rewriting ([3], [4]), while others argue for restructuring foundations entirely ([5], [9]). A second thread is trust and control over what we ship and where it runs—supply chain visibility ([1], [6], [8]) and sovereignty from US cloud dependence ([2]). It matters now because memory-safety mandates, the EU Cyber Resilience Act, and geopolitical shifts are turning these foundations into board-level compliance and risk topics.

Nearby: Resilience Under Load, Agent-Native Platform Design, Architecture Under Hypergrowth

**Sessions**
- Building on Bedrock: A Security Philosophy from Bootloader to Runtime (LDN)
- Engineering for the Long Haul: Operating Open Source at Scale (LDN)
- From Chaos to Clarity: Modern SBOM Practices That Actually Work (LDN)
- The Men in Black Know What's in Your JavaScript and How to Fix it! (SF)
- Adopting Memory-Safety and Fine-Grained Compartmentalisation With CHERI (LDN)
- Spritely: Infrastructure for the Future of the Internet (LDN)
- A Deterministic Simulation Testing (DST) Journey: From WASM in Go to State Machines in Rust (LDN)
- Mitigating Geopolitical Risks with Local-First Software and atproto (LDN)
- Automatically Retrofitting JIT Compilers (LDN)
- Use<’lifetimes> For<’what> (LDN)

**Approaches**
- **Retrofit safety/performance onto existing code**: [3] describes CHERI achieving memory safety for existing C/C++ with a recompile plus hardware support, framed as far cheaper than rewriting in Rust; [4] describes automatically deriving JIT compilers from standard C interpreters so performance work tracks the language's own implementation instead of hand-maintained forks. — Adopting Memory-Safety and Fine-Grained Compartmentalisation With CHERI (LDN); Automatically Retrofitting JIT Compilers (LDN)
- **Supply chain transparency and lifecycle management**: [1] describes generating SBOMs with CycloneDX/Syft to spot vulnerable dependencies; [6] describes a practical SBOM strategy including lifecycle management and Cyber Resilience Act readiness; [8] describes extending the life of open-source past upstream end-of-life via rebootless patching and enterprise support. — The Men in Black Know What's in Your JavaScript and How to Fix it! (SF); From Chaos to Clarity: Modern SBOM Practices That Actually Work (LDN); Engineering for the Long Haul: Operating Open Source at Scale (LDN)
- **Decentralize and reduce provider lock-in**: [2] describes local-first software and atproto as routes to easy provider switching for geopolitical resilience; [9] describes Spritely's actor-model and object-capability stack to make secure peer-to-peer apps the default. — Mitigating Geopolitical Risks with Local-First Software and atproto (LDN); Spritely: Infrastructure for the Future of the Internet (LDN)
- **Rethink the layer stack and verify it**: [5] describes a philosophy of stripping back bootloader/kernel/driver layers for security and velocity; [7] describes deterministic simulation testing to find concurrency and failure bugs before production. — Building on Bedrock: A Security Philosophy from Bootloader to Runtime (LDN); A Deterministic Simulation Testing (DST) Journey: From WASM in Go to State Machines in Rust (LDN)

**Lenses**
- Staff: Concrete techniques to adopt or evaluate: SBOM tooling [1][6], deterministic simulation testing [7], advanced Rust lifetimes [10], and hardware memory safety [3].
- Architect: Foundational tradeoffs—retrofit vs. rewrite [3][4], centralized vs. decentralized structure [2][9], and which layers to simplify [5]—shape systems for a decade.
- Director: These are cost, compliance and risk decisions: Cyber Resilience Act exposure [6], EOL open-source support spend [8], cloud/geopolitical dependency [2], and rewrite-vs-retrofit budget math [3].

## 28. AI-Era Developer Skills  ·  5 sessions (SF 1, LDN 4)

Area: **Foundations & Skills**

*AI is changing who builds software, what we trust, and how we keep our skills relevant — and our teams aren't ready.*

These sessions describe a moment of rapid AI-driven change in developer tooling, skills, and identity: mass adoption of tools engineers don't fully trust [4], new builders who never write code by hand [5], and pressure to demonstrate immediate skills in tools whose configs change constantly [1][3]. [2] zooms out to ask why ideas keep cycling and why we're working harder despite AI supposedly doing the work. Together they describe the human and organisational side of the AI transition — learning, expertise, tooling, and the future of developer jobs — rather than any specific AI technique.

Nearby: AI-Era Engineering Organizations, Staff+ Influence & Strategy, AI Delivery Pipelines

**Sessions**
- Learning Out Loud (Under Near-Existential Pressure) (SF)
- Learning Out Loud (Under Near-Existential Pressure) (LDN)
- Panel: Who Builds the Frontend Now? (And What Breaks When They Do) (LDN)
- Tools That Enable the Next 1B Developers (LDN)
- The Free-Lunch Guide to Idea Circularity (LDN)

**Approaches**
- **Personal learning practices under pressure**: Reframing failure as practice rounds, shifting identity from 'knower' to 'learner', and using mediocrity as an invitation to group learning [1][3]. — Learning Out Loud (Under Near-Existential Pressure) (SF); Learning Out Loud (Under Near-Existential Pressure) (LDN)
- **Ground-truthing the hype with production data**: Practitioners from platform, observability, consultancy and mobile backgrounds compare what's actually changing in error patterns, deployment data and client expectations versus noise [4]. — Panel: Who Builds the Frontend Now? (And What Breaks When They Do) (LDN)
- **Rebuilding platforms and tooling for new builders**: Adapting dev tooling, architecture, security and platforms to serve millions of developers who never wrote code by hand [5]. — Tools That Enable the Next 1B Developers (LDN)
- **Macro/industry-level analysis**: Connecting interest rates, venture capital, ahead-of-time compilation and the 'AI hangover' to explain why technologies over-promise and why developer work feels harder [2]. — The Free-Lunch Guide to Idea Circularity (LDN)

**Lenses**
- Staff: Your identity shifts from 'knower' to 'learner' [1][3], and your value moves toward debugging, architectural judgement and reviewing code you didn't write [4].
- Architect: Architecture becomes a moat when AI can scaffold an app in a week [4], and platforms, security and frameworks must be redesigned for non-traditional builders [5].
- Director: You're hiring harder-to-find juniors with weaker debugging skills [4], absorbing delivery-stability risk from untrusted AI tools [4], and deciding where to invest training and platform changes for a vastly larger, less experienced developer population [5].

## Companies (most sessions first)

Netflix 11, LinkedIn 8, OpenAI 6, Databricks 5, DoorDash 5, Datadog 4, Google 4, Meta 4, Antithesis 3, BBC 3, Doubleword 3, Google Cloud 3, Imprint 3, Klaviyo 3, Lucidic AI 3, Sonar 3, Spotify 3, Tessl 3, Unblocked 3, Adobe Photoshop 2, Airbnb 2, Anthropic 2, Baseten 2, Booking.com 2, Duolingo 2
