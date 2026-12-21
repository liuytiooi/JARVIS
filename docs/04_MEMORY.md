---
Title: Memory System
Document: DOC-004
Category: Memory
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
  - DOC-005
  - DOC-006
  - DOC-008
Tags:
  - memory
  - learning
  - knowledge
  - rag
---

# Memory System

> "Memory is not about remembering everything.
> It is about remembering what matters."

---

# Purpose

The Memory System enables JARVIS to become a long-term digital partner.

Unlike traditional chatbots that treat every conversation as isolated,

JARVIS maintains structured memories across projects, goals, workflows, and preferences.

The objective is not infinite storage.

The objective is meaningful understanding.

---

# Design Philosophy

Memory should answer one question.

"What information will make future interactions better?"

If the answer is "none",

the information should not be stored.

Memory exists to reduce repetition,

not to collect data.

---

# Memory Architecture

Memory is divided into independent layers.

Each layer has a different purpose.

Working Memory

↓

Session Memory

↓

Long-Term Memory

↓

Knowledge Graph

↓

Reflection

---

# Memory Types

## 1. Working Memory

Purpose

Temporary information required for the current task.

Examples

Current file

Current screen

Current command

Current workflow

Current AI responses

Lifetime

Seconds to minutes.

Automatically cleared.

---

## 2. Session Memory

Purpose

Maintain conversation continuity.

Examples

Current discussion

Temporary preferences

Recently opened files

Current project context

Lifetime

Until the session ends.

---

## 3. Long-Term Memory

Purpose

Remember information that remains useful over time.

Examples

Preferred programming language

Frequently used tools

Learning goals

Favorite workflows

Important personal preferences

Lifetime

Months or years.

Only stored with clear user value.

---

## 4. Project Memory

Every project receives its own memory space.

Stored Information

Project structure

Architecture

Goals

Progress

Design decisions

Open tasks

Meeting notes

This prevents unrelated projects from interfering with each other.

---

## 5. Preference Memory

Stores user preferences.

Examples

Theme

Coding style

Language

Response format

Notification settings

Preferred AI models

Purpose

Reduce repetitive configuration.

---

## 6. Skill Memory

Stores successful workflows.

Examples

Deploying a project

Debugging process

Study workflow

Automation sequence

Frequently used commands

Instead of remembering facts,

JARVIS remembers how work gets done.

---

## 7. Semantic Memory

Stores concepts and relationships.

Example

Time Hacker

↓

Attention

↓

Habit

↓

Productivity

↓

Study

The system understands meaning rather than isolated facts.

---

## 8. Episodic Memory

Stores important events.

Examples

Completed first project

Major bug fixed

Exam completed

Presentation finished

Competition participated

Purpose

Build long-term context.

---

## 9. Reflection Memory

After important tasks,

JARVIS performs self-review.

Questions

What worked?

What failed?

What can improve?

The conclusions become future knowledge.

---

# Memory Lifecycle

Input

↓

Classification

↓

Importance Evaluation

↓

Storage Decision

↓

Indexing

↓

Retrieval

↓

Update

↓

Archive

---

# Importance Evaluation

Every memory receives a score.

Factors include

Frequency

Recency

User feedback

Project relevance

Task success

Personal importance

Low-value memories naturally expire.

---

# Memory Retrieval

Before answering,

JARVIS searches:

Current Task

↓

Project Memory

↓

Long-Term Memory

↓

Knowledge Graph

↓

Semantic Search

↓

Relevant Memories

Only relevant information is retrieved.

---

# Knowledge Graph

Memory should not remain isolated.

Every memory connects to others.

Example

Python

↓

Project A

↓

GitHub

↓

VS Code

↓

Deployment

↓

Docker

These relationships improve reasoning.

---

# Reflection Engine

After completing major workflows,

JARVIS generates reflections.

Example

Task Success

↓

What worked?

↓

Optimization Ideas

↓

Store Reflection

↓

Improve Future Workflow

Growth becomes automatic.

---

# Forgetting Policy

Not everything deserves permanent storage.

Low-value memories gradually expire.

Temporary memories disappear naturally.

Only valuable knowledge survives.

---

# Privacy Principles

Memory belongs to the user.

Users can:

View memories.

Edit memories.

Delete memories.

Export memories.

Disable categories.

Transparency is mandatory.

---

# Memory Rules

Never store information without purpose.

Never duplicate memories.

Never store sensitive data unnecessarily.

Prefer structured knowledge over raw conversation history.

Every stored memory should improve future interactions.

---

# MVP Storage Backend

The Memory System is a Phase 1 / MVP v0.1 Foundation deliverable, so the storage question cannot stay deferred to "Future Updates."

Decision

↓

SQLite

Working Memory stays in-process (not persisted).

Session, Long-Term, Project, Preference, and Skill Memory are persisted in a single local SQLite database. One embedded database is enough to cover Memory, Conversation, Projects, Settings, and Tasks for v0.1 — no separate services required.

Migration Path

SQLite (v0.1)

↓

SQLite + Vector Extension (once Semantic Memory / RAG is needed)

↓

Hybrid (SQLite for structured memory, Vector DB for embeddings)

This does not change the memory model described above — only its physical storage. The Knowledge Graph and embedding-based retrieval remain Future Expansion, built on top of this backend rather than replacing it.

---

# Future Expansion

Hybrid Vector Database

Knowledge Graph Visualization

Cross-device Synchronization

Memory Compression

Memory Sharing

Collaborative Project Memory

Context Prediction

---

# Final Principle

A powerful AI is defined not by how much it remembers,

but by how well it remembers the right things.

Memory should make JARVIS feel consistent,

reliable,

and increasingly personal over time.

---

# Document History

## v0.0.2

- Decided MVP storage backend: SQLite, with a migration path to Vector DB / Hybrid.

## v0.0.1

- Initial Memory System specification created.

---

# Future Updates

- Vector database architecture
- Embedding strategy
- Memory ranking algorithm
- Knowledge graph implementation
- RAG pipeline
- Reflection scoring