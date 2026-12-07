# Theme review — 18 themes, generated 2026-12-06

Model gemini-3.5-flash. Sessions listed most typical first; ⚠ marks ones the model thinks don't belong.

## 0. Durable Agent Runtimes  ·  20 sessions (BOS 8, SF 7, NYC 5)

Area: **Agent Core Systems**

*Moving AI agents from fragile local prototypes to reliable stateful and observable enterprise systems.*

As engineering teams transition from single-prompt prototypes to autonomous AI agents, standard stateless web microservices breakdown under complex long-running workflows and memory requirements. Operationalizing agents requires substrate primitives including durable runtimes, single-writer control planes, structured memory layers, and deterministic governance backstops. Scaling these systems forces leaders to rethink distributed compute infrastructure, harness optimization, open standards, and builder-centric organizational structures.

Nearby: Continuous Agent Evaluation, Context Engineering & Routing, Production Operations Guardrails

**Sessions**
- The Agent Harness: Control Planes, Invariants, and Approval Boundaries for Production AI Agents (BOS)
- Beyond Sandboxes: Architecting Durable Runtimes for AI Agents (BOS)
- Building Agents for Production: Lessons from a LangChain SRE Agent in Production (NYC)
- Actors for Agents: Patterns for Production AI (BOS)
- Data-Driven Optimization of AI Agents: From Hand-Tuned Harnesses to Model-Harness Co-Training (SF)
- Adaptive Systems in Production: What Recommendation Systems Can Teach Us About Agents (SF)
- Your Agents Have Amnesia: Lessons from Building a Memory Layer for Multi-Agent Systems (SF)
- Batch Intelligence at Scale: Cost-Efficient Multi-Agent LLM Workflows with Built-In Resilience (BOS)
- Bring AI Agents to Millions of People Where They Already Text (SF)
- From Retrieval to Reasoning: Building Production-Ready Agentic AI Systems with Knowledge Graphs (BOS)
- Beyond the Prototype: Scaling Framework Agnostic AI Agent Infrastructure with Ray (BOS)
- How AI Reshapes Organizations: Lessons from Enterprise Adoption (NYC)
- Dreams on Paper: How Agents Learn from Experience (SF)
- Session-Tenant Compute & Sandbox Density with AX & Substrate (NYC)
- Builder-Driven Development: Rebuilding the Organization Around the Builder (SF)
- From Models to Agents: Building Context-Aware Consumer AI at Scale at DoorDash (BOS)
- Navigating Agentic Standards: What to Build On Now and What to Watch (NYC)
- Making Production Legible to Agents: Lessons From Building an Observability MCP (SF)
- Decision Models in Agentic Architectures: From Production to Agent Skills (BOS)
- The Art of Knowing: A Memory Layer for Agents and Product (NYC)

**Approaches**
- **Durable Runtime and Actor State Orchestration**: Teams use actor models, durable execution graphs, single-writer control planes, and session hibernation to manage stateful long-running agent execution across system failures. — Actors for Agents: Patterns for Production AI (BOS); The Agent Harness: Control Planes, Invariants, and Approval Boundaries for Production AI Agents (BOS); Beyond Sandboxes: Architecting Durable Runtimes for AI Agents (BOS); Session-Tenant Compute & Sandbox Density with AX & Substrate (NYC)
- **Unified Memory and Knowledge Architecture**: Systems integrate vector, relational, and graph data into centralized knowledge layers to persist context, extract skills from traces, and share state across agents and users. — From Retrieval to Reasoning: Building Production-Ready Agentic AI Systems with Knowledge Graphs (BOS); Dreams on Paper: How Agents Learn from Experience (SF); Your Agents Have Amnesia: Lessons from Building a Memory Layer for Multi-Agent Systems (SF); The Art of Knowing: A Memory Layer for Agents and Product (NYC)
- **Hybrid Guardrails and Harness Optimization**: Architectures couple probabilistic LLMs with deterministic rule engines, observability protocols, and data-driven harness co-training to enforce predictable behavior. — Decision Models in Agentic Architectures: From Production to Agent Skills (BOS); Data-Driven Optimization of AI Agents: From Hand-Tuned Harnesses to Model-Harness Co-Training (SF); Making Production Legible to Agents: Lessons From Building an Observability MCP (SF); Building Agents for Production: Lessons from a LangChain SRE Agent in Production (NYC); Navigating Agentic Standards: What to Build On Now and What to Watch (NYC)
- **Specialized Execution and Workload Routing**: Platforms leverage distributed engines, batch offline scheduling, multi-channel messaging endpoints, and recommendation feedback to balance latency, cost, and throughput. — Batch Intelligence at Scale: Cost-Efficient Multi-Agent LLM Workflows with Built-In Resilience (BOS); Beyond the Prototype: Scaling Framework Agnostic AI Agent Infrastructure with Ray (BOS); From Models to Agents: Building Context-Aware Consumer AI at Scale at DoorDash (BOS); Adaptive Systems in Production: What Recommendation Systems Can Teach Us About Agents (SF); Bring AI Agents to Millions of People Where They Already Text (SF)
- **Organizational Restructuring for Agentic Workflows**: Organizations align development processes and team roles around builder-led experimentation and deep integration of autonomous agents into enterprise operations. — Builder-Driven Development: Rebuilding the Organization Around the Builder (SF); How AI Reshapes Organizations: Lessons from Enterprise Adoption (NYC)

**Lenses**
- Staff: Staff engineers learn how to replace fragile prompt chains with actor supervision trees, structural read/write splits, and telemetry-backed memory primitives.
- Architect: Architects learn how to design decoupled runtime layers combining durable execution graphs, multi-tier memory stores, and deterministic decision engines.
- Director: Directors learn how to reorganize teams around builder-driven development, manage inference and compute costs through model routing and sandbox density, and govern operational risk.

## 1. Continuous Agent Evaluation  ·  14 sessions (BOS 4, SF 4, NYC 6)

Area: **Agent Core Systems**

*Moving AI agents from fragile proof-of-concepts to reliable, safe, and evaluable enterprise production systems.*

Enterprise teams face major engineering challenges when transitioning multi-turn AI agents from internal demos into customer-facing production systems [1, 5, 10]. Traditional software testing and alerting fail to detect non-deterministic agent failures, safety vulnerabilities, and silent errors [5, 6, 7]. To address this, organizations are constructing specialized multi-agent architectures, continuous evaluation harnesses, and runtime governance platforms [2, 4, 11, 12, 13].

Nearby: Durable Agent Runtimes, Context Engineering & Routing, Production Operations Guardrails

**Sessions**
- Skills, Memory, or Fine-Tuning? The Engineering Loop Behind Production Agents (SF)
- Building Reusable Evaluation Frameworks for Agentic AI Products (BOS)
- Simulating the Universe, 100 Times Over: Engineering Highly- Concurrent Agent Testing (SF)
- From AI Agent Demo to Production: Automated Testing and Evaluation (BOS)
- From Signal To Impact: The Eval Loop Behind Doordash’s Agentic Ordering System (NYC)
- How Airbnb Guardrailed Its AI Customer Support Agent (SF)
- From Intent to Enforcement: Open-Source Evaluation and Governance for AI AgentsPresentation (NYC)
- Be Your Toughest Customer: Shipping Collaborative Agents Twice, to Our Own Org and to Lawyers (NYC)
- Agent Evals Your Whole Org Can Write and Keep Running (NYC)
- Multi-Agent Patterns from Spotify’s AI Powered Advertising Platform (BOS)
- Building an AgentOps Stack for Financial Services (NYC)
- Klaviyo Customer Agent: Building Bi-Directional Conversational Commerce at Scale (BOS)
- Silent Agent Failures: Detect and Fix Them Before Your Customers Notice (SF)
- Stop Babysitting Your Agents: Running AI Workflows in Parallel (NYC)

