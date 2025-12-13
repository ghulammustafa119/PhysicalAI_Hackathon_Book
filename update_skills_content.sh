#!/bin/bash

# Script to update all SKILL.md files with actual content from GitHub repository

SKILLS_DIR=".claude/skills"

# Array of all skill directories
SKILL_DIRS=(
    "ai-collaborate-teaching"
    "assessment-builder"
    "book-scaffolding"
    "canonical-format-checker"
    "code-example-generator"
    "concept-scaffolding"
    "content-evaluation-framework"
    "docusaurus-deployer"
    "exercise-designer"
    "frontend-design"
    "image-generator"
    "learning-objectives"
    "mcp-builder"
    "notebooklm-slides"
    "prompt-template-designer"
    "quiz-generator"
    "research"
    "session-intelligence-harvester"
    "skill-creator"
    "skills-proficiency-mapper"
    "summary-generator"
    "technical-clarity"
    "tool-selection-framework"
    "ux-evaluator"
    "visual-asset-workflow"
)

echo "Updating SKILL.md files with actual content from GitHub..."

for skill_dir in "${SKILL_DIRS[@]}"; do
    skill_file="$SKILLS_DIR/$skill_dir/SKILL.md"

    if [ -d "$SKILLS_DIR/$skill_dir" ] && [ -f "$skill_file" ]; then
        echo "Updating $skill_dir/SKILL.md..."

        # Download the actual content from GitHub
        curl -s -o "$skill_file.tmp" "https://raw.githubusercontent.com/panaversity/ai-native-software-development/main/.claude/skills/$skill_dir/SKILL.md"

        if [ -f "$skill_file.tmp" ] && [ -s "$skill_file.tmp" ]; then
            mv "$skill_file.tmp" "$skill_file"
            echo "  ✓ Updated $skill_dir/SKILL.md"
        else
            echo "  ⚠ Failed to download content for $skill_dir/SKILL.md"
            rm -f "$skill_file.tmp"
        fi
    else
        echo "  ⚠ Directory or SKILL.md file does not exist for $skill_dir"
    fi
done

echo ""
echo "Completed updating SKILL.md files with actual GitHub content."