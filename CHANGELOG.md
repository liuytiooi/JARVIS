# Changelog

All notable changes to the JARVIS project are documented in this file.

This project follows a custom development process where the architecture is fully designed before large-scale implementation begins.

---

# Versioning

JARVIS follows the version format:

MAJOR.MINOR.PATCH

Example

v1.2.3

- MAJOR
  Large architectural changes or major public releases.

- MINOR
  New systems or major features.

- PATCH
  Bug fixes, optimizations, documentation improvements.

---

# Development Stages

The project evolves through four major stages.

## Stage 0 — Planning

Designing the complete architecture.

No large-scale implementation.

Focus:

- Philosophy
- Architecture
- Documentation
- System Design
- Future Expansion

---

## Stage 1 — Foundation

Core systems become operational.

Examples

- Core Engine
- Event Bus
- Workflow Engine
- Plugin System
- Memory

---

## Stage 2 — Intelligence

Adding intelligence.

Examples

- Vision
- Voice
- Screen Understanding
- Multi-AI
- Time Hacker

---

## Stage 3 — Evolution

Continuous learning.

Examples

- Long-term Memory
- Adaptive Automation
- Personalization
- Local AI
- Plugin Marketplace

---

# [Unreleased]

## Planned

- Voice
- Vision
- Orb
- AI Router
- Automation
- Time Hacker
- Study System

## Documentation Updated

- Updated README, ROADMAP, and DOC-019 to distinguish the planned release
  sequence from the actual unreleased implementation snapshot.
- Recorded the implemented Voice and Vision groundwork and their remaining
  scope.
- Identified the non-blocking interaction loop as the next implementation
  target; OCR remains deferred until an OCR engine is deliberately chosen and
  installed.
- Updated the Voice implementation snapshot with opt-in wake-word conversation,
  spoken interruption, cancellable listening, and provider recovery.
- Recorded configurable wake aliases and stricter wake-word matching.
- Added opt-in double-clap wake using microphone amplitude analysis. Camera
  capture remains deferred until webcam hardware is available.

## Added

- Added Automation slices for session-only countdown reminders, Core event
  rules, idle behavior rules, and named sequential workflow profiles. Event
  and idle notifications are delivered on the main thread; idle rules rearm
  on new user activity. Repeated non-sensitive commands now prompt the user
  to consider saving a workflow profile; the suggestion engine stores only
  short command fingerprints in session memory.
- Added the first Time Hacker Focus Session slice with a user-controlled
  countdown, status, early end, optional goal, and completion notification.
- Added active Windows window detection to Time Hacker. Title changes publish
  local Core events and are not persisted.
- Added a configurable distraction keyword check during active focus sessions.
  It publishes a local event and gives one gentle notification without
  blocking the detected application.
- Added wake-word conversation mode with configurable aliases (`jarvis` and
  `자비스` by default), optional `Hey` greeting, follow-up speech, and idle
  timeout.
- Added tests for wake phrase boundaries, Korean alias handling, transient STT
  failures, provider recreation, listening cancellation, and speech interruption.
- Added opt-in double-clap wake detection with tests for single claps, valid
  double-clap timing, and sustained loud sounds.
- Added the `vision.camera.capture` Tool and `camera` CLI workflow to take one
  frame and report its dimensions. Camera resources close during shutdown.
- Clarified the camera milestone: gesture-based virtual pointer and drag
  control for the Orb and desktop windows, with in-memory frame processing.
- Standardized API key names in `.env` and `.env.example` for OpenAI,
  Anthropic, Google, and Suno.
- Added the first API Router slice with role-based provider preference,
  fallback, explicit cloud-request opt-in, and fail-closed private routing.
  Provider tests use stub transports and make no external requests.
- Added a tested hand-to-pointer controller and camera session interface for
  pinch-to-grab/drag/release. A concrete hand landmark detector remains future
  work pending hardware/model selection.

## Changed

- Moved CLI input waiting to a daemon worker thread. The main thread now pumps
  Tk events while the terminal is idle, keeping the Desktop overlay and timed
  notifications responsive.
