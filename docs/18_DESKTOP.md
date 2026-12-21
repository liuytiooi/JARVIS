# Desktop = Environment, Orb = Entity

This document defines the Environment JARVIS operates within: monitor layout, docking, overlays, and screen understanding.

The Orb itself — its appearance, animations, state visualization, and AI Council rendering — is defined exclusively in DOC-012 (Orb System). That content previously duplicated here has been moved there to keep a single source of truth.

---

# Implementation Status (v0.1)

Status

Stable

Implemented (`desktop/`): window/monitor enumeration (`ctypes`/`user32.dll`), the state overlay and notifications (`tkinter`), reachable from Workflow via the `desktop.notify` Tool (`plugins/desktop_tools`). See CHANGELOG [v0.1.0] for the full implementation summary.

Known Limitation

Resolved: terminal input waits on a worker thread, and the `voice` command uses
a dedicated COM-safe recognition worker. The main thread continues processing
Tk events in both cases, so the overlay and timed notifications remain
responsive. Wake-word and always-listening voice modes are still future work.

---

# Screen Share Intelligence

JARVIS understands the user's desktop through contextual visual analysis.

Rather than requiring screenshots to be manually explained,

JARVIS observes the visible workspace when permission has been granted.

---

# Philosophy

Seeing is context.

Context improves reasoning.

The desktop becomes another source of understanding.

---

# Screen Understanding Pipeline

Desktop

↓

Current Monitor

↓

OCR

↓

Window Detection

↓

Cursor Tracking

↓

Focused Application

↓

Visual Context

↓

AI Council

↓

Response

---

# Available Context

Visible Windows

Error Messages

Application Layout

Selected Text

Mouse Position

Focused Window

Terminal Output

Browser Content

Console Logs

Dialog Boxes

System Notifications

---

# Intelligent Troubleshooting

Example

User

"Why isn't VALORANT starting?"

↓

Desktop Analysis

↓

OCR

↓

Window Detection

↓

Running Processes

↓

System Logs (Permission Required)

↓

Internet Research (Optional)

↓

AI Council

↓

Diagnosis

↓

Suggested Fix

↓

User Confirmation

↓

Execution

JARVIS understands both what the user says and what the user sees.

---

# Guided Assistance

Instead of saying

"Click Settings."

JARVIS can say

"I've highlighted the Settings button."

↓

Highlight appears.

↓

Mouse guidance appears.

↓

User follows naturally.

---

# Smart Highlighting

JARVIS may highlight

Buttons

Menus

Errors

Warnings

Input Fields

Selected Regions

Workflow Steps

Highlights disappear automatically after completion.

---

# Cursor Awareness

The Vision System tracks

Cursor Position

↓

Hover Target

↓

Selected Objects

↓

Current Interaction

↓

User Intent

allowing more precise explanations.

---

# Live Workspace Reasoning

Desktop understanding combines

Vision

↓

Voice

↓

Memory

↓

Workflow Context

↓

AI Council

↓

Response

The more context available,

the more accurate the assistance becomes.

---

# Future Expansion

Multiple Monitor Analysis

3D Workspace Understanding

AR Desktop Assistance

Gesture-guided Tutorials

Collaborative Screen Sharing

Remote Assistance

Live Code Analysis

Real-time UI Understanding

---

# Adaptive Desktop Mode

JARVIS automatically adapts its desktop behavior based on the user's monitor configuration.

The experience should remain consistent regardless of hardware.

---

# Single Monitor Mode

When only one monitor is available,

JARVIS avoids occupying valuable workspace.

Default State

↓

Collapsed Orb

↓

Transparent Overlay

↓

Minimal Resource Usage

↓

Always Available

The Orb remains docked to a screen edge or user-defined location.

It should occupy only a very small portion of the desktop.

---

# Single Monitor Workflow

Collapsed Orb

↓

Wake Word

or

Double Clap

or

Gesture

↓

Orb Expands

↓

Conversation Begins

↓

Task Execution

↓

Overlay Appears

↓

Task Finished

↓

Orb Returns

↓

Collapsed State

The user should never need to manually minimize JARVIS.

---

# Overlay Workspace

Instead of permanently occupying screen space,

JARVIS temporarily creates an intelligent overlay.

Possible Overlays

Calendar

Study Dashboard

Code Assistant

AI Chat

Notifications

Time Hacker

Quick Actions

Overlays automatically disappear after use unless pinned by the user.

---

# Auto Collapse

After a configurable period of inactivity,

JARVIS automatically returns to its compact state.

Example

Interaction Finished

↓

10 Seconds

↓

Orb Shrinks

↓

Transparency Increased

↓

Idle Animation

↓

Collapsed Mode

The transition should feel smooth and natural.

---

# Multi Monitor Mode

When multiple monitors are available,

JARVIS automatically creates a dedicated home on the secondary display.

Primary Monitor

↓

User Workspace

Secondary Monitor

↓

JARVIS Home

No manual configuration should be required.

---

# Dynamic Mode Switching

JARVIS detects monitor configuration changes in real time.

Examples

Second Monitor Connected

↓

Move Home to Secondary Display

---

Second Monitor Removed

↓

Collapse into Single Monitor Mode

↓

Preserve Current Workflow

The transition should not interrupt ongoing work.

---

# User Preferences

Users may customize

Dock Position

Default Size

Transparency

Animation Speed

Always Visible

Auto Collapse Delay

Overlay Style

Home Monitor

Every preference can be adjusted independently.

---

# Final Principle

JARVIS should adapt to the user's workspace,

never force the user to adapt to JARVIS.

Whether using one monitor or many,

the experience should feel equally natural,

efficient,

and unobtrusive.
