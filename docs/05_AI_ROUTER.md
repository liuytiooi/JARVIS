---
Title: AI Router
Document: DOC-005
Category: Intelligence
Version: v0.0.2
Status: Draft
Created: 2026-08-03
Last Updated: 2026-08-03
Next Review: TBD
Priority: Critical
Owner: JARVIS Project
Maintainer: E4NFX
Related:
  - DOC-003
  - DOC-004
  - DOC-006
  - DOC-017
Tags:
  - ai
  - router
  - orchestration
  - llm
---

# Implementation Status (v0.1.x)

The first API-backed Router slice is implemented. It supports role-prioritized
OpenAI Responses, Anthropic Messages, and Gemini GenerateContent adapters with
provider fallback. Only an explicit `ask public ...` command sends text to a
cloud provider. `ask private ...` is fail-closed until a local model provider
exists. Model IDs and provider order are configurable through `config.json`.

Local-first routing is supported through an OpenAI-compatible local endpoint.
Set `ai_local_base_url` (for example `http://127.0.0.1:11434/v1`) and
`ai_local_model` in `config.json`. When configured, local is added first for
ordinary requests, and `ask private ...` is sent only to that local provider.
The endpoint must already be running; JARVIS does not install or launch a
local model server.

The `ask council ...` command now gathers independent opinions from configured
providers concurrently, then asks the first successful provider to synthesize
them. If synthesis fails, the gathered opinions are returned with provider
labels. This explicit command can make several billable API requests per use.
Council responses include a 0–100 lexical agreement estimate calculated from
the independent provider responses. It measures wording overlap only; it is
not a factuality or correctness probability.

API keys are loaded from `.env`; tests use stub transports and do not send
requests to providers. Suno is kept outside this text Router because it is a
music-generation service with a separate API surface.

# AI Router

> "The best answer is not always produced by the smartest AI.
> It is produced by the smartest collaboration."

---

# Purpose

The AI Router is responsible for selecting, coordinating, and combining multiple AI systems.

Instead of depending on one model,

JARVIS treats every AI as a specialist.

The user communicates with one assistant.

JARVIS decides which intelligence should solve the problem.

---

# Design Philosophy

No AI is perfect.

Every model has strengths.

Every model has weaknesses.

JARVIS should understand both.

The goal is not to find the best AI.

The goal is to create the best answer.

---

# Supported AI Providers

The AI Router is provider-agnostic.

Supported providers include:

• OpenAI

• Anthropic

• Google

• Local LLMs

• Future providers

Adding a new AI should require implementing only the Provider Interface.

The Core should remain unchanged.

---

# AI Roles

Instead of assigning fixed providers,

JARVIS assigns roles.

Example

Architect

↓

System design

Reviewer

↓

Critique

Researcher

↓

Information gathering

Coder

↓

Implementation

Teacher

↓

Explanation

Planner

↓

Workflow planning

Writer

↓

Documentation

Different providers may perform different roles depending on the task.

---

---

# Role ≠ Provider

This is a foundational rule of the AI Router.

A Role (Architect, Engineer, Researcher, Reviewer, Local Expert) is never bound to a fixed provider.

The Router assigns the Best Available Model to a Role at execution time, based on Provider Health, Cost Budget, and the Local-first Routing Policy.

Wrong

Architect = Claude (permanently)

Right

Architect

↓

Best Available Model

↓

Claude, or GPT, or Gemini, or Local AI

depending on availability, cost, and task.

Any example below showing "Architect (Claude)" is illustrating one possible assignment, never a hardcoded mapping.

---

# AI Council Workflow

For complex tasks, JARVIS may coordinate multiple AI models through an AI Council.

The Council is only an execution group — it holds no decision logic of its own.

The user never communicates with individual AI models directly.

Instead, JARVIS assigns specialized roles and synthesizes their outputs into a single response.

User

↓

Intent Analysis

↓

Context Collection

↓

Task Classification

↓

AI Council (execution group)

├── Architect
│      (example: Claude)
│
├── Engineer
│      (example: GPT)
│
├── Researcher
│      (example: Gemini)
│
├── Reviewer
│      (example: Claude / GPT)
│
└── Local Expert
       (Optional)

↓

Consensus Engine (owned by AI Router, not the Council)

↓

Confidence Evaluation

↓

Response Generation

↓

JARVIS

↓

User

Role Assignment

Architect
Designs system architecture and high-level solutions.

Engineer
Implements practical solutions and code.

Researcher
Collects references, documentation, and factual information.

Reviewer
Finds mistakes, inconsistencies, and optimization opportunities.

Local Expert
Handles offline or domain-specific reasoning when available.

Consensus Engine
Lives inside the AI Router.
Compares every response,
resolves disagreements,
and generates one final answer.
The Council itself is dissolved once its responses are collected — it does not persist as a stateful entity.

---

# Decision Pipeline

