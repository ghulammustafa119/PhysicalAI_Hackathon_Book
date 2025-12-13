#!/bin/bash

# Script to download SKILL.md files for missing skills from GitHub
# Based on the structure at https://github.com/panaversity/ai-native-software-development/tree/main/.claude/skills

set -e  # Exit on any error

# Define the GitHub repository URL
GITHUB_BASE="https://raw.githubusercontent.com/panaversity/ai-native-software-development/main/.claude/skills"

# Array of missing skill directories to process
MISSING_SKILLS=(
    "code-validation-sandbox"
    "frontend-design"
    "notebooklm-slides"
    "session-intelligence-harvester"
)

echo "Downloading SKILL.md files for missing skills from GitHub..."

for skill in "${MISSING_SKILLS[@]}"; do
    echo "Processing missing skill: $skill"

    # Create directories if they don't exist
    mkdir -p ".claude/skills/$skill/reference"
    mkdir -p ".claude/skills/$skill/scripts"
    mkdir -p ".claude/skills/$skill/templates"

    # Download the SKILL.md file
    if curl -s -f -o ".claude/skills/$skill/SKILL.md" "$GITHUB_BASE/$skill/SKILL.md" 2>/dev/null; then
        echo "  ✓ Downloaded .claude/skills/$skill/SKILL.md"
    else
        echo "  ⚠ Failed to download .claude/skills/$skill/SKILL.md - creating a basic one"
        # Create a basic SKILL.md file if download fails
        cat > ".claude/skills/$skill/SKILL.md" << EOF
---
name: $skill
description: This skill should be used when... Use when...
---

# $skill

## Overview

TODO: Add overview for this skill

## When to Use This Skill

TODO: Add when to use information

## Workflow

TODO: Add workflow steps

EOF
    fi

    echo ""
done

echo "Completed downloading SKILL.md files for missing skills!"
echo ""
echo "Total skills now in directory: $(find .claude/skills -maxdepth 1 -type d | wc -l)"