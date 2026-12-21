---
Title: Core Engine
Document: DOC-003
Category: Core
Version: v0.0.2
Status: Draft
Created: 2026-08-03
Last Updated: 2026-08-03
Next Review: TBD
Priority: Critical
Owner: JARVIS Project
Maintainer: E4NFX
Related:
  - DOC-002
  - DOC-004
  - DOC-005
  - DOC-006
Tags:
  - core
  - workflow
  - event
  - scheduler
---

# Core Engine

> "The Core does not perform work.
> The Core makes work possible."

---

# Purpose

The Core Engine is the heart of JARVIS.

Every request,
every workflow,
every AI interaction,
every automation,
and every module communicates through the Core.

The Core itself should never contain business logic.

Its responsibility is coordination.

---

# Responsibilities

The Core is responsible for:

• System lifecycle

• State management

• Event dispatching

• Workflow coordination

• Module registration

• Service registration

• Configuration access

• Permission verification

• Error recovery

• Health monitoring

• Resource management

• Logging

The Core is NOT responsible for:

• AI reasoning

• Memory implementation

• Vision processing

• Voice recognition

• Desktop control

• Tool execution

Those belong to independent modules.

---

# Design Philosophy

The Core must remain:

- Stable
- Predictable
- Replaceable
- Observable
- Lightweight

Whenever a new feature is proposed,

the first question should be:

"Can this be implemented without modifying the Core?"

If the answer is yes,

the Core should remain unchanged.

---

# Core Architecture

User

↓

Interaction Layer

↓

Core Engine

↓

Workflow Engine

↓

Event Bus

↓

AI Router

↓

Tool Manager

↓

Modules

↓

Operating System

---

# Core Components

The Core consists of several internal services.

## Lifecycle Manager

Controls startup and shutdown.

Responsible for initializing every required service.

---

## State Manager

Stores the current system state.

Only one global state may exist at a time.

This is the single Global State of JARVIS. The Orb (DOC-012) and the Voice conversation mode (DOC-010) do not maintain independent state machines — they are Views that render this Global State. A module may hold purely local, presentation-only state (e.g. current animation frame) derived from the Global State, but it must never introduce a second source of truth for what JARVIS is currently doing.

Examples

BOOTING

READY

LISTENING

WORKING

SLEEPING

ERROR

---

## Event Bus

Allows independent modules to communicate.

Modules never call each other directly.

Instead,

they publish and subscribe to events.

Example

WakeWordDetected

↓

Core

↓

Voice Module

↓

Workflow Engine

↓

Desktop Module

---

## Workflow Coordinator

Receives user goals.

Delegates planning to Workflow Engine.

Delegates execution to Tool Manager.

Collects results.

Returns final response.

---

## Module Registry

Keeps track of every loaded module.

Examples

Memory

Vision

Voice

Automation

Desktop

Time Hacker

Study

Plugin

---

## Service Registry

Stores reusable system services.

Examples

Logger

Config

Permission Manager

Scheduler

Notification Manager

Event Bus

---

# Lifecycle

OFFLINE

↓

BOOTING

↓

INITIALIZING

↓

READY

↓

IDLE

↓

LISTENING

↓

UNDERSTANDING

↓

PLANNING

↓

WORKING

↓

RESPONDING

↓

LEARNING

↓

IDLE

---

# State Definitions

BOOTING

Initialize core services.

INITIALIZING

Load modules.

Verify configuration.

Register services.

READY

System initialized.

Waiting for interaction.

IDLE

Minimal CPU usage.

Background services remain active.

LISTENING

Waiting for user interaction.

UNDERSTANDING

Intent analysis.

Context collection.

PLANNING

Workflow generation.

WORKING

Executing workflows.

RESPONDING

Returning results.

LEARNING

Recording interaction.

Updating memory.

ERROR

System recovery mode.

---

# Event System

Everything begins with an event.

Examples

ApplicationOpened

VoiceRecognized

WakeWordDetected

ClapDetected

GestureDetected

ToolCompleted

MemoryUpdated

TaskFinished

ResponseGenerated

ShutdownRequested

Events are immutable.

Modules should react,

not poll.

---

# Event-Driven Architecture

