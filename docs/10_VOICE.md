---
Title: Voice System
Version: v0.0.2
Status: Draft
Last Updated: 2026-08-03
Author: JARVIS Project
---

# Voice System

> "The most natural interface is conversation."

---

# Implementation Status (v0.1.x)

Windows SAPI speech recognition and synthesis, audio-device selection, and the
`voice.speak` Tool are implemented. Interactive recognition runs through a
dedicated `STTWorker`: the SAPI COM provider is created and used on that worker
thread, while the main thread continues to process desktop UI events.

The `voice` command handles one recognition request at a time. The CLI also
provides an opt-in `wake` mode: it listens for `jarvis` or `자비스` by default
and also accepts `Hey Jarvis`. It forwards the phrase that follows and accepts
follow-up utterances until 30 seconds of silence. Enter `wake` again to stop
the mode. The alias list can be changed with `voice_wake_words` in `config.json`.
Double-clap wake is available by entering `clap`; it is off by default and
uses a short-lived in-memory amplitude check. No audio is saved.
This first implementation uses repeated SAPI dictation requests; barge-in while
JARVIS is speaking is supported with the spoken commands "stop", "stop
speaking", "cancel", or "quiet". The SAPI output is purged on its owning
thread after the microphone worker signals an interruption. Listening requests
can also be cancelled through a thread-safe signal handled by the COM-owning
worker. The STT worker recreates its provider after device/backend failures,
and wake-word mode exits after three consecutive provider failures.

---

# Purpose

The Voice System enables natural spoken interaction between the user and JARVIS.

Instead of relying on keyboards and touch interfaces,

users communicate through speech,

while JARVIS listens,

understands,

responds,

and performs actions.

Voice should feel effortless,

fast,

and always available.

---

# Mission

Create the most natural communication channel between humans and JARVIS.

Reduce interaction friction.

Allow hands-free control.

Enable continuous collaboration.

---

# Philosophy

Voice is not an alternative to typing.

Voice is the primary communication method.

Typing should remain available,

but speech should become the most natural way to interact with JARVIS.

---

# Core Components

The Voice System consists of:

• Wake System

• Speech Recognition (STT)

• Intent Detection

• Conversation Manager

• Speech Synthesis (TTS)

• Conversation Memory

• Voice Activity Detection

• Noise Reduction

• Multi-language Support

---

# Module → Tool → Driver

Voice is a Module (DOC-002, Layer 6). Its capabilities are exposed as Tools, registered with the Tool Manager (DOC-007), which in turn call the underlying OS/hardware driver.

Voice Module

↓

Speech Recognition Tool (STT)

↓

Speech Synthesis Tool (TTS)

↓

Wake Word Tool

↓

Microphone Driver

The Workflow Engine never talks to the microphone directly — it asks the Voice Module for a capability, and the Module resolves it to a Tool.

---

# Wake System

JARVIS remains idle until activated.

Possible wake methods

Voice

↓

"Jarvis"

---

Double Clap

↓

Wake

---

Gesture

↓

Wake

---

Keyboard Shortcut

↓

Wake

---

Desktop Icon

↓

Wake

The Wake System supports multiple activation methods simultaneously.

---

# Wake Sequence

Idle

↓

Wake Event

↓

Orb Formation

↓

Greeting

↓

Listening

↓

Conversation

↓

Execution

↓

Standby

---

# Greeting

The greeting should be lightweight and adaptive.

Examples

"Good morning."

"Welcome back."

"I'm ready."

"What can I help you with?"

Greetings should avoid repetition and adapt to the time of day.

---

# Speech Recognition

The Voice System converts speech into structured requests.

Responsibilities

Speech Detection

Language Detection

Transcription

Command Extraction

Intent Classification

Speech recognition should operate in real time whenever practical.

---

# Voice Activity Detection

The system detects when the user begins and ends speaking.

Advantages

Lower CPU usage

Reduced latency

Improved accuracy

Natural conversation flow

---

# Conversation Manager

The Conversation Manager maintains dialogue context.

Capabilities

Follow-up questions

Clarification

Interruptions

Context preservation

Conversation recovery

Users should not need to repeat information unnecessarily.

---

# Speech Synthesis

JARVIS communicates through natural speech.

Characteristics

Clear

Calm

Professional

Adaptive

Emotionally appropriate

Speech should never sound robotic.

---

# Voice Personalization

Future versions may support

Voice Selection

Speech Speed

Pitch

Language

Accent

Response Style

Users should be able to customize the personality without affecting functionality.

---

# Command Recognition

Examples

"Jarvis, open VS Code."

↓

Launch VS Code

---

"Jarvis, summarize this PDF."

↓

Study Tool

---

"Jarvis, today's schedule."

↓

Calendar Tool

---

"Jarvis, prepare coding."

↓

Workflow Engine

↓

Prepare Coding Environment

---

# Continuous Conversation

The user should not need to repeat

"Jarvis"

before every sentence.

Example

User

"Jarvis."

↓

JARVIS

"Yes?"

↓

User

"Open VS Code."

↓

User

"And today's tasks?"

↓

User

"Also start Focus Mode."

The conversation remains active until explicitly ended or timed out.

---

# Conversation Timeout

If no interaction occurs,

JARVIS returns to standby.

Example

Listening

↓

30 Seconds Idle

↓

"Anything else?"

↓

No Response

↓

Orb Idle Animation

↓

Standby

---

# Interruptions

Users may interrupt JARVIS while it is speaking.

Example

JARVIS

"...and after that—"

↓

User

"Stop."

↓

Speech Ends Immediately

↓

Listening

Natural interruption is mandatory.

---

# Voice Pipeline

Wake Event

↓

Voice Detection

↓

Speech Recognition

↓

Intent Analysis

↓

Workflow Engine

↓

Execution

↓

Response Generation

↓

Speech Synthesis

↓

Standby

---

# Integration

Voice integrates with

Core

Memory

Workflow

Vision

Desktop

Orb

Automation

Time Hacker

Voice is another interface into the same intelligent system.

---

# Privacy

Users control

Microphone Access

Wake Methods

Voice Storage

Conversation History

Offline Recognition (Future)

No audio should be stored without permission.

---

# Future Expansion

Offline Speech Recognition

Voice Biometrics

Speaker Identification

Multi-user Support

Context-aware Speech

Emotion-aware Speech

Real-time Translation

Conversation Summaries

---

# Final Principle

Voice should feel like talking to a trusted partner,

not operating software.

The user should think about goals,

not commands.

---

# Future Ideas

Context-aware Greetings

Emotion-adaptive Responses

Multi-device Voice Handoff

Voice Shortcuts

Personal Voice Profiles

AI-generated Natural Speech

Meeting Conversation Assistant

Ambient Listening Mode (Optional)

---

# Conversation Modes

These modes are a View of the Core Global State (DOC-003), not an independent state machine. Voice never decides its own mode — it reflects whatever the Core is currently doing, the same way the Orb does.

Sleep

↓

Wake

↓

Listening

↓

Thinking

↓

Speaking

↓

Waiting

↓

Listening

↓

...

↓

Goodbye

↓

Sleep