**Approaches**
- **Continuous Evaluation and Simulation Harnesses**: Teams build automated multi-turn simulators, offline dataset generators, and evaluators combining LLM-as-judge with rules and human calibration to test non-deterministic agents before and after launch [1, 2, 7, 9, 13]. — From AI Agent Demo to Production: Automated Testing and Evaluation (BOS); Building Reusable Evaluation Frameworks for Agentic AI Products (BOS); Simulating the Universe, 100 Times Over: Engineering Highly- Concurrent Agent Testing (SF); Agent Evals Your Whole Org Can Write and Keep Running (NYC); From Signal To Impact: The Eval Loop Behind Doordash’s Agentic Ordering System (NYC)
- **Layered Safety Guardrails and Policy Governance**: Engineers deploy input sanitization, multi-turn message history pruning, fine-tuned classifiers, and platform-level open specifications to enforce execution policies at runtime [3, 5, 11, 12]. — Klaviyo Customer Agent: Building Bi-Directional Conversational Commerce at Scale (BOS); How Airbnb Guardrailed Its AI Customer Support Agent (SF); Building an AgentOps Stack for Financial Services (NYC); From Intent to Enforcement: Open-Source Evaluation and Governance for AI AgentsPresentation (NYC)
- **Domain-Decomposed Multi-Agent Architectures**: Organizations split monolithic agent systems into specialized multi-agent pipelines with explicit boundaries separating reasoning tasks, data access tools, and deterministic application logic [4, 10, 11]. — Multi-Agent Patterns from Spotify’s AI Powered Advertising Platform (BOS); Be Your Toughest Customer: Shipping Collaborative Agents Twice, to Our Own Org and to Lawyers (NYC); Building an AgentOps Stack for Financial Services (NYC)
- **Systemic Attribution and Systematic Improvement Loops**: Teams use failure classification playbooks to map bad execution traces directly to targeted updates in prompts, skills, context memory, fine-tuning, or tools [6, 8, 10, 13]. — Silent Agent Failures: Detect and Fix Them Before Your Customers Notice (SF); Skills, Memory, or Fine-Tuning? The Engineering Loop Behind Production Agents (SF); Be Your Toughest Customer: Shipping Collaborative Agents Twice, to Our Own Org and to Lawyers (NYC); From Signal To Impact: The Eval Loop Behind Doordash’s Agentic Ordering System (NYC)

**Lenses**
- Staff: Focuses on mapping trace failures to targeted system fixes across prompts, skills, tools, and state memory while building multi-turn simulation tests [6, 8, 13].
- Architect: Focuses on defining multi-agent boundaries, decoupling deterministic logic from LLM reasoning, and standardizing runtime policy specifications [3, 4, 11, 12].
- Director: Focuses on managing governance risk, controlling eval infrastructure cost, and testing agent platforms internally before external deployment [1, 5, 10, 11].

## 2. Context Engineering & Routing  ·  12 sessions (BOS 6, SF 4, NYC 2)

Area: **Agent Core Systems**

*Off-the-shelf AI agents lack the organizational context, reliable controls, and routing infrastructure required for production workloads.*

As organizations move beyond basic LLM prompts, enterprise AI agents frequently fail due to missing domain context, context bloat, non-deterministic outputs, and unmanaged tool sprawl. Solving these issues requires treating context and capability discovery as managed architectural resources using standards like the Model Context Protocol (MCP) and specialized context engines. Engineering teams are building platform layers—spanning semantic tool routers, standardized API connectors, server-side guardrails, and compaction pipelines—to scale safe, autonomous agent execution across their organizations.

Nearby: Durable Agent Runtimes, Continuous Agent Evaluation, Automated Code Verification Harnesses

**Sessions**
- Your Agents Lack Context: Here's How to Fix 'You're absolutely right!"' (SF)
- Building the Context Engine AI Agents Need (BOS)
- Avoiding Prompt Debt & Other Context Failures (SF)
- Solving Context Bloat: Semantic Tool Routing in Multi-Server MCP Environments (BOS)
- Beyond Prompting: Context Engineering for Production-Grade AI (BOS)
- From Demo to Production: Why Agentic AI Systems Fail—and How to Fix Them (BOS)
- Open Source Agentic Inference: Unlocking the Harness with vLLM (NYC)
- Multi-Agent Coding with Omnigent (SF)
- Context Engineering at LinkedIn: How We Built an Organizational Context Layer for AI Agents with MCP (BOS)
- From Consumers to Builders: Turning 200 of our Team into Agent Creators in 2 Weeks (BOS)
- No New Backend: The API Layer Behind 800+ Agent-Built Apps at Duolingo (SF)
- Inside LinkedIn's Kubernetes Ops Agent: Skills, Tools, and Guardrails (NYC)

**Approaches**
- **Organizational Context Engineering & Retrieval**: Synthesizing cross-system institutional knowledge, historical discussions, and permission-scoped data into a unified context layer to prevent hallucinatory or misaligned agent behavior. — Beyond Prompting: Context Engineering for Production-Grade AI (BOS); Building the Context Engine AI Agents Need (BOS); Context Engineering at LinkedIn: How We Built an Organizational Context Layer for AI Agents with MCP (BOS); Avoiding Prompt Debt & Other Context Failures (SF); Your Agents Lack Context: Here's How to Fix 'You're absolutely right!"' (SF)
- **MCP-Based Tool Discovery & Semantic Gateway Routing**: Using Model Context Protocol abstractions and gateway layers to dynamically classify intent and inject only semantically relevant tools into the model context window. — Context Engineering at LinkedIn: How We Built an Organizational Context Layer for AI Agents with MCP (BOS); Solving Context Bloat: Semantic Tool Routing in Multi-Server MCP Environments (BOS); Inside LinkedIn's Kubernetes Ops Agent: Skills, Tools, and Guardrails (NYC)
- **Standardized Platform Contracts & Deterministic Passes**: Providing minimal platform abstractions, predictable API connector patterns, or intermediate structured markups to separate probabilistic reasoning from deterministic code generation. — From Consumers to Builders: Turning 200 of our Team into Agent Creators in 2 Weeks (BOS); From Demo to Production: Why Agentic AI Systems Fail—and How to Fix Them (BOS); No New Backend: The API Layer Behind 800+ Agent-Built Apps at Duolingo (SF)
- **Operational Infrastructure & Server Guardrails**: Deploying server-side execution harnesses, stateful inference servers, rate limits, and approval controls to sustain high-volume agent workloads safely. — Multi-Agent Coding with Omnigent (SF); Inside LinkedIn's Kubernetes Ops Agent: Skills, Tools, and Guardrails (NYC); Open Source Agentic Inference: Unlocking the Harness with vLLM (NYC)

**Lenses**
- Staff: Focuses on designing tool interfaces using MCP, compacting context history, maintaining identity-scoped permissions, and eliminating prompt debt in daily agent workflows.
- Architect: Focuses on evaluating context routing architectures, choosing between custom RAG layers versus lightweight API contracts, and decoupling probabilistic intent generation from deterministic execution.
- Director: Focuses on democratizing safe agent creation across engineering and non-engineering teams, controlling token and inference infrastructure costs, and establishing production guardrails to manage risk.

## 3. Agent Protocols & Tooling  ·  4 sessions (BOS 2, SF 2)

Area: **Agent Core Systems**

*Legacy developer tooling and traditional API designs fall short when autonomous agents become primary developers and system clients.*

As AI agents write code and execute workflows, traditional human-centric developer experience standards are failing [2, 3]. Systems must now accommodate non-human consumers that guess missing context, leading to agent execution errors and high token costs [3, 4]. Engineering organizations must adopt agent-aware protocols, customized workstations, and agent-ready API designs to maintain flow state and execution reliability [1, 2, 4].

Nearby: Context Engineering & Routing, Durable Agent Runtimes, Automated Code Verification Harnesses

**Sessions**
- The Schema Was Never Enough: The World in Protocols (SF)
- Everything I Knew About Developer Experience Is Wrong for Agents (SF)
- Vibecoding your Own Multi-Agent Workstation (BOS)
- RIIIR: Rewrite It In *Idiomatic* Rust (with AI) (BOS)

**Approaches**
- **Custom Agent Workstations**: Engineers build personalized dev environments combining tools like Cursor, Claude Code, and OpenClaw to optimize flow state when working with agents [2]. — Vibecoding your Own Multi-Agent Workstation (BOS)
- **Protocol Extensions and Tooling**: Teams leverage standard protocols like the Agent Client Protocol (ACP) and dependency-based skill installers like Symposium to enforce language-specific idioms [1]. — RIIIR: Rewrite It In *Idiomatic* Rust (with AI) (BOS)
- **Agent-First API and Harness Design**: Teams measure API usability for agents and implement protocol harnesses that pair LLM discretion with plain English workflows instead of relying solely on static schemas [3, 4]. — Everything I Knew About Developer Experience Is Wrong for Agents (SF); The Schema Was Never Enough: The World in Protocols (SF)