This is a Core-level declaration, not just a property of the Event Bus: every module in JARVIS communicates exclusively through events. No module calls another module's methods directly, except along the layer chain defined in DOC-002 (Interaction → Core → Workflow → AI Router → Tool Manager → Modules).

Example flow

Voice Heard

↓

Event Bus

↓

Workflow Engine

↓

AI Router

↓

Response

↓

Event Bus

↓

Orb Update

↓

Desktop Update

Orb and Desktop never poll the Workflow Engine or the AI Router to check if something happened. They subscribe to events on the Event Bus and update themselves when notified. This is also how the Global State (see State Manager, above) reaches Orb and Voice without either holding a direct reference to the Core.

---

# Task Queue

Every executable task enters the queue.

Task

↓

Priority Assignment

↓

Queue

↓

Scheduler

↓

Execution

↓

Completion

No task bypasses the queue.

---

# Priority Levels

CRITICAL

Emergency shutdown

HIGH

Voice processing

Gesture recognition

NORMAL

User requests

LOW

Statistics

BACKGROUND

Cleanup

Logging

Maintenance

---

# Scheduler

The Scheduler determines:

• execution order

• retry timing

• delayed execution

• recurring execution

Examples

Every Morning

↓

Daily Briefing

Study Starts

↓

Activate Time Hacker

Meeting Begins

↓

Focus Mode

---

# Health Monitor

Continuously monitors:

CPU

Memory

GPU

Battery

Disk

Network

Temperature

Module Status

If abnormal behavior is detected,

Recovery Engine is notified.

---

# Recovery Engine

Failure is expected.

The Recovery Engine attempts:

Retry

↓

Alternative Method

↓

Fallback AI

↓

Graceful Failure

↓

User Notification

Example

Claude unavailable

↓

GPT

↓

Gemini

↓

Local Model

↓

Unable to Complete

---

# Permission Manager

Every action must be verified.

Permissions include

Filesystem

Internet

Camera

Microphone

Clipboard

Desktop Control

Automation

System Commands

No module may bypass permission checks.

---

# Logging

Every important event should be logged.

Categories

INFO

WARNING

ERROR

DEBUG

SYSTEM

USER

Logs should support debugging,

not surveillance.

---

# Core Rules

The Core never performs AI reasoning.

The Core never manipulates the UI.

The Core never executes tools.

The Core never stores business data.

The Core coordinates.

Modules execute.

---

# Anti-Patterns

The following are prohibited.

Module-to-module direct dependencies.

Business logic inside Core.

Hardcoded AI providers.

Circular dependencies.

Duplicated workflows.

Global mutable state.

Blocking operations inside Event Bus.

---

# Future Expansion

The Core is designed to support:

Distributed execution

Cloud synchronization

Multi-device communication

Multi-agent collaboration

Plugin marketplace

Local AI orchestration

Robotics

Smart home integration

without requiring architectural redesign.

---

# Final Principle

The Core should remain almost unchanged even after years of development.

Most future features should be implemented as modules,

not modifications to the Core.

A stable Core enables an evolving ecosystem.

---

# Document History

## v0.0.2

- Clarified that the Core owns the single Global State; Orb and Voice are Views, not independent state machines.
- Declared Event-Driven Architecture as a Core-level principle, with a canonical example flow.

## v0.0.1

- Initial Core Engine specification created.

---

# Future Updates

- Thread architecture

- Async execution model

- Dependency Injection container

- Sequence diagrams

- Boot sequence diagram

- Event lifecycle

- Performance optimization strategy

- Dead Letter Queue for Event Bus handlers that repeatedly fail (deferred until the Plugin System exists — nothing produces repeated handler failures yet)

- Lifecycle Hooks (`before_start` / `after_start` / `before_shutdown` / `after_shutdown`) for Plugins to hook into (deferred to the Plugin System step, DOC-015)

- Event Bus Middleware chain (logging/profiling/permission interceptors between publish and handler) (deferred until a Plugin or Developer Mode tool needs to intercept events, DOC-017)

- Module Dependency Graph, validated at registration time (deferred until at least two real modules — Memory and Workflow — exist to have a dependency between)

- Formal state transition table for `StateManager` (`can_transition()` / `force_transition()`) once a real invalid-transition rule is defined (none exists yet — DOC-003 documents a typical flow, not a forbidden-transitions list)