User Request

↓

Intent Analysis

↓

Context Collection

↓

Task Classification

↓

Model Selection

↓

Execution Strategy

↓

AI Execution

↓

Result Validation

↓

Consensus

↓

Response Generation

---

# Task Classification

Every request is classified.

Examples

Coding

Research

Planning

Writing

Translation

Debugging

Learning

Vision

Automation

Conversation

Each category may use different routing strategies.

---

# Routing Strategies

## Single Model

Fast.

Low cost.

Simple requests.

Example

"What time is it?"

---

## Best Model

Select one model based on expertise.

Example

Complex architecture question

↓

Claude

---

## Parallel

Multiple models answer simultaneously.

↓

Claude

GPT

Gemini

↓

Comparison

↓

Final answer

---

## Sequential

One AI builds.

Another reviews.

Another improves.

Example

Claude

↓

Architecture

↓

GPT

↓

Optimization

↓

Gemini

↓

Fact verification

---

## Consensus

Every AI produces an independent answer.

The AI Router compares them.

Agreement increases confidence.

Disagreement triggers additional reasoning.

---

# Confidence Scoring

Each response receives a confidence score.

Factors

Internal consistency

Agreement

Context relevance

Task success history

Tool verification

Responses with higher confidence receive greater weight.

---

# Fallback Strategy

If one provider fails:

↓

Retry

↓

Alternative provider

↓

Local AI

↓

Graceful failure

No single provider should stop the workflow.

---

# Cost Awareness

Not every request requires expensive models.

Simple requests

↓

Local AI

Moderate requests

↓

GPT

Complex planning

↓

Claude

Vision

↓

Gemini

The Router should optimize both quality and cost.

---

# Local-First Routing Policy

"Local First" (DOC-001, DOC-014) is not only a privacy principle. It is an explicit routing policy the AI Router must enforce, not merely a fallback for when the internet is unavailable.

The policy is expressed as capability preferences, never as fixed provider names. If a better coding model than today's replaces Claude next year, this policy does not need to change — only the Router's provider ranking does.

Private / Sensitive Data

↓

Prefer Local (mandatory, not optional)

---

Coding

↓

Prefer Coding-Specialized Model

---

Research

↓

Prefer Research-Specialized Model

---

Conversation

↓

Prefer Fast Conversational Model

---

At any point in time, the Router resolves each preference to whichever currently available provider ranks highest for that capability (see Provider Health, DOC-017). Today that may read as "Coding → Claude" — that is a resolved snapshot, not the policy itself.

Data classified as sensitive or private never leaves the device, regardless of provider cost or quality. This rule cannot be overridden by cost or latency optimization — only by explicit user consent.

---

# Context Injection

Before sending a request,

the Router gathers context.

Sources

Working Memory

Session Memory

Project Memory

Long-Term Memory

Current Screen

Current Files

Current Workflow

The AI receives only relevant information.

---

# Tool Awareness

AI models do not directly execute tools.

Instead,

they request capabilities.

Example

Need Browser

↓

Tool Manager

↓

Browser Tool

↓

Results

↓

AI continues reasoning

This separates reasoning from execution.

---

# Learning

The Router improves through experience.

It records

Task Type

↓

Selected AI

↓

Execution Time

↓

Quality

↓

User Feedback

↓

Success Rate

Over time,

routing decisions become increasingly personalized.

---

# AI Collaboration Examples

Example 1

Research

↓

Gemini searches

↓

Claude summarizes

↓

GPT explains

↓

Final response

---

Example 2

Coding

↓

Claude designs

↓

GPT implements

↓

Claude reviews

↓

Final code

---

Example 3

Study

↓

Gemini finds references

↓

Claude creates explanation

↓

GPT generates quiz

↓

Study Tool builds flashcards

---

# AI Independence

No workflow should depend on a specific AI provider.

Every provider can be replaced.

Every provider can be upgraded.

The architecture remains stable.

---

# Future Expansion

Dynamic model marketplace

Offline routing

Specialized domain experts

Self-hosted models

Multi-Agent negotiation

Real-time collaborative reasoning

---

# Final Principle

The user should never think about AI providers.

The user talks to JARVIS.

JARVIS decides how intelligence should be assembled.

The experience must feel like speaking with one exceptionally capable partner,

even though many intelligences may be working together behind the scenes.

---

# Document History

## v0.0.2

- Added "Role ≠ Provider" principle and Local-First Routing Policy.
- Rewrote Local-First Routing Policy as capability preferences instead of fixed provider names.
- Clarified Consensus Engine ownership (AI Router, not the Council).

## v0.0.1

- Initial AI Router specification created.

---

# Future Updates

- Provider Interface specification
- Consensus Algorithm
- Confidence Calculation
- Token Budget Manager
- Cost Optimizer
- Latency Optimizer
- Streaming Responses
- Multi-Agent Debate Engine