**Lenses**
- Staff: Staff engineers must adapt developer environments and client protocols to ensure AI agents produce idiomatic code while preserving flow state [1, 2].
- Architect: Architects must design interfaces and protocol harnesses that move beyond static schemas to reduce agent trial-and-error and token overhead [3, 4].
- Director: Directors need to guide the transition to agent-centric developer tooling while managing token costs, workflow failures, and adoption risks [2, 3, 4].

## 4. Model Interpretability & Inspection  ·  3 sessions (BOS 2, SF 1)

Area: **Agent Core Systems**

*Transitioning autonomous agents and generative AI from fragile demos into production-ready, explainable, and accountable systems.*

Generative AI applications and autonomous agents frequently succeed in controlled demos but suffer from unpredictable decisions, lost structure, and uninformative metrics in production. Technical leaders struggle to decide when models are reliable enough to ship, how to debug autonomous tool selection, and how to maintain governance over agent decisions. Addressing these issues requires decision-driven evaluation frameworks, mechanistic interpretability, and robust deterministic infrastructure to ensure reliability.

Nearby: Continuous Agent Evaluation, Durable Agent Runtimes, Context Engineering & Routing

**Sessions**
- Decision-Driven Evaluation for Generative AI (BOS)
- Opening the Black Box: Critical Explainability for AI Agent Tool Selection with Kiji Inspector (BOS)
- Why Your Document AI Fails in Production — And How to Fix the Infrastructure Underneath It (SF)

**Approaches**
- **Decision-Driven Evaluation**: Establishing offline and online evaluation frameworks that separate content quality from product impact to guide decisions on shipping, pivoting, or investing further. — Decision-Driven Evaluation for Generative AI (BOS)
- **Mechanistic Interpretability**: Applying Sparse Autoencoders, contrastive pairs, and token-level fuzzing to inspect internal model representations and explain why agents select specific tools. — Opening the Black Box: Critical Explainability for AI Agent Tool Selection with Kiji Inspector (BOS)
- **Deterministic Infrastructure and Governance**: Building infrastructure with deterministic processing, embedded audit trails, and confidence-based routing to escalate low-confidence agent decisions. — Why Your Document AI Fails in Production — And How to Fix the Infrastructure Underneath It (SF)

**Lenses**
- Staff: Staff engineers learn practical methodologies like token-level fuzzing and deterministic processing pipelines to diagnose agent tool selection and stabilize document ingestion.
- Architect: Architects gain strategies for structuring evaluation pipelines and governance architectures that balance internal model interpretability with fallback routing infrastructure.
- Director: Directors obtain decision frameworks to evaluate product impact, mitigate risks around autonomous agent actions, and determine when AI systems are ready for production deployment.

## 5. Automated Code Verification Harnesses  ·  16 sessions (BOS 4, SF 8, NYC 4)

Area: **AI-Driven SDLC**

*AI generates code faster than developers can review it, requiring structured harnesses, deterministic context, and automated verification factories.*

The rapid adoption of AI coding agents has shifted the primary engineering bottleneck from code generation to review, governance, and architectural drift. Organizations are adapting by building agent harnesses, centralizing codebase context, and establishing automated verification gates across the software development lifecycle. Successfully scaling this transition requires balancing developer steering, controlling token expenditure across millions of requests, and systematically evaluating agent reliability.

Nearby: Developer AI Adoption Metrics, Engineering Organizational Redesign, Production Operations Guardrails

**Sessions**
- Code is abundant, Confidence is Scarce: What 1K Devs Say about Coding with Agents (SF)
- Make Quality Executable: Verification Gates for Agentic Engineering at Scale (BOS)
- Running Evals on Factories: How to Trust your Software Factory (NYC)
- How To Orchestrate, Govern, and Operate AI Coding Agents (NYC)
- Beyond the Model: Engineering the Agent Harness for Autonomous Software Delivery (SF)
- AI First, Quality Always: Agentic SDLC Adoption Case Study (BOS)
- High-Signal AI Code Review That Adapts to Your Codebase at Scale (NYC)
- You Steer, Agents Execute: Developer-Led Modernization with Agentic AI (SF)
- Trust, but Verify: Delivering Quality with Agentic Workflows (SF)
- The Software Factory: How a Swarm of Open Models Can Out-Code the Frontier (NYC)
- Making AI Reliable in the SDLC: The Role of Deterministic Context at Scale (BOS)
- Building a Safe Software Factory (SF)
- Beyond the Harness: Canvas for AI Agents (BOS)
- Running Software Factory Efficiently at Uber Scale: Holding Agent Spend Steady While Requests Grew 9X (SF)
- How Netflix Retrofitted Its SDLC for AI Coding Agents (SF)
- Features With Futures (SF)

**Approaches**
- **Agent Harnesses and Orchestration Platforms**: Teams construct runtime harnesses, meta-orchestrators, and interactive developer controls to route tasks, sandbox execution, expose tools via model context protocols, and provide human-in-the-loop checkpoints during issue resolution and legacy modernization. — Beyond the Harness: Canvas for AI Agents (BOS); Beyond the Model: Engineering the Agent Harness for Autonomous Software Delivery (SF); You Steer, Agents Execute: Developer-Led Modernization with Agentic AI (SF); How To Orchestrate, Govern, and Operate AI Coding Agents (NYC)
- **Grounding Agents with Deterministic Architectural Context**: Organizations standardize codebases into canonical patterns and build context infrastructure or machine-readable graphs that feed architecture constraints, system dependencies, and repository knowledge directly into agent sessions before code generation. — Make Quality Executable: Verification Gates for Agentic Engineering at Scale (BOS); Making AI Reliable in the SDLC: The Role of Deterministic Context at Scale (BOS); How Netflix Retrofitted Its SDLC for AI Coding Agents (SF)
- **Automated Verification Gates and Multi-Agent Code Review**: Engineers deploy automated software factory layers, property-based simulation environments, and multi-agent review pipelines to evaluate code correctness and architectural alignment before human review or automated merge. — AI First, Quality Always: Agentic SDLC Adoption Case Study (BOS); Make Quality Executable: Verification Gates for Agentic Engineering at Scale (BOS); Building a Safe Software Factory (SF); Code is abundant, Confidence is Scarce: What 1K Devs Say about Coding with Agents (SF); Trust, but Verify: Delivering Quality with Agentic Workflows (SF); High-Signal AI Code Review That Adapts to Your Codebase at Scale (NYC)
- **Software Factory Optimization, Cost Controls, and Evals**: Teams measure and manage operational spend across agent usage terms using prompt caching, context capping, cost-aware model routing, and stateful historical replay evaluations to validate factory configurations. — Running Software Factory Efficiently at Uber Scale: Holding Agent Spend Steady While Requests Grew 9X (SF); Running Evals on Factories: How to Trust your Software Factory (NYC); The Software Factory: How a Swarm of Open Models Can Out-Code the Frontier (NYC)

**Lenses**
- Staff: Design production-grade agent harnesses, construct tool interfaces, build deterministic context models, and author reproducible simulation tests for agentic changes.
- Architect: Define canonical codebase patterns, structure machine-consumable system dependency graphs, and decide between open model swarms versus frontier model execution architectures.
- Director: Establish quality-first SDLC governance, manage enterprise token spend and model routing costs at scale, and restructure review workflows as development moves toward automated software factories.

## 6. Engineering Organizational Redesign  ·  11 sessions (BOS 1, SF 7, NYC 3)

Area: **AI-Driven SDLC**

*AI adoption accelerates output, but without adapting mechanics, processes, and structures, it amplifies existing dysfunctions and bottlenecks.*

Software engineering organizations are rapidly integrating AI tools, driving dramatic increases in code generation while exposing severe operational and structural bottlenecks. Although individual task execution speeds up, overall software delivery often lags due to human review limitations, shifting junior developer growth paths, and legacy SDLC workflows. Technical leaders must evolve organizational capability frameworks, team structures, and verification models to safely harness agentic development. Transforming the organizational substrate determines whether AI adoption scales delivery outcomes or compounds existing technical debt.

Nearby: Developer AI Adoption Metrics, Automated Code Verification Harnesses, Production Operations Guardrails