- Added `STTWorker`, which creates and uses the Windows SAPI recognizer on a
  dedicated COM thread. One-shot voice recognition no longer blocks the
  desktop UI; SAPI startup errors are returned to the interactive caller.
- Limited wake-word activation to an exact alias at the start of the recognized
  utterance, reducing accidental activation from words that contain `jarvis`.

---

# [v0.1.0] — Foundation + Desktop (first real implementation)

Date

2026-08-03

## Summary

The first actual code. Everything before this entry was architecture and planning documents; everything from here on is real, running, tested software. Implemented in order: Core → Memory → Workflow → Plugin (with Tool Manager) → Desktop. 89 tests, all passing.

## Added

- **Core** (`core/`): the single Global State (DOC-003), a synchronous Event Bus, Service/Module Registry, Permission Service (in-memory, ALLOW/DENY/ASK), Config Manager (`.env` + `config.json`), Logger (with custom SYSTEM/USER levels), Lifecycle Manager. Deliberately deferred: Task Queue, Scheduler, Health Monitor, Recovery Engine (nothing to schedule/recover yet).
- **Memory** (`memory/`): SQLite-backed store for Session/Long-Term/Project/Preference/Skill Memory, plus in-process (non-persisted) Working Memory. Publishes `MemoryUpdated`.
- **Workflow** (`workflow/`): plans and executes tasks, drives Core's Global State through its full lifecycle (`LISTENING → UNDERSTANDING → PLANNING → WORKING → RESPONDING → IDLE`), publishes DOC-002's canonical event flow. `RuleBasedPlanner` stands in for the real AI Router (DOC-019's "Mock AI Router").
- **Tools + Plugins** (`tools/`, `plugins/`): `Tool` interface, `ToolManager` (permission-checked execution, publishes `ToolExecuted`), `PluginManager`/loader (manifest + `importlib`-based discovery). Two real installed plugins: `memory_tools`, `desktop_tools`.
- **Desktop** (`desktop/`): window/monitor enumeration via `ctypes`/`user32.dll` (no `pywin32` dependency), a live state overlay and auto-dismissing notifications via `tkinter` (no new GUI dependency). The overlay repaints on every Core `StateChanged` event — the Global State is visible, not just logged.
- `main.py`: a CLI that exercises the full stack (Core → Memory → Desktop → Tools → Plugins → Workflow) end to end.

## Status

Core / Memory / Workflow / Plugin / Desktop: **Stable**.

## Known Limitation

`main.py`'s CLI loop blocks on a synchronous `input()`. The desktop overlay repaints correctly on every state change during a request, but nothing pumps the Tk event loop while idle waiting for the next line, so Windows may flag the window "Not Responding" during a long pause even though nothing is actually wrong. Expected to resolve naturally once the Voice step introduces real concurrency (continuous listening needs a background thread/async loop anyway) — already anticipated in DOC-003's Future Updates ("Async execution model", "Thread architecture").

## Notes

A real bug was caught only by actually running the app, not by the unit suite: `desktop.shutdown()` closed the overlay before `core.shutdown()` published one final `StateChanged`, so the (still-subscribed) handler tried to repaint an already-destroyed widget. `EventBus` swallows handler exceptions, so nothing failed loudly — it just logged an `ERROR` on every clean shutdown. Fixed by unsubscribing before closing, with a `caplog`-based regression test added so it can't silently come back.

**Correction, confirmed during the Vision phase**: the overlay was rendering correctly the whole time. The original screenshot attempt used a PowerShell/.NET `Screen.PrimaryScreen.Bounds` capture, which reported 2560x1440; the real display is 3840x2160. Cropping to the "bottom-right corner" using the wrong resolution looked at the wrong pixels. A Python-native capture (`PIL.ImageGrab.grab()`, added in the Vision phase) captures the real 3840x2160 desktop correctly and shows the overlay exactly as designed: a dark rounded box reading "● idle" in blue, docked to the real bottom-right corner. Visually confirmed, not just functionally.

---

# [v0.0.2] — Consistency Pass

Date

2026-08-03

## Summary

The first full documentation review surfaced ten architectural contradictions between documents written independently during Genesis. This version resolves all of them. No new systems were designed — existing designs were made internally consistent.

## Added

- Local-First Routing Policy in the AI Router (sensitive data is mandatorily routed to Local AI, not merely as an offline fallback).
- "Role ≠ Provider" principle: AI roles (Architect, Engineer, Researcher, Reviewer) are never bound to a fixed provider; the Router assigns the Best Available Model at execution time.
- "Tool vs Plugin" relationship: Plugin is the deployment unit, Tool is the execution unit. A Plugin registers one or more Tools with the Tool Manager.
- "Global State, Not Local State" principle: the Core Engine owns the single Global State; Orb and Voice are Views that render it, not independent state machines.
- "Module → Tool → Driver" layering for Vision and Voice.
- "Orb = Entity, Desktop = Environment" principle separating DOC-012 and DOC-018.
- MVP Storage Backend decision for Memory System: SQLite for v0.1, with a defined migration path toward Vector DB / Hybrid.
- Automation as its own MVP version (v0.7) — previously undefined as a milestone despite having a full spec (DOC-013).
- Local-First Routing Policy rewritten as capability preferences ("Prefer Coding-Specialized Model") instead of fixed provider names, so a future model swap never requires a doc change.
- Explicit "Event-Driven Architecture" declaration in the Core Engine: every module communicates only through the Event Bus, never by direct method calls outside the DOC-002 layer chain.

## Changed

- Unified the development order across README.md, ROADMAP.md, and DOC-019 (MVP), which previously disagreed on the position of Desktop, Voice, and Vision. Single authoritative order: Foundation → Core → Memory → Workflow → Plugin → Desktop → Voice → Vision → Orb → AI Router → Automation → Time Hacker → Study → v1.0.
- Renumbered ROADMAP.md phases (1–11) and re-sequenced DOC-019 MVP versions (v0.1–v1.0) to match the order above.
- Moved all Orb-specific content (Living Orb, Orb State Evolution, Living Presence, AI Council Visualization, Council Formation, AI Status Indicators, Confidence Visualization) from DOC-018 (Desktop) into DOC-012 (Orb), removing the duplication between the two documents.
- Repositioned the Permission Engine in DOC-014 (Security) as a Core-internal service (matching DOC-003), rather than an independent architectural layer sitting above the Workflow Engine.
- Consensus Engine is now explicitly owned by the AI Router; the AI Council is documented as a stateless execution group, not a persistent entity.

## Improved

- DOC-005, DOC-012, DOC-016, and DOC-018 now mark all Claude/GPT/Gemini role examples as illustrative rather than fixed mappings.

## Removed

- Duplicate Orb/AI-Council-visualization content from DOC-018.
- AI Router from the Phase 1 / Foundation major-systems list (it now has its own phase, so it no longer appears twice in the roadmap).

## Fixed

- Contradiction between DOC-002 (Architecture layer/dependency rules) and DOC-014 (Security pipeline diagrams) regarding where permission checking and the AI Firewall sit relative to the Workflow Engine and AI Router.

## Notes

This version exists because writing twenty-one documents independently, even from one consistent philosophy, produces drift. Future documents should reference this changelog and the decisions above rather than re-deriving them.

---

# [v0.0.1] — Genesis

Date

2026-08

## Added

- Project initialized.
- Repository structure defined.
- README created.
- Initial project philosophy drafted.
- Mission statement.
- Vision statement.
- High-level architecture.
- Core principles.
- Long-term goals.
- Initial documentation structure.

---

## Notes

This version marks the beginning of the JARVIS project.

The primary goal is to establish a stable architectural foundation before implementing advanced functionality.

Every future version should prioritize maintainability, modularity, and scalability over feature quantity.

---

# Future Changelog Policy

Every version must contain:

- Summary
- Added
- Changed
- Improved
- Removed
- Fixed
- Notes

Nothing is too small to document if it changes project behavior.
