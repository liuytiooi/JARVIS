---
Title: Time Hacker
Version: v0.0.1
Status: Draft
Last Updated: 2026-08-03
Author: JARVIS Project
---

# Time Hacker

## Implementation Status (v0.1.x)

The first Focus Session slice is implemented. The user can start one
session-only countdown with an optional goal, check remaining time, end it
early, and receive a desktop notification when it ends. It does not detect or
block applications, mute notifications, or persist sessions across restarts.

App Detection groundwork is also implemented. JARVIS polls the active Windows
window title once per second and publishes `ActiveWindowChanged` only when the
title changes. The title is held only as the current in-memory value and event
payload; it is not saved or sent to an AI provider. `focus app` displays the
current active window title on demand.

Distraction Detection is implemented as a configurable keyword check against
the active window title during a focus session. The default keywords are
`youtube shorts`, `tiktok`, and `instagram reels`; override them with
`time_hacker_distraction_keywords` in `config.json`. A matching title produces
one gentle notification per window title and a local
`PotentialDistractionDetected` event. It never blocks the application.

> "People do not lose time.
> They lose attention."

---

# Purpose

Time Hacker (TH) is the attention protection system of JARVIS.

Unlike traditional productivity applications,
Time Hacker does not focus on tracking time.

Its purpose is to protect the user's attention before it is lost.

The system observes behavior,
predicts distraction,
and provides interventions that help the user regain control.

---

# Mission

Protect attention.

Reduce impulsive behavior.

Support intentional action.

Allow users to choose consciously.

---

# Vision

One day,
people should no longer rely on willpower alone.

Instead,

their digital environment should naturally encourage better decisions.

---

# Philosophy

Traditional productivity apps analyze the past.

Time Hacker changes the future.

Instead of asking

"How many hours did you waste?"

Time Hacker asks

"Can we prevent wasting those hours in the first place?"

---

# Core Principles

## Structure over Willpower

Human willpower is limited.

Systems should reduce unnecessary decisions.

---

## Prevention over Analysis

Intervene before distraction,

not after regret.

---

## Guidance over Restriction

Users always keep the final choice.

Time Hacker never forces.

It assists.

---

## Adaptation over Repetition

Every user behaves differently.

Interventions continuously evolve.

---

# System Architecture

User

↓

Behavior Detection

↓

Context Analysis

↓

Risk Evaluation

↓

Intervention Strategy

↓

User Decision

↓

Behavior Logging

↓

Learning Engine

↓

Future Improvement

---

# Behavior Detection

The first responsibility of Time Hacker is noticing behavior.

Examples

Application Launch

Website Opened

Phone Unlock

Mouse Activity

Keyboard Activity

Window Switching

Idle Time

Notification Burst

Screen Usage

---

# Trigger Sources

Desktop Applications

Browser

Mobile Devices (Future)

System Events

Calendar

Automation

Vision Module

Voice Module

---

# Context Analysis

Behavior alone is not enough.

The system evaluates context.

Examples

Current Goal

Current Schedule

Study Session

Focus Mode

Time of Day

Open Applications

Recent Behavior

Location (Optional)

Current Workflow

---

# Risk Evaluation

Every detected behavior receives a distraction score.

Example

Open VS Code

↓

Very Low Risk

---

Open YouTube

↓

Unknown

↓

Check Title

↓

Educational?

↓

Low Risk

---

Shorts

↓

High Risk

---

Instagram Reels

↓

Very High Risk

---

# Intervention Levels

## Level 0

Observe only.

No interruption.

---

## Level 1

Gentle reminder.

Example

"You planned to study for another 20 minutes."

---

## Level 2

Decision prompt.

Example

"Do you want to continue,
or return to your current task?"

---

## Level 3

Delay System

Example

Open after 5 minutes

Cancel

Continue

---

## Level 4

Focus Recovery

Hide distracting windows.

Suggest focus mode.

Recommend a break.

---

# Intervention Types

Overlay

Voice

Orb Animation

Desktop Notification

Countdown

Reflection Question

Environmental Change

---

# Example Messages

"Is this helping your goal?"

"Will this still matter in ten minutes?"

"You've already completed 80% of today's work."

"One more task before taking a break?"

---

# Delay System

Purpose

Create friction between impulse and action.

Workflow

Open Shorts

↓

Delay

↓

Countdown

↓

Decision

↓

Continue

or

Cancel

---

# Learning Engine

Time Hacker continuously improves.

It records

Time

↓

Application

↓

Intervention

↓

Decision

↓

Outcome

↓

Learning

Over time,

messages become personalized.

---

# Attention Score

The system estimates daily attention quality.

Factors

Deep Work

Focus Time

Context Switching

Distractions

Task Completion

Recovery Time

The score exists only to provide feedback,

not competition.

---

# Focus Session

When entering Focus Mode,

Time Hacker may

Mute Notifications

Hide Social Apps

Reduce Visual Noise

Enable Study Mode

Start Ambient Audio

Activate Orb Focus Animation

---

# Recovery Mode

If prolonged distraction is detected,

Time Hacker may recommend

Walking

Stretching

Water

Deep Breathing

Rest

instead of endless work.

Recovery is productivity.

---

# Integration

Time Hacker integrates with

Memory

Workflow

Vision

Voice

Desktop

Automation

Orb

Calendar

Study

Every module provides additional context.

---

# Privacy

All behavioral data belongs to the user.

Nothing is uploaded without permission.

Users may

View Logs

Delete Logs

Disable Tracking

Export Data

---

# Future Expansion

Cross-device synchronization

Mobile attention protection

Smartwatch integration

AI-generated intervention messages

Habit prediction

Personal focus model

Adaptive environment control

---

# Final Principle

Time Hacker is not designed to stop users.

It is designed to return control to them.

Technology should not compete for attention.

It should protect it.

---

# Future Ideas

Adaptive Intervention Engine

Personal Focus Model

Weekly Reflection Reports

Automatic Habit Discovery

Attention Timeline

Focus Heatmap

Distraction Prediction

Goal-aware Intervention

AI-generated Personalized Messages

Emotion-aware Intervention

Screen Understanding Integration

Gesture-aware Intervention