**Sessions**
- The Future of the Engineering Org (NYC)
- The Five Stages of AI Maturity in Engineering Organizations — Where and Why Teams Get Stuck (BOS)
- How To Kill the Code Review (SF)
- Product Engineering: When code costs nothing, what's next? (SF)
- Building in the AI-First World: Scale Brilliance, Not Bottlenecks (NYC)
- AI Amplifies Everything, Including Your Mess: Lessons from Delivering with AI at Global Scale (SF)
- Reflections on the 2x Initiative at Honeycomb (NYC)
- No More Small Systems, How AI May Bring Large System Problems to Everyone (SF)
- Use AI to Multiply Your Team as a Staff Engineer (SF)
- Growing Engineers in the Era of Agentic Coding (SF)
- Drawing the Rest of the Owl: A Blueprint for Your Software Factory (SF)

**Approaches**
- **Assessing Org Maturity and Capabilities**: Deploying structured maturity models and evaluation frameworks to diagnose organizational readiness, guide capabilities investment, and prevent AI from compounding existing dysfunctions. — The Five Stages of AI Maturity in Engineering Organizations — Where and Why Teams Get Stuck (BOS); Building in the AI-First World: Scale Brilliance, Not Bottlenecks (NYC)
- **Evolving SDLC and Code Verification**: Automating verification through multi-layer trust models and building software factories to relieve human review bottlenecks caused by high-volume AI code generation. — Drawing the Rest of the Owl: A Blueprint for Your Software Factory (SF); How To Kill the Code Review (SF); Product Engineering: When code costs nothing, what's next? (SF)
- **Redesigning Mentorship and Staff Leverage**: Re-anchoring early-career engineer development in agentic interaction mechanics while staff engineers embed judgment into shared tools to multiply team capability. — Growing Engineers in the Era of Agentic Coding (SF); Use AI to Multiply Your Team as a Staff Engineer (SF)
- **Restructuring Engineering Orgs and Substrates**: Adapting org structures, team rituals, and systems architecture to manage high-throughput monorepo workflows and large-system operational scale. — AI Amplifies Everything, Including Your Mess: Lessons from Delivering with AI at Global Scale (SF); No More Small Systems, How AI May Bring Large System Problems to Everyone (SF); The Future of the Engineering Org (NYC); Reflections on the 2x Initiative at Honeycomb (NYC)

**Lenses**
- Staff: Staff engineers must shift from speeding up individual coding tasks to embedding technical judgment directly into shared agents, platform tools, and team workflows.
- Architect: Architects must design software factories and prepare systems architecture to withstand large-system scaling challenges brought by massive spikes in code volume.
- Director: Directors must adapt organizational structures, junior talent pipelines, and capability investment strategies to turn token burn into reliable software delivery.

## 7. Developer AI Adoption Metrics  ·  8 sessions (BOS 2, SF 4, NYC 2)

Area: **AI-Driven SDLC**

*Engineering teams are adopting AI coding tools rapidly, but leaders struggle to turn individual usage into measurable velocity without compounding software debt and runaway costs.*

As AI tools and autonomous agents transition into production infrastructure writing and reviewing code, engineering organizations face friction beyond purchasing tools. Moving faster with AI introduces systemic risks like cognitive, technical, and intent debt, while executive leadership demands clear telemetry beyond developer sentiment to justify AI spend. Engineering leaders must balance human system understanding and verification against scalable governance, token economics, and structured team adoption practices.

Nearby: Engineering Organizational Redesign, Automated Code Verification Harnesses, Production Operations Guardrails

**Sessions**
- Making AI Adoption Work Across an Engineering Team (NYC)
- What 25 Trillion Tokens Reveal About How Developers Actually Adopt AI Agents (BOS)
- Lessons from Building a $100M Product in Six Weeks at OpenAI (SF)
- With Great Tooling Comes Great Responsibilities (NYC)
- Shipping Faster, Understanding Less (SF)
- From Hype to Habit: Conquering AI Adoption at Zoox (BOS)
- Feeling Faster Isn’t a Metric: Measuring AI’s Real Engineering Impact (SF)
- You Can't Read the Code Anymore - Verifying Software in the Age of AI (SF)

**Approaches**
- **Behavioral and Cultural Change Enablement**: Teams treat AI integration as a human behavior change problem, using internal feedback loops, diagnostic frameworks, and structured team routines to move developers up the adoption ladder from chat to agent orchestration. — From Hype to Habit: Conquering AI Adoption at Zoox (BOS); What 25 Trillion Tokens Reveal About How Developers Actually Adopt AI Agents (BOS); Making AI Adoption Work Across an Engineering Team (NYC)
- **Value Telemetry and Cost Control**: Organizations deploy metric dashboards, model routing strategies across open-weight and proprietary models, and guardrails to govern token economics and track ROI against accepted production throughput. — Feeling Faster Isn’t a Metric: Measuring AI’s Real Engineering Impact (SF); Lessons from Building a $100M Product in Six Weeks at OpenAI (SF); With Great Tooling Comes Great Responsibilities (NYC)
- **Behavior-Based Verification and Debt Mitigation**: Engineers shift from reviewing unauthored code diffs to verifying runnable plain-English behavior tests while actively measuring technical, cognitive, and intent debt to maintain human control. — Shipping Faster, Understanding Less (SF); You Can't Read the Code Anymore - Verifying Software in the Age of AI (SF)

**Lenses**
- Staff: Staff engineers must shift their role from authoring code to setting architecture and intent, designing context construction, and evaluating agent outputs via behavioral test frameworks.
- Architect: Architects need to evaluate model-routing strategies, control intent and cognitive debt, and design verification harnesses that keep human comprehension intact as AI agents generate code.
- Director: Directors must treat AI adoption as an organizational behavior change, establish governance and cost-tracking guardrails, and implement telemetry dashboards to prove ROI to executive leadership.

## 8. Autonomous Code Generation Pipelines  ·  3 sessions (SF 1, NYC 2)

Area: **AI-Driven SDLC**

*Traditional pull request workflows fail to maintain intent and control as AI agents automate code generation.*

As AI agents increasingly generate code and manage maintenance tasks, traditional code review practices centered around post-hoc diff summaries are falling short. Engineering organizations are shifting toward automated software factories that transform structured issues directly into verified changes. This transformation requires new mechanisms such as semantic change graphs, versioned review lenses, and deterministic quality gates to maintain governance and intent at scale.

Nearby: Automated Code Verification Harnesses, Engineering Organizational Redesign, Developer AI Adoption Metrics

**Sessions**
- Wait, You're Still Doing PRs? (SF)
- Wait, You're Still Doing PRs? (NYC)
- A Software Factory Build Report: What Worked, What Broke, What I'd Do Again (NYC)

**Approaches**
- **Semantic change graph tracking**: Record change intent, acceptance criteria, and agent execution sessions as structured graph metadata alongside diffs to enforce automated, query-based merge blocks. — Wait, You're Still Doing PRs? (SF); Wait, You're Still Doing PRs? (NYC)
- **Layered software factory automation**: Construct autonomous issue-to-PR pipelines incrementally by pairing deterministic quality gates with versioned review lenses to safely grow factory maturity. — A Software Factory Build Report: What Worked, What Broke, What I'd Do Again (NYC)

**Lenses**
- Staff: Staff engineers must adapt daily practices from writing code manually to constructing precise intent specifications and acceptance criteria that agent pipelines can execute.
- Architect: Architects must design deterministic validation gates and semantic change graphs that query system state to unblock or block automated merges.
- Director: Directors must evaluate operational risks and delivery capabilities as team responsibilities shift from code authoring to governing autonomous software pipelines.

## 9. Disaggregated LLM Inference  ·  11 sessions (BOS 3, SF 4, NYC 4)

Area: **AI Serving Infrastructure**

*Scaling production AI applications requires optimizing KV cache memory, disaggregating inference workloads, and managing real-time pipeline latency.*

As AI features move from research prototypes into high-scale production systems, latency and compute costs become dominant bottlenecks. Modern workloads demand looking beyond raw GPU speed to address context assembly, memory bandwidth constraints, and multi-model streaming coordination across the full critical path. Engineering leaders must adopt disaggregated hardware architectures, smart context engineering, and agent-driven operational tooling to maintain high velocity and strict SLAs.

Nearby: Multi-Tenant AI Platforms, Production Operations Guardrails, Durable Agent Runtimes

