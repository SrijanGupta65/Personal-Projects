# SecureAgentOps: Least-Privilege Multi-Agent Software Factory

An agentic system of specialized AI agents that turns software ideas into deployed code end-to-end, built around a **least-privilege security model** so that every agent can do exactly what its role requires and nothing more.

## Overview

Agents generate novel software ideas, validate them with research, design the system, write the code, and test it before it reaches the CI/CD pipeline. The pipeline runs autonomously except for one human checkpoint: after the Researcher Agent approves an idea, a person gives a single go / no-go decision before any building starts.

What sets this project apart is its security layer. Every agent tool call passes through a deterministic **policy enforcement gateway** in front of a shared **Model Context Protocol (MCP)** server. Permissions are capability-based, deny-by-default, and can only narrow as work is delegated from one agent to another.

## System Architecture

![SecureAgentOps system architecture](docs/architecture.png)

## Agent Pipeline

| Stage | Agent | Responsibility |
|---|---|---|
| 1 · Ideation | 💡 **Idea Generator Agent** | Generates novel software ideas grounded in current technologies and refines them from research feedback |
| 2 · Validation | 🔎 **Researcher Agent** | Evaluates each idea on ROI, feasibility, and scope, then approves or rejects it with a rationale |
| Checkpoint | 🧑‍💼 **Human Checkpoint** | One go / no-go decision on each researcher-approved idea before building starts. Every other stage runs without human sign-off |
| 3 · Design | 📐 **Systems Design Agent** | Designs the architecture and writes component-level build specs |
| 4 · Build | 🛠️ **Developer Agent** | Implements code from the specs and consults the Design Agent as needed |
| 5 · Verify | 🧪 **Tester Agent** | Tests for bugs and security vulnerabilities (SAST, dependency scanning) |
| Deploy | 🚀 **CI/CD Pipeline** | Ships tested code through GitHub Actions in a sandboxed Docker environment |

Each handoff has a feedback loop with a capped number of iterations, so agents improve their output without cycling forever.

## 🔐 Security Model: Least Privilege for Agent Hierarchies

- **Deterministic policy enforcement gateway**: access decisions are made by code, never by an LLM, so they can't be talked around by prompt injection
- **Capability-based access control**: each agent holds a scoped capability token (Biscuit) defining exactly which tools and arguments it may use
- **Deny-by-default and per-agent tool filtering**: agents only see the tools their role is allowed to call
- **Scope attenuation on delegation**: when one agent calls another, the callee inherits only the caller's narrowed permissions, which blocks confused-deputy and privilege-escalation attacks
- **Threat model** mapped to the **OWASP Top 10 for Agentic Applications** (e.g., ASI03 Identity & Privilege Abuse, ASI07 Insecure Inter-Agent Communication)

## 🧠 Continuous Learning & Reward-Based Trust

- **Continuous learning loop**: agents store lessons from feedback and failures in a governed long-term memory layer and retrieve them in later runs, with defenses against **memory poisoning**
- **Reward-based trust system**: agents with strong, externally measured performance earn more autonomy and privilege, and underperformers move to tighter oversight. This gives **dynamic least privilege** while guarding against **reward hacking**
- **Dynamic model routing**: tasks go to small or frontier LLMs depending on complexity, balancing cost and performance

## 🧰 MCP Server Tools

The shared MCP server exposes agents as tools that other agents can call, always through the policy enforcement gateway:

- **Research Agent**: research-as-a-tool, available to any agent with the required capability
- **System Design Agent**: answers developer questions about the system design during the build

## ⚙️ Technologies Used

- **AI / Agents:** LangGraph, Model Context Protocol (MCP), Claude API, OpenAI API
- **Security:** Biscuit capability tokens, policy-as-code, Semgrep (SAST), OWASP Agentic Top 10
- **Backend:** Python, FastAPI, PostgreSQL + pgvector (agent memory)
- **DevOps:** Docker, GitHub Actions (CI/CD)
- **Observability:** Langfuse, OpenTelemetry
