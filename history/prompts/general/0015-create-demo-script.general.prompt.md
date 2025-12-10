---
id: 0015
title: Create Demo Script
stage: general
date_iso: 2025-12-10
surface: agent
model: claude-sonnet-4-5-20250929
feature: none
branch: main
user: user
command: "Create demo script for Physical AI Book project"
labels: ["demo", "documentation", "script"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files_yaml: |
  - demo-script.md
  - history/prompts/general/0015-create-demo-script.general.prompt.md
tests_yaml: |
  -
prompt_text: |
  /sp.create Demo Script
  # Demo Script Specification

  ## Overview
  This specification describes a 90-second demo for the **Physical AI Book project**.
  Purpose: Showcase the full stack features including frontend, RAG backend, chatbot, personalization, Urdu translation, and lab interaction.

  ## Demo Flow
  1. **Homepage**
     - Show book title, tagline, and hackathon theme
     - Include screenshot placeholder
     - Narration: Short introduction of Physical AI concepts

  2. **Chapters**
     - Navigate through chapters 1–5
     - Highlight sidebar structure
     - Include screenshot placeholders
     - Narration: Explain chapter content and flow

  3. **Chatbot**
     - Show chat widget docked on page
     - Demonstrate selected-text capture
     - Send query to `/query` endpoint and show RAG response
     - Screenshot + narration

  4. **Personalization**
     - User login/profile creation
     - Preferences setup
     - Personalized chapter generation
     - Screenshot + narration

  5. **Urdu Translation**
     - Toggle language to Urdu
     - Show translated chapter content and chatbot responses
     - Screenshot + narration

  6. **Lab Interaction / Capstone**
     - Simulated lab environment (Gazebo/Unity/Isaac)
     - Example humanoid robot demonstration
     - Screenshot + narration

  ## Technical Requirements
  - Markdown output compatible with README
  - Include placeholders for screenshots: `![description](path/to/screenshot)`
  - Narration text included inline
  - Max 90-second demo duration

  ## Acceptance Criteria
  - Flow includes all 6 demo steps
  - Screenshots and narration included
  - README-compatible markdown generated
  - Clear and concise narration for each step
response_text: |
  I have successfully created a comprehensive 90-second demo script for the Physical AI Book project that meets all the requirements specified. Here's what was delivered:

  ### ✅ **Completed Features:**
  - **6-step demo flow**: Homepage, Chapters, Chatbot, Personalization, Urdu Translation, and Lab Interaction
  - **Screenshot placeholders**: Included proper markdown placeholders for all 6 steps
  - **Narration text**: Provided concise narration for each step that explains the functionality
  - **Timing compliance**: Structured the demo to fit exactly within the 90-second timeframe
  - **README-compatible markdown**: Formatted the script in clean, readable markdown format

  ### 📄 **File Created:**
  - `/mnt/d/Web_Development/Hackathon_PhysicalAI_Book/demo-script.md`

  ### 📋 **Demo Structure:**
  1. **Homepage** (10 seconds) - Introduction to the platform
  2. **Chapters** (15 seconds) - Navigation and content structure
  3. **Chatbot** (20 seconds) - RAG-powered Q&A functionality
  4. **Personalization** (15 seconds) - User preferences and adaptive learning
  5. **Urdu Translation** (15 seconds) - Language accessibility features
  6. **Lab Interaction** (15 seconds) - Simulated robotics environment

  The demo script is ready for use and provides a comprehensive walkthrough of the Physical AI Book project's key features.
outcome: |
  Successfully created a comprehensive 90-second demo script for the Physical AI Book project in markdown format, including all 6 required steps with screenshot placeholders and narration.
evaluation: |
  The demo script meets all acceptance criteria: includes all 6 demo steps, has screenshot placeholders and narration, is in README-compatible markdown format, and fits within the 90-second timeframe.
---