**Sessions**
- Serving LLMs at Scale: The Hidden KV Cache Advantage (BOS)
- Building Ultrafast LLM Inference at Scale: Disaggregated Inference across GPUs and Cerebras WSEs​ (SF)
- From Speech Models to Voice Agents (NYC)
- Efficient GPU Agents: Infra for Autonomous LLM Perf Optimization (SF)
- How to Build a Real-Time Voice Agent (SF)
- Make Each Token Count: Compression, Caching, and Retrieval for Production LLM Context (NYC)
- Keeping ChatGPT Fast as AI Development Accelerates (BOS)
- Building Pinterest’s VLM Serving Stack on NVIDIA Dynamo (NYC)
- From Fab To Token - The State Of The Market (BOS)
- Breaking Down the Walls to Python & Big Data + AI Performance with Transpilation and LLMs (SF)
- Bring the Power of On-Device AI to Life with Google AI Edge and Gemma (NYC)

**Approaches**
- **Disaggregated Prefill and Decode Architectures**: Separating parallel, compute-heavy prefill operations from serial, memory-bound decode stages across specialized hardware pools or disaggregated clusters to maximize throughput and minimize time-to-first-token. — Serving LLMs at Scale: The Hidden KV Cache Advantage (BOS); Building Ultrafast LLM Inference at Scale: Disaggregated Inference across GPUs and Cerebras WSEs​ (SF); Building Pinterest’s VLM Serving Stack on NVIDIA Dynamo (NYC)
- **KV Cache and Context Engineering**: Structuring prompts for prefix alignment, compressing context payloads, and implementing cache-aware routing or offloading to improve cache hit rates and lower token overhead. — Serving LLMs at Scale: The Hidden KV Cache Advantage (BOS); Building Pinterest’s VLM Serving Stack on NVIDIA Dynamo (NYC); Make Each Token Count: Compression, Caching, and Retrieval for Production LLM Context (NYC)
- **Multi-Model Streaming Pipelines**: Orchestrating speech-to-text, LLM reasoning, and text-to-speech services with overlapping execution and targeted model co-location to satisfy strict sub-second latency budgets. — How to Build a Real-Time Voice Agent (SF); From Speech Models to Voice Agents (NYC)
- **Agent-Driven Autonomous Performance Tuning**: Deploying autonomous AI agents, automated telemetry pipelines, and dynamic benchmark environments to inspect performance regressions and tune serving configurations without human intervention. — Keeping ChatGPT Fast as AI Development Accelerates (BOS); Efficient GPU Agents: Infra for Autonomous LLM Perf Optimization (SF)

**Lenses**
- Staff: Must design low-latency streaming pipelines, optimize prompt ordering for KV cache alignment, and instrument telemetry across the end-to-end critical path.
- Architect: Must evaluate trade-offs between homogeneous and heterogeneous compute pools, tiered memory architectures, and model co-location versus microservice decomposition.
- Director: Must control infrastructure costs tied to token throughput while establishing SLA-driven autoscaling and automated operational tooling to maintain product development velocity.

## 10. Multi-Tenant AI Platforms  ·  8 sessions (BOS 4, SF 3, NYC 1)

Area: **AI Serving Infrastructure**

*Engineering leaders must consolidate fragmented AI tooling into unified, multi-tenant platforms that control costs and scale real-time inference.*

As enterprise AI adoption expands beyond single-model prototypes, organizations encounter fragmented infrastructure, spiraling compute costs, and redundant developer plumbing [2, 7]. Platform engineering teams are responding by building unified LLM gateways, asynchronous batch processing platforms, and layered agent architectures [1, 2, 6]. Successfully operating these systems requires managing diverse latency regimes, multi-tenancy constraints, and clear boundaries between business logic and model infrastructure [5, 8].

Nearby: Disaggregated LLM Inference, Production Operations Guardrails, Durable Agent Runtimes

**Sessions**
- One Infrastructure, Every Model: How Netflix Scales ML & GenAI (NYC)
- Building GenAI Platform at DoorDash (BOS)
- Failing in Layers: Lessons from Rebuilding Netflix's ML Serving Platform (SF)
- Autonomous Marketing at Klaviyo: Architecting Composer and 1:1 Personalization at Scale (BOS)
- SafeChat: Building AI-Powered Safety Systems at Scale in a Real-Time Marketplace (BOS)
- Why Optimized Application Infrastructure (not just GPUs and LLMs) Can Scale Your AI Investments (SF)
- Inferencing for Enterprises (BOS)
- Inside Asimov: BlackRock’s Platform Architecture for Applied AI at Scale (SF)

**Approaches**
- **Unified Gateways and Agent Scaffolding**: Teams build central LLM and agentic gateways along with standardization templates to centralize request routing, prompt caching, authorization, and streaming protocols across domain teams [2, 6]. — Building GenAI Platform at DoorDash (BOS); Inside Asimov: BlackRock’s Platform Architecture for Applied AI at Scale (SF)
- **Consolidated Multi-Tenant Inference Serving**: Organizations unify diverse real-time synchronous and scheduled batch asynchronous ML/GenAI workloads into consolidated serving platforms to handle multiple latency regimes under one deployment contract [3, 5, 8]. — Inferencing for Enterprises (BOS); Failing in Layers: Lessons from Rebuilding Netflix's ML Serving Platform (SF); One Infrastructure, Every Model: How Netflix Scales ML & GenAI (NYC)
- **Layered Real-Time Moderation and Personalization**: Engineering teams implement multi-layer ML architecture pipelines to balance speed, cost, and accuracy for real-time customer personalization and safety moderation [1, 4]. — Autonomous Marketing at Klaviyo: Architecting Composer and 1:1 Personalization at Scale (BOS); SafeChat: Building AI-Powered Safety Systems at Scale in a Real-Time Marketplace (BOS)
- **Runtime and Data Infrastructure Optimization**: Teams optimize underlying application runtimes and data estate layers to absorb 10-100x agentic traffic surges in place without needing to re-architect existing services [7]. — Why Optimized Application Infrastructure (not just GPUs and LLMs) Can Scale Your AI Investments (SF)

**Lenses**
- Staff: Provides practical techniques for setting up admission control, batch job schedulers, and consistent deployment contracts across synchronous and asynchronous ML serving [2, 5, 8].
- Architect: Offers blueprints for layering data context, intelligence gateways, and specialized agents while maintaining clear operational separation from business logic [1, 2, 6].
- Director: Demonstrates how shared platforms, rate-limiting gateways, and runtime optimizations curb ballooning cloud spend while increasing product team development velocity [2, 7, 8].

## 11. Generative Search & Recommendation  ·  6 sessions (BOS 3, SF 1, NYC 2)

Area: **AI Serving Infrastructure**

*Scaling search and recommendation systems requires balancing deep LLM and embedding representations against real-time production latency budgets.*

Modern personalization and search engines are transitioning from traditional heuristic and multi-stage systems to AI-native architectures using fine-tuned embeddings, LLMs, and deep learning models [1, 2, 3, 4, 6]. Operating these architectures at scale introduces major engineering challenges around scoring large candidate pools under sub-second latency constraints [3, 4, 6]. Technical leaders must navigate choices across serving infrastructure, representation learning, continuous evaluation, and generative slate capabilities to deliver measurable outcomes [1, 2, 6].

Nearby: Multi-Tenant AI Platforms, Disaggregated LLM Inference, Durable Agent Runtimes

**Sessions**
- Scaling LLM-Based Ranking Systems for Latency-Critical Search & Recommendation Workloads (BOS)
- Adaptive Recommenders in the Real World: Inference, Evals, and System Design (BOS)
- The New Architecture for Generative Search and Recommendations (NYC)
- Bridging Retrieval and Ranking: From LLM Embeddings and Graph Features to a GPU-Served DLRM (SF)
- Finetuning Your Embedding Model for Better Search: Learning from Agentic Search at Dell (BOS)
- Audio Processing with Large Language Models (NYC)

