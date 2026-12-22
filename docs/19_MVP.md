---
Title: Minimum Viable Product
Document: DOC-019
Category: Development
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
  - DOC-006
  - DOC-007
  - DOC-013
  - DOC-018
Tags:
  - roadmap
  - development
  - mvp
---

# Minimum Viable Product

> "Build the smallest JARVIS that already feels like JARVIS."

---

# Purpose

The MVP defines the development roadmap of JARVIS.

The objective is not to implement every planned feature immediately.

Instead,

each version should already provide a complete and enjoyable experience,

while serving as a stable foundation for future growth.

---

# Development Philosophy

Every version must be usable.

Every version must be testable.

Every version must improve the previous one.

Features should never exist only because they are technically possible.

Each feature must contribute to the overall vision.

---

# Development Strategy

Foundation

??

Interaction

??

Automation

??

Intelligence

??

Presence

??

Ecosystem

??

JARVIS

---

# Implementation Snapshot (2026-12-21)

This document defines target releases; the codebase currently contains an
unreleased v0.1.x implementation that has progressed beyond the original
Foundation milestone.

- **Foundation and Desktop baseline:** implemented and covered by unit tests.
- **Voice groundwork:** Windows SAPI STT/TTS, audio-device selection, the
  `voice.speak` Tool, and a COM-safe dedicated recognition worker are
  implemented. The CLI has an opt-in wake-word conversation mode with a
  30-second idle timeout and supports spoken interruption with "stop" or
  "cancel".
- **Vision groundwork:** screen capture, cursor tracking, camera device selection, an OpenCV camera provider, and one-frame capture via the Workflow are implemented. Gesture cursor control has a tested controller layer; a real webcam and hand landmark detector are still needed for live interaction.
- **AI Router first slice:** OpenAI, Anthropic, and Google text adapters are implemented. Explicit `ask public ...` requests use provider fallback; `ask council ...` gathers parallel opinions, synthesizes them, and reports a lexical agreement estimate. An OpenAI-compatible local endpoint can be configured as first choice and is required for `ask private ...`; private requests fail closed without it. Suno is not part of the text router.
- **Automation first slice:** session-only countdown reminders, Core event rules, idle behavior rules, named sequential workflow profiles, and a repeated-command profile suggestion are implemented. Automation state is cleared when the app exits; field validation remains.
- **Time Hacker groundwork:** a user-controlled focus countdown supports start, status, early end, and completion notification. Active Windows window title changes are published as local Core events. Configured distraction keywords can trigger one gentle notification during a focus session; applications are never blocked. Focus sessions and window history are not persisted, and window titles are not sent to AI providers.

The CLI interaction loop and one-shot voice recognition are non-blocking for
the desktop UI: terminal and SAPI recognition each wait on dedicated workers,
while the main thread keeps Tk responsive. The next Voice target is more
accurate recognition and better wake-word detection.

---

# MVP v0.1

## Foundation

Core Architecture

Memory System (SQLite-backed ??see DOC-004)

Workflow Engine

Configuration Manager

Logger

Permission Manager

Plugin System

Event Bus

Basic Desktop Window

Orb Prototype

Mock AI Router

CLI Interface

Basic Settings

Unit Tests

Goal

A stable internal architecture.

---

# MVP v0.2

## Desktop

Transparent Overlay

Desktop Presence

Window Manager

Workspace Awareness

Multi-monitor Support

Overlay UI

Notification System

Desktop Animation

Goal

JARVIS begins to feel alive.

---

# MVP v0.3

## Voice

Wake Word

Voice Recognition

Speech Synthesis

Conversation Mode

Interrupt Detection

Basic Commands

Examples

"Jarvis"

"Open VS Code"

"What time is it?"

Goal

Natural voice interaction.

---

# MVP v0.4

## Vision

Webcam Support

Gesture Detection

Double Clap Detection

Cursor Awareness

OCR

Screen Understanding

Basic Object Detection

Goal

Visual interaction becomes possible.

---

# MVP v0.5

## Living Orb

Living Orb

Particle System

Emotion Engine

Mood System

Ambient Intelligence

Home State

Sleep State

Working State

Return Home

State Animations mapped from Core Global State (Orb holds no state of its own ??see DOC-003)

Goal

JARVIS becomes a living presence.

---

# MVP v0.6

## AI Router

Claude

GPT

Gemini

Local AI

Parallel Execution

Consensus Engine (owned by AI Router ??see DOC-005)

Confidence Score

Hybrid Routing

Local-first Routing Policy

Budget-aware Routing

Provider Health

Fallback Strategy

AI Council Visualization

Goal

Multiple AI systems function as one intelligence.

---

# MVP v0.7

## Automation

Time Trigger

Event Trigger

Behavior Trigger

Workflow Automation

Smart Suggestions

Automation Profiles

Goal

JARVIS assists proactively without reducing user control.

---

# MVP v0.8

## Time Hacker

Application Detection

Focus Protection

