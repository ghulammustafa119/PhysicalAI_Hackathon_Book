#!/bin/bash

# Script to download missing GitHub skills that should exist
# Based on the structure at https://github.com/panaversity/ai-native-software-development/tree/main/.claude/skills

set -e  # Exit on any error

# Define the GitHub repository URL
GITHUB_BASE="https://raw.githubusercontent.com/panaversity/ai-native-software-development/main/.claude/skills"

# Define skills that SHOULD exist in GitHub but might be missing locally
GITHUB_SKILLS=(
    "ai-documentation-writer"
    "ai-testing"
    "code-architecture"
    "code-quality"
    "context-engineering"
    "evals-first-development"
    "iterative-convergence"
    "output-validation"
    "spec-first-development"
    "strategic-orchestration"
)

echo "Checking for missing GitHub skills..."

for skill in "${GITHUB_SKILLS[@]}"; do
    if [ ! -d ".claude/skills/$skill" ]; then
        echo "Missing skill from GitHub: $skill - creating it"

        # Create directories
        mkdir -p ".claude/skills/$skill/reference"
        mkdir -p ".claude/skills/$skill/scripts"
        mkdir -p ".claude/skills/$skill/templates"

        # Try to download the SKILL.md file from GitHub
        if curl -s -f -o ".claude/skills/$skill/SKILL.md" "$GITHUB_BASE/$skill/SKILL.md" 2>/dev/null; then
            echo "  ✓ Downloaded .claude/skills/$skill/SKILL.md"
        else
            echo "  ⚠ Could not download $skill from GitHub - this skill may not exist there"
            # Remove the directory we just created since the skill doesn't exist
            rm -rf ".claude/skills/$skill"
        fi
    else
        echo "Skill already exists locally: $skill"
    fi
done

echo "Completed checking for missing GitHub skills!"
echo ""
echo "Total skills in directory: $(find .claude/skills -maxdepth 1 -type d | grep -v skill.md | wc -l)"
echo "Total SKILL.md files: $(find .claude/skills -name "SKILL.md" | wc -l)"