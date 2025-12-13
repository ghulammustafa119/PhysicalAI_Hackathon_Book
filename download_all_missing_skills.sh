#!/bin/bash

# Script to download ALL missing skills from GitHub
# Based on the structure at https://github.com/panaversity/ai-native-software-development/tree/main/.claude/skills

set -e  # Exit on any error

# Define the GitHub repository URL
GITHUB_BASE="https://raw.githubusercontent.com/panaversity/ai-native-software-development/main/.claude/skills"

# Get the complete list of skills from GitHub
echo "Getting complete list of skills from GitHub..."
GITHUB_SKILLS=($(curl -s https://api.github.com/repos/panaversity/ai-native-software-development/contents/.claude/skills | grep '"name"' | grep -v ".git" | cut -d'"' -f4))

echo "Found ${#GITHUB_SKILLS[@]} skills in GitHub repository"

# Get the list of skills in local directory
LOCAL_SKILLS=($(ls .claude/skills/ | grep -v skill.md))

echo "Found ${#LOCAL_SKILLS[@]} skills in local directory"

# Find missing skills
MISSING_SKILLS=()
for skill in "${GITHUB_SKILLS[@]}"; do
    found=0
    for local_skill in "${LOCAL_SKILLS[@]}"; do
        if [ "$skill" = "$local_skill" ]; then
            found=1
            break
        fi
    done
    if [ $found -eq 0 ]; then
        MISSING_SKILLS+=("$skill")
    fi
done

echo "Found ${#MISSING_SKILLS[@]} missing skills: ${MISSING_SKILLS[*]}"

if [ ${#MISSING_SKILLS[@]} -eq 0 ]; then
    echo "No missing skills - all GitHub skills are present locally!"
    exit 0
fi

echo "Downloading missing skills from GitHub..."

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

    # Try to download reference files
    if curl -s -f -o ".claude/skills/$skill/reference/README.md" "$GITHUB_BASE/$skill/reference/README.md" 2>/dev/null; then
        echo "  ✓ Downloaded .claude/skills/$skill/reference/README.md"
    fi

    # Try to download script files
    if curl -s -f -o ".claude/skills/$skill/scripts/README.md" "$GITHUB_BASE/$skill/scripts/README.md" 2>/dev/null; then
        echo "  ✓ Downloaded .claude/skills/$skill/scripts/README.md"
    fi

    # Try to download template files
    if curl -s -f -o ".claude/skills/$skill/templates/README.md" "$GITHUB_BASE/$skill/templates/README.md" 2>/dev/null; then
        echo "  ✓ Downloaded .claude/skills/$skill/templates/README.md"
    fi

    echo ""
done

echo "Completed downloading missing skills!"
echo ""
echo "Total skills now in directory: $(find .claude/skills -maxdepth 1 -type d | grep -v skill.md | wc -l)"
echo "Total SKILL.md files: $(find .claude/skills -name "SKILL.md" | wc -l)"