Intervention Messages

Delay System

Adaptive Learning

Behavior Statistics

Focus Dashboard

Goal

Protect user attention.

---

# MVP v0.9

## Study System

PDF Summary

Flashcards

Quiz Generator

Vocabulary Trainer

Review Scheduler

Learning Statistics

Study Dashboard

Exam Mode

Goal

Complete AI study assistant.

---

# MVP v1.0

## Personal Operating System

Everything integrated, including Desktop Intelligence (Live Workspace Analysis, Window Understanding, Error Recognition, Contextual Assistance, Smart Highlight, Mouse Guidance, Screen Share Intelligence ??see DOC-018), which depends on Vision, Orb, and AI Router all being available.

Voice

Vision

Desktop

Desktop Intelligence

Orb

Automation

AI Council

Plugins

Time Hacker

Memory

Security

Study

Calendar

Developer Tools

API

Goal

The first complete version of JARVIS.

---

# Feature Priority

Critical

Core

Workflow

Memory

Security

Plugin System

Voice

Desktop

AI Router

High

Vision

Study

Time Hacker

Orb

Automation

Medium

Marketplace

Themes

Developer SDK

Community Plugins

Future

Cloud

Mobile

Robot

AR

Smart Home

---

# Release Criteria

Every release must satisfy

Stable

Tested

Documented

Recoverable

Secure

Performant

Usable

No release should sacrifice quality for speed.

---

# Success Metrics

Startup Time

Memory Usage

Response Time

Voice Accuracy

Gesture Accuracy

Plugin Stability

AI Consensus Quality

User Satisfaction

Focus Improvement

Learning Improvement

Automation Success

---

# Testing Strategy

Unit Tests

Integration Tests

Workflow Tests

Plugin Tests

Performance Tests

Stress Tests

Vision Tests

Voice Tests

Security Tests

AI Consensus Tests

End-to-End Tests

---

# Continuous Improvement

Every release collects

Performance

??

Errors

??

User Feedback

??

Usage Statistics

??

AI Feedback

??

Design Improvements

??

Next Version

JARVIS evolves continuously.

---

# Future Development

v1.1

Plugin Marketplace

v1.2

AI-generated Plugins

v1.3

Multi-device Sync

v1.4

Cloud Collaboration

v1.5

Ambient Intelligence

v2.0

Personal AI Operating System

---

# Final Principle

The purpose of the MVP is not to prove that JARVIS can exist.

The purpose is to prove that JARVIS can become part of everyday life.

Every version should feel more alive,

more intelligent,

and more helpful than the previous one.

---

# Document History

## v0.0.2

- Re-sequenced v0.1?�v1.0 to match the unified development order (README.md / ROADMAP.md).
- Added Automation as its own version (v0.7).
- Folded Desktop Intelligence into v1.0 (depends on Vision, Orb, and AI Router).

## v0.0.1

- Initial MVP roadmap created.
- Defined development phases from v0.1 to v1.0.
- Introduced Hybrid AI, Living Orb, and Screen Share Intelligence milestones.
- Established release criteria and testing strategy.

---

# Recommended Development Order

The recommended implementation order is designed to minimize dependencies
and ensure that every completed module can immediately support future modules.

---

Foundation

??

Core

??

Memory

??

Workflow

??

Plugin System

??

Desktop Environment

??

Voice System

??

Vision System

??

Living Orb

??

AI Router

??

Automation

??

Time Hacker

??

Study System

??

JARVIS v1.0

---

# Why This Order?

Core

??

Provides the foundation for every subsystem.

Memory

??

Allows every module to retain context.

Workflow

??

Coordinates all interactions.

Plugin System

??

Makes future features modular.

Desktop

??

Creates the user environment.

Voice

??

Enables natural communication.

Vision

??

Provides contextual understanding.

Orb

??

Brings the desktop to life.

AI Router

??

Coordinates multiple AI providers.

Automation

??

Allows proactive assistance.

Time Hacker

??

Protects user attention.

Study System

??

Demonstrates practical real-world value.

---

Changing this order is possible,

but may introduce unnecessary complexity.

                 Core
                   ??
        ?��??�?�?�?�?�?�?�?�?�?��??�?�?�?�?�?�?�?�?�??
        ??                    ??
     Memory              Workflow
        ??                    ??
        ?��??�?�?�?�?�?�?�?�?�?��??�?�?�?�?�?�?�?�?�??
                   ??
             Plugin System
                   ??
      ?��??�?�?�?�?�?�?�?�?�?�?�?��??�?�?�?�?�?�?�?�?�?�?�??
      ??           ??           ??
   Desktop      Voice       Vision
      ??           ??           ??
      ?��??�?�?�?�?�?��??�?�?�?�?��??�?�?�?�?��??�?�?�?�?�??
             ??          ??
            Orb     AI Router
                 ??
          Automation
                 ??
          Time Hacker
                 ??
          Study System
                 ??
            JARVIS v1.0