**Approaches**
- **GPU-Accelerated Retrieval-as-Ranking**: Scoring candidate pools directly at the retrieval stage using GPU-served Deep Learning Recommendation Models (DLRMs) sharded across document indices [4]. — Bridging Retrieval and Ranking: From LLM Embeddings and Graph Features to a GPU-Served DLRM (SF)
- **Prefill-Only LLM Ranking**: Deploying Large Language Models optimized specifically for prefill-only inference workloads using SGLang to deliver high throughput and low latency during candidate scoring [3]. — Scaling LLM-Based Ranking Systems for Latency-Critical Search & Recommendation Workloads (BOS)
- **Generative Retrieval and Slate Generation**: Tokenizing catalog items into semantic representations to generate direct candidates or complete ordered slates using sequence-aware architectures and persistent consumer memory [6]. — The New Architecture for Generative Search and Recommendations (NYC)
- **Hybrid Embedding Fine-Tuning and Multi-Signal Ranking**: Combining contrastive learning for embedding fine-tuning with multi-signal candidate generation and multi-stage ranking pipelines [1, 2]. — Adaptive Recommenders in the Real World: Inference, Evals, and System Design (BOS); Finetuning Your Embedding Model for Better Search: Learning from Agentic Search at Dell (BOS)

**Lenses**
- Staff: Staff engineers learn concrete execution details for contrastive embedding fine-tuning, SGLang LLM prefill optimization, and GPU serving for deep recommendation models [2, 3, 4].
- Architect: Architects acquire structural blueprints to evaluate trade-offs between generative slate architectures, GPU retrieval-as-ranking, and traditional multi-stage recommendation pipelines under strict latency budgets [3, 4, 6].
- Director: Directors gain strategies for managing the infrastructure cost, evaluation guardrails, and system evolution risks involved in transitioning search and recommendations to AI-native platforms [1, 3].

## 12. Technical Strategy & Alignment  ·  12 sessions (SF 12)

Area: **Leadership & Governance**

*Aligning technical strategy, execution habits, and architectural evolution across growing engineering teams.*

Engineering organizations face immense pressure to execute strategies while scaling systems and navigating complex organizational change [1], [11]. Leaders must balance strategic alignment with daily execution habits, using influence rather than authority to drive cross-boundary initiatives [1], [8], [10]. Navigating growth effectively requires fostering continuous learning, leveraging legacy systems to build technical judgment, and preparing for operational saturation limits [3], [6], [7], [9].

Nearby: Platform Governance & Middleware, Engineering Organizational Redesign, Production Operations Guardrails

