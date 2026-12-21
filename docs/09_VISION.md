---
Title: Vision System
Version: v0.0.2
Status: Draft
Last Updated: 2026-08-03
Author: JARVIS Project
---

# Vision System

> "An intelligent assistant should understand not only words, but also the world it can see."

---

# Implementation Status (v0.1)

Status

Stable (camera/screen groundwork), OCR and Face/Object Detection deferred

Implemented (`vision/`): `CameraProvider` interface with an OpenCV-backed local provider (same provider-based discipline as Voice's `STTProvider`), camera device enumeration/selection via `pygrabber` (mirrors `voice/devices.py`), real screen capture (`PIL.ImageGrab`) and cursor tracking (`ctypes`/`user32.dll`, no new dependency). Workflow can call both `vision.cursor` and `vision.camera.capture`; typing `camera` captures one frame and reports its size. The camera provider is closed during shutdown.

Deferred, both for the same reason -- they need an extra asset this machine doesn't have installed, not a code limitation:

- **OCR**: Windows' own OCR API (`winsdk`) has no Python 3.14 wheel yet; `pytesseract` installs fine but needs the separate Tesseract engine binary, which isn't installed.
- **Face/Object Detection**: `opencv-python` 5.x (the version that actually works on this Python 3.14 install -- 4.x fails to import here) dropped the classic bundled Haar cascade (`cv2.CascadeClassifier`) in favor of `cv2.FaceDetectorYN`, a DNN model that must be downloaded separately (not bundled in the wheel).

No real camera exists on this machine (confirmed by the user) -- `cv2.VideoCapture` opens a phantom device (`"OMEN Cam & Voice"`, likely an HP OMEN software artifact) that returns solid-black frames. `CameraProvider`/`OpenCvCameraProvider` are built and tested against this reality (device-not-found and camera-unavailable paths are real and verified); real camera capture is deferred until the user has a webcam (see `config.json`'s `camera_device` key).

---

# Camera Interaction Goal

The camera's primary user-facing purpose is hands-free desktop control. Hand
tracking should move a virtual pointer and support pinch/grab, drag, and release
for the JARVIS Orb and desktop windows. This is a camera-based way to perform
actions that otherwise require the mouse; OCR and scene description are not
the first camera milestone.

The current code provides device selection and one-frame capture. A tested
controller now maps normalized hand positions to the virtual desktop and pinch
transitions to mouse down/up, and a camera session can feed frames into an
injected hand tracker. The actual hand landmark detector and app integration
remain unimplemented and need a real webcam for hardware validation. Video
frames should be processed in memory; recording is not required for gesture
control.

---

# Purpose

The Vision System enables JARVIS to perceive and understand the user's environment.

Rather than relying solely on text or voice,

JARVIS continuously interprets visual information from cameras, displays, and the desktop.

Vision transforms JARVIS from a conversational assistant into an interactive operating partner.

---

# Mission

Understand the user's environment.

Recognize intentions through visual context.

Enable natural interaction without requiring explicit commands.

---

# Vision Philosophy

Humans communicate with far more than language.

A glance,

a hand movement,

a screen,

or an open application

all contain valuable information.

The Vision System exists to understand those signals.

---

# Core Components

The Vision System consists of several independent modules.

• Camera Vision

• Screen Understanding

• OCR

• Gesture Recognition

• Face Detection

• Object Detection

• Cursor Tracking

• Window Recognition

• Scene Analysis

Each module may operate independently or together.

---

# Module → Tool → Driver

Vision is a Module (DOC-002, Layer 6). The items above are internal capabilities, not directly-callable top-level Tools. Each is exposed to the Tool Manager (DOC-007) as a Tool that wraps a hardware or OS driver.

Vision Module

↓

OCR Tool

↓

Gesture Recognition Tool

↓

Camera Tool

↓

Camera / Screen Capture Driver

The Workflow Engine requests a capability from the Vision Module; the Module resolves it to the correct Tool.

---

# Camera Vision

The webcam allows JARVIS to observe the physical environment.

Possible capabilities

User Presence

Hand Tracking

Body Pose

Object Detection

Face Position

Head Direction

Lighting Conditions

Motion Detection

---

# Screen Understanding

JARVIS understands what appears on the monitor.

Examples

Open Applications

Buttons

Menus

Errors

Dialog Boxes

Progress Bars

Code Editors

Documents

Videos

Games

Unlike OCR,

Screen Understanding focuses on interface comprehension.

---

# OCR

Text is extracted from

Images

PDFs

Videos

Desktop Windows

Camera Frames

Screenshots

The extracted text becomes available to every module.

---

# Gesture Recognition

The Vision System recognizes predefined gestures.

Examples

Open Hand

↓

Wake JARVIS

---

Closed Fist

↓

Cancel Action

---

Pointing

↓

Select Window

---

Thumbs Up

↓

Confirm

---

Thumbs Down

↓

Reject

Future gestures can be added without modifying the Core.

---

# Clap Detection

Vision may work together with the Voice System.

Example

Two Claps

↓

Wake Sequence

↓

Orb Appears

↓

Voice Listening

Clap detection may use

Camera

Microphone

or both.

---

# Cursor Tracking

JARVIS knows

Mouse Position

Cursor Movement

Selected Objects

Hovered Elements

This allows more natural assistance.

Example

"Explain this."

↓

Cursor Position

↓

Screen Understanding

↓

AI Explanation

---

# Window Recognition

JARVIS identifies

VS Code

Browser

Terminal

Discord

Explorer

Games

PDF Viewer

Current active window becomes additional context.

---

# Scene Analysis

The Vision System combines multiple observations.

Example

VS Code

+

Python File

+

Terminal Error

+

Cursor Position

↓

User is debugging Python.

Context is inferred,

not explicitly requested.

---

# Vision Pipeline

Camera / Screen

↓

Frame Capture

↓

Object Detection

↓

OCR

↓

Screen Understanding

↓

Context Generation

↓

Memory Update

↓

Workflow Engine

↓

JARVIS Response

---

# Integration

Vision integrates with

Memory

Workflow

Desktop

Time Hacker

Voice

Orb

Automation

Study

Every visual observation may enrich context.

---

# Privacy

The Vision System operates under strict user control.

Users decide

When Vision is enabled.

Which camera is used.

Whether screenshots are stored.

Whether OCR results are remembered.

No image is permanently stored unless requested.

---

# Performance Strategy

Vision processing should minimize resource usage.

Adaptive FPS

Background Detection

GPU Acceleration

Event-based Analysis

Region-of-Interest Processing

Only necessary information should be processed.

---

# Future Expansion

Eye Tracking

Multi-camera Support

3D Gesture Recognition

AR Integration

Emotion Recognition (Optional)

Depth Camera Support

Multiple Monitor Awareness

Robot Vision

---

# Final Principle

Vision is not about watching users.

Vision is about understanding context.

The more naturally JARVIS understands the environment,

the less users need to explain.

---

# Future Ideas

Desktop Semantic Understanding

Real-time Screen Annotation

Visual Workflow Detection

Smart Error Diagnosis

Context-aware Cursor Assistance

Visual Study Assistant

Coding Assistant Vision

Presentation Assistant

Object Memory

Workspace Recognition

---

# Desktop Vision

Unlike traditional computer vision,

Desktop Vision understands graphical user interfaces.

Capabilities

- Window Detection
- Button Recognition
- Icon Recognition
- Error Detection
- Code Understanding
- Game State Recognition
- Multi-monitor Awareness
- Cursor Context