**Sessions**
- Scaling Tech by Aligning Humans (SF)
- Legacy as Leverage: How Brownfield Work Builds Technical Judgment (SF)
- Saturation: How Your Software Will Fail at Scale (SF)
- Transitioning From a Startup to a Mature Platform (SF)
- Game Time: How to (Unsuccessfully) 10x in a Week & (Successfully) 10x in a Year (SF)
- Nobody Knows Everything (and That's OK): Building Alignment in Complex, Rapidly Changing Environments (SF)
- Learning What’s Already There: A Breadth-Based Approach To Onboarding (SF)
- Critical Path: Nine Reliability Patterns from Processing 350 Million Payments a Day (SF)
- APIs That Can't Afford to Be Wrong: Lessons from Moving Money (SF)
- Learning Out Loud (Under Near-Existential Pressure) (SF)
- The Execution Muscle: Why Great Teams Are Built, Not Hired (SF)
- What Is Incident Severity, but a Lie Agreed Upon? (SF)

**Approaches**
- **Aligning Strategy Through Influence**: Establishing company-wide technical north stars and leading cross-functional initiatives through influence and shared strategy rather than top-down authority [8], [10]. — Nobody Knows Everything (and That's OK): Building Alignment in Complex, Rapidly Changing Environments (SF); Scaling Tech by Aligning Humans (SF)
- **Hands-on Context and Judgment Building**: Developing technical judgment and organizational context by embedding directly with scattered teams for short iterations or staying through the long tail of legacy maintenance [6], [7]. — Learning What’s Already There: A Breadth-Based Approach To Onboarding (SF); Legacy as Leverage: How Brownfield Work Builds Technical Judgment (SF)
- **Instilling Execution and Learning Habits**: Cultivating daily execution habits and shifting engineering culture from fixed expertise to continuous learning under pressure [1], [3]. — The Execution Muscle: Why Great Teams Are Built, Not Hired (SF); Learning Out Loud (Under Near-Existential Pressure) (SF)
- **Evolving Operations for Scale and Platform Maturity**: Adapting technical strategies, incident severity frameworks, and resilience preparations to navigate hypergrowth and startup-to-platform transitions [2], [9], [11], [12]. — Game Time: How to (Unsuccessfully) 10x in a Week & (Successfully) 10x in a Year (SF); Saturation: How Your Software Will Fail at Scale (SF); Transitioning From a Startup to a Mature Platform (SF); What Is Incident Severity, but a Lie Agreed Upon? (SF)

**Lenses**
- Staff: Build deep technical judgment through legacy system maintenance, rapidly acquire context via short team embeds, and lead complex initiatives across org boundaries through influence [6], [7], [8].
- Architect: Establish clear technical north stars and shared strategies to prevent localized sub-optimization while designing systems to survive scale limits and saturation [2], [9], [10].
- Director: Instill execution habits in daily workflows, foster continuous learning environments, and realign incident and organizational frameworks during platform maturity transitions [1], [3], [11], [12].

## 13. Platform Governance & Middleware  ·  8 sessions (BOS 1, SF 7)

Area: **Leadership & Governance**

*As AI adoption accelerates code output and tool sprawl, legacy platforms and manual delivery pipelines fail to deliver reliable business outcomes.*

Engineering organizations face mounting operational friction as AI-accelerated code generation and rapid tool adoption strain existing delivery pipelines and enterprise architectures [1, 2]. Traditional platform patterns relying on passive developer portals or blanket deployment freezes fail to handle fragmented authentication, tool explosion, and release instabilities [1, 3, 6, 8]. To prevent delivery pipelines from fracturing and platforms from becoming unadopted technical debt, leaders must evolve platform engineering toward governed control planes that safely integrate probabilistic AI agents with deterministic enterprise systems [4, 5, 6, 8].

Nearby: Production Operations Guardrails, Engineering Organizational Redesign, Technical Strategy & Alignment

**Sessions**
- Platform Engineering’s Second Act: From Vending Machine to Passport Control (SF)
- The Fast, The Furious and The Fatigued (SF)
- Why Platform Teams Fail: From Developer Platforms to Agentic AI (SF)
- Legacy vs. AI-Native Is the Wrong Question: Architecting the Modern Platform (SF)
- The MCP Megalith: Surviving the 1,000-Tool Explosion and Auth Fragmentation (BOS)
- The Freeze Paradox: Why Stopping Deployments Doesn't Stop Failures (SF)
- Stop Fighting the Remodel: API Design for Models That Outgrew Their Boundaries (SF)
- Next level SAP experiences with Agentic Systems Engineering (SF)

**Approaches**
- **Gateway and Middleware Abstraction for Agent Integration**: Teams deploy centralized gateways and low-code integration platforms to manage tool sprawl, harmonize diverging vendor OAuth patterns, and enable safe interactions between AI agents and enterprise systems like SAP [1, 5]. — The MCP Megalith: Surviving the 1,000-Tool Explosion and Auth Fragmentation (BOS); Next level SAP experiences with Agentic Systems Engineering (SF)
- **Transition from Vending Portals to Passport-Control Governance**: Platform teams shift internal developer platforms from static self-service portals into governed control planes that actively manage adoption, team structures, and contracts as AI agents become platform consumers [6, 8]. — Platform Engineering’s Second Act: From Vending Machine to Passport Control (SF); Why Platform Teams Fail: From Developer Platforms to Agentic AI (SF)
- **Hybrid Deterministic and Probabilistic System Design**: Architects construct hybrid platform frameworks that retain traditional deterministic execution for core business logic while embedding probabilistic AI reasoning and autonomous agents where they add value [4, 5]. — Legacy vs. AI-Native Is the Wrong Question: Architecting the Modern Platform (SF); Next level SAP experiences with Agentic Systems Engineering (SF)
- **Continuous Risk-Based Delivery Pipeline Governance**: Organizations replace manual pipeline gates and blanket release freezes with continuous service-aware risk scoring, automated verification, and canary rollouts to accommodate AI-accelerated delivery rates [2, 3]. — The Fast, The Furious and The Fatigued (SF); The Freeze Paradox: Why Stopping Deployments Doesn't Stop Failures (SF)

**Lenses**
- Staff: A staff engineer learns how to design gateways that harmonize fragmented vendor auth patterns [1] and embed service-aware risk controls into CI/CD pipelines to prevent manual delivery bottlenecks [2, 3].
- Architect: An architect learns how to balance deterministic enterprise logic with probabilistic AI reasoning [4] while structuring platforms that treat autonomous agents as core consumers [6, 8].
- Director: A director learns how to drive real platform adoption and business outcomes rather than tracking isolated DORA metrics [2, 6, 8] while mitigating operational and security risks across third-party tool ecosystems [1, 5].

## 14. Production Operations Guardrails  ·  15 sessions (BOS 4, SF 8, NYC 3)

Area: **Production Reliability**

*As AI agents move from writing code to modifying and operating production systems, engineering leaders must replace prompt hacks with deterministic harnesses, cost guardrails, and continuous verification.*

Engineering organizations are discovering that generating software with AI is fast, but validating, trusting, and operating autonomous changes in production creates severe operational bottlenecks [3, 7, 12]. Relying on prompt tweaks leads to non-deterministic drift, unmeasurable financial loss, and unforeseen failure modes [2, 4, 6]. To safely deploy agentic workflows at scale, teams are building deterministic harness environments, economic circuit breakers, data science evals, and continuous observability control planes [2, 4, 5, 10, 11].

Nearby: Automated Code Verification Harnesses, Engineering Organizational Redesign, Developer AI Adoption Metrics

**Sessions**
- Prompt to Prod: Engineering an Autonomous SDLC at Scale (BOS)
- Generation Got Cheap, Trust Didn’t: Scaling Agentic Changes from Prompt to Prod at Roblox (SF)
- When Everyone Can Code, Who Owns Production? (SF)
- Observability: The Missing Control Plane for Agentic Engineering (SF)
- Into the Labyrinth: What Distributed Systems Have Taught Us About Guardrails (SF)
- From Prompt Hacking to Architectural Determinism: Engineering Reliable GenAI Systems (BOS)
- The Harness Is the New Operating System (SF)
- Adapt or Drift: Resilience Engineering When AI Moves the Operating Point (SF)
- It's Never the Thing That Broke: Learning From Incidents at (AI) Speed (SF)
- You Can't Trust Your AI Bill. And Neither Can I. (BOS)
- The More Configuration Changes, The More It Stays The Same (NYC)
- Supercomputers and AI Agents for Self-Remediation at Azure High Performance Computing (NYC)
- The Revenge of the Data Scientist: Why Reliable AI Needs Evals, Traces, and Metrics (SF)
- A Few Predicted Talks From QConAI 2030 (BOS)
- Building On-Device Health Models with Small, Medium, and Massive Datasets (NYC)

**Approaches**
- **Architectural determinism and harness operating systems**: Transitioning agents from probabilistic improvisers into disciplined routers wrapped in harness environments that provide tasks, context, permissions, and persistent execution blueprints [2, 5]. — From Prompt Hacking to Architectural Determinism: Engineering Reliable GenAI Systems (BOS); The Harness Is the New Operating System (SF)
- **Autonomous verification and expert alignment**: Encoding senior engineering judgment, exemplar alignment, and multi-layered automated verification pipelines to evaluate agentic pull requests before merging [3, 7]. — Prompt to Prod: Engineering an Autonomous SDLC at Scale (BOS); Generation Got Cheap, Trust Didn’t: Scaling Agentic Changes from Prompt to Prod at Roblox (SF)
- **Economic circuit breakers and cost routing**: Treating architectural choices as financial decisions by building model routing by margin, usage circuit breakers, and token-aware system boundaries [4]. — You Can't Trust Your AI Bill. And Neither Can I. (BOS)
- **Observability control planes and self-remediation**: Using continuous production telemetry to reconcile as-designed specifications against as-built runtime behavior while enabling graduated agent autonomy for fleet management [10, 14, 15]. — Observability: The Missing Control Plane for Agentic Engineering (SF); The More Configuration Changes, The More It Stays The Same (NYC); Supercomputers and AI Agents for Self-Remediation at Azure High Performance Computing (NYC)
- **Resilience engineering and distributed system correctness**: Adapting distributed systems correctness patterns, incident postmortems, and dynamic safety models to keep rapidly mutating agentic systems within acceptable operational limits [6, 8, 9, 12]. — Adapt or Drift: Resilience Engineering When AI Moves the Operating Point (SF); It's Never the Thing That Broke: Learning From Incidents at (AI) Speed (SF); Into the Labyrinth: What Distributed Systems Have Taught Us About Guardrails (SF); When Everyone Can Code, Who Owns Production? (SF)

**Lenses**
- Staff: Describes how to implement deterministic harness layers, design data science evaluation traces, and instrument OpenTelemetry control planes around AI agents [2, 5, 10, 11].
- Architect: Describes how to balance upstream harness constraints against downstream observability reconciliation while enforcing economic model routing and resilience boundaries [2, 4, 6, 10].
- Director: Describes how to maintain operational safety, control explosive token expenditures, and assign production ownership as autonomous agents take over traditional software delivery [3, 4, 7, 12].

## 15. Stateful Storage & Streaming  ·  13 sessions (SF 13)

Area: **Stateful Data Systems**

*As real-time operational demands and AI workloads surge, legacy stateful systems struggle to balance low-latency serving, storage cost, and fleet stability.*

Modern data platforms face mounting pressure as application workloads demand sub-second latency, petabyte-scale storage, and dynamic AI-agent query handling [1, 5, 12]. To avoid skyrocketing cloud operational costs and high maintenance overhead, teams are refactoring low-level state management, resharding mechanisms, and data compression [3, 8, 11, 13]. Engineering leaders must navigate choices between workload consolidation on unified engines versus building specialized stream-serving and lakehouse query layers [1, 4, 5, 10].

Nearby: Disaggregated LLM Inference, Real-Time Data Architectures, Technical Strategy & Alignment

**Sessions**
- You Should Be Building on Object Storage (SF)
- When Your Users Are Agents: Lessons from a Distributed Postgres Platform (SF)
- One Does Not Simply Add Synchronous Writes - Bridging Batch and Real Time with Apache Iceberg (SF)
- Live Resharding Without Regret: Lessons from Building Valkey's Atomic Slot Migration (SF)
- Building a StreamHouse: Turning Kafka Streams into a Millisecond Query Layer (SF)
- Autoscaling 800 Valkey Clusters: Distributed Systems Lessons from Scaling Stateful Fleets (SF)
- Orderly Keys, Wild Values: Adaptive Compression for Distributed Key-Value Storage (SF)
- Apache Spark: Structured Streaming Real-Time Mode (SF)
- Architecting Nubank's Global Financial Infrastructure (SF)
- Building a Migration Platform: Moving 100+ Netflix RDBMS Workloads to Aurora PostgreSQL (SF)
- How LinkedIn Runs Compute: Self-Managed Kubernetes on 500,000+ Bare-Metal Servers (SF)
- Notes From 300 Installs Inside Someone Else's Cloud (SF)
- The Context Gap: Why Correct Agents Fail (SF)

**Approaches**
- **Real-Time State Materialization and Streaming Engines**: Teams describe combining low-latency streaming modes, Apache Iceberg, and Kafka/Flink materialized views to serve real-time operational queries and sub-second agent context directly from streaming data foundations [1, 5, 6, 10]. — Apache Spark: Structured Streaming Real-Time Mode (SF); Building a StreamHouse: Turning Kafka Streams into a Millisecond Query Layer (SF); The Context Gap: Why Correct Agents Fail (SF); One Does Not Simply Add Synchronous Writes - Bridging Batch and Real Time with Apache Iceberg (SF)
- **Dynamic Resharding and Autonomous Fleet Autoscaling**: Engineers describe replacing manual tuning with decision engines, safety rules, and atomic slot migrations to dynamically rebalance state and autoscale key-value fleets under live traffic [3, 8]. — Autoscaling 800 Valkey Clusters: Distributed Systems Lessons from Scaling Stateful Fleets (SF); Live Resharding Without Regret: Lessons from Building Valkey's Atomic Slot Migration (SF)
- **Storage Layer Optimization and Native Object Storage**: Architects describe leveraging object storage as a primary storage layer while implementing dynamic tuple encoding and dictionary compression to minimize network IO and physical footprint at scale [11, 13]. — Orderly Keys, Wild Values: Adaptive Compression for Distributed Key-Value Storage (SF); You Should Be Building on Object Storage (SF)
- **Platformized Database Migrations and Agent Isolation**: Organizations describe building automated migration platforms to consolidate disparate database engines and deploying admission controls to protect shared infrastructure from agent-driven traffic spikes [2, 4, 12]. — Architecting Nubank's Global Financial Infrastructure (SF); Building a Migration Platform: Moving 100+ Netflix RDBMS Workloads to Aurora PostgreSQL (SF); When Your Users Are Agents: Lessons from a Distributed Postgres Platform (SF)

**Lenses**
- Staff: Staff engineers must master atomic resharding protocols, custom binary tuple encoding, and snapshot materialization to construct resilient, millisecond-latency data pipelines [1, 5, 8, 11].
- Architect: Architects must evaluate trade-offs between unifying engine platforms versus composing specialized stream-house and object-storage layers to sustain aggressive latency and scalability demands [1, 4, 5, 10, 13].
- Director: Directors must minimize organizational friction during large-scale database migrations, contain cloud infrastructure spending, and maintain fleet availability without overwhelming platform teams [2, 3, 4, 12].

## 16. Zero Trust Agent Security  ·  9 sessions (BOS 3, SF 3, NYC 3)

Area: **Agent Security Architecture**

*Deploying tool-calling AI agents with autonomous privileges creates severe security, identity, and compliance risks that traditional perimeter defenses and prompt engineering cannot resolve.*

Autonomous AI agents operating in enterprise environments act like high-speed internal users with system access, making traditional perimeter defenses and human-centric identity models obsolete. Relying on linguistic prompt engineering or long-lived service accounts leaves systems vulnerable to hijacked reasoning loops, privilege escalation, and un-auditable multi-hop actions. Securing agents requires a paradigm shift toward zero-trust networking, dynamic tool-level authorization, isolated execution environments, and continuous runtime observability.

Nearby: Production Operations Guardrails, Durable Agent Runtimes, Context Engineering & Routing

**Sessions**
- Agentic Trust: Securing AI Agents in Production (SF)
- Zero Trust Agent Systems that Pass Audits and Still Ship (BOS)
- Your Newest Employee Has Sudo Access: Blueprints to Stop AI Insider Threats (BOS)
- The Trust Lifecycle for Safe, Secure and Reliable AI Agents (BOS)
- Architecting Security into the Agentic SDLC (SF)
- Zero Trust for AI Agents: Moving Security into the Network (NYC)
- Beyond the Sandbox: Provisioning and Securing Production AI Agents at Figma (NYC)
- When Software Becomes a User: Identity and Authorization for Agents in Production (NYC)
- The Men in Black Know What's in Your JavaScript and How to Fix it! (SF)

**Approaches**
- **Off-Host Network and Infrastructure Enforcement**: [8] describes isolating execution environments across edge, control plane, and sandbox layers, while [9] describes moving identity, credential binding, and policy enforcement entirely out of the agent harness and into network gateways. — Beyond the Sandbox: Provisioning and Securing Production AI Agents at Figma (NYC); Zero Trust for AI Agents: Moving Security into the Network (NYC)
- **Tool-Layer Identity and Dynamic Authorization**: [3] describes treating agents as first-class identities that enforce least privilege at the tool layer, [4] describes intent-based scoping and boundary defense, and [7] describes delegating scoped authority across subagent chains without placing underlying secrets in prompt context windows. — Zero Trust Agent Systems that Pass Audits and Still Ship (BOS); Agentic Trust: Securing AI Agents in Production (SF); When Software Becomes a User: Identity and Authorization for Agents in Production (NYC)
- **Continuous Trust Lifecycle and Observability**: [1] describes an Agent Trust Lifecycle spanning multi-risk pre-deployment testing, runtime guardrails, agent-specific observability, and continuous feedback from production signals to prevent regressions. — The Trust Lifecycle for Safe, Secure and Reliable AI Agents (BOS)
- **Systems-Level Plumbing and Risk-Tiered Governance**: [2] describes securing agentic architectures through low-level systems plumbing rather than prompt engineering, while [5] describes governing agentic SDLCs by granting unattended autonomy based on action risk, such as distinguishing triage from patch agents. — Your Newest Employee Has Sudo Access: Blueprints to Stop AI Insider Threats (BOS); Architecting Security into the Agentic SDLC (SF)

**Lenses**
- Staff: Staff engineers must replace prompt engineering tricks with robust systems plumbing, isolating execution sandboxes and scoping least-privilege access at the tool invocation level.
- Architect: Architects must design zero-trust control planes and network gateways that handle off-host credential injection, multi-hop delegation, and audit-ready observability.
- Director: Directors must implement governance frameworks that manage the security risks and token spend of autonomous agents while establishing clear risk criteria for unattended production operations.

## 17. Real-Time Data Architectures  ·  6 sessions (BOS 3, SF 3)

Area: **AI Data Platforms**

*Enterprise data systems designed for static apps and reporting are failing under the non-deterministic, latency-sensitive demands of AI agents.*

Integrating AI agents and natural language query interfaces into enterprise data systems exposes severe mismatches in traditional infrastructure, which was never built for token-hungry, unpredictable reasoning loops [1, 3]. Left unaddressed, organizations face prohibitive token expenses, high query latency, hallucinated business metrics, and critical PII leakage [1, 2, 3]. Technical leaders must re-architect their data layers by drawing strict boundaries between deterministic and LLM computation, securing pipelines before prompts hit models, and establishing domain-owned data products [1, 2, 3, 5].

Nearby: Multi-Tenant AI Platforms, Stateful Storage & Streaming, Production Operations Guardrails

**Sessions**
- Architecting the Data Layer for AI Agents: From Transactional Systems to MCP and Semantic Models (BOS)
- Building a Data Platform with AI (SF)
- Leverage AI to Protect Your Data Assets... from AI (BOS)
- From Datasets to Data Products: Powering Trusted AI for Social Impact (SF)
- From Natural Language to Trusted AI: A Hybrid Architecture for Safe, Accurate, and Context-Aware AI Query Generation (BOS)
- Iceberg V4: The Next Chapter in Table Formats (SF)

**Approaches**
- **Hybrid Deterministic and Non-Deterministic Computation**: Separating LLM reasoning and natural language intent screening from deterministic query execution, metric aggregation, and low-latency data serving layers to ensure accuracy and cost efficiency [1, 3]. — Architecting the Data Layer for AI Agents: From Transactional Systems to MCP and Semantic Models (BOS); From Natural Language to Trusted AI: A Hybrid Architecture for Safe, Accurate, and Context-Aware AI Query Generation (BOS)
- **Pipeline-Level Data Protection and Sanitization**: Interpreting and masking sensitive PII at the data pipeline level using deterministic ETLs, intent screening, and synthetic stand-ins before data enters AI context windows [2, 3]. — Leverage AI to Protect Your Data Assets... from AI (BOS); From Natural Language to Trusted AI: A Hybrid Architecture for Safe, Accurate, and Context-Aware AI Query Generation (BOS)
- **Domain-Owned Data Products**: Transitioning from unowned centralized lakehouses to curated, domain-owned data products governed by standards and tooling that both humans and AI agents can trust [5]. — From Datasets to Data Products: Powering Trusted AI for Social Impact (SF)
- **AI-Enhanced Platform Operations**: Embedding AI capabilities into data platform operational workflows to automate failure debugging, documentation generation, support routing, and self-service maintenance [4]. — Building a Data Platform with AI (SF)

**Lenses**
- Staff: Staff engineers learn how to draw execution boundaries between deterministic serving layers and non-deterministic LLM loops, and how to build intent screening and pipeline masking modules [1, 2, 3].
- Architect: Architects learn how to design MCP servers, semantic layers, and modular NL-to-SQL execution pipelines that safely handle unpredictable, low-latency agent traffic [1, 3, 5].
- Director: Directors learn how to control token economics, mitigate privacy and data leakage risks, and drive organizational adoption of domain-owned data products to support production AI [1, 2, 5].

## Companies (most sessions first)

Netflix 9, LinkedIn 7, OpenAI 7, Databricks 5, DoorDash 5, Datadog 4, Google 4, Klaviyo 3, Lucidic AI 3, Airbnb 2, Antithesis 2, Baseten 2, Doubleword 2, Forter 2, Google Cloud 2, Imprint 2, Kong 2, Mad Labs 2, Meta 2, Microsoft 2, Pinterest 2, Roblox 2, Sonar 2, Unblocked 2, Zocdoc 2
