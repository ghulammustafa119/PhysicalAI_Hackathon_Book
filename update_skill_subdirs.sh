#!/bin/bash

# Script to populate reference, scripts, and templates directories with real content from GitHub
# Based on the structure at https://github.com/panaversity/ai-native-software-development/tree/main/.claude/skills

set -e  # Exit on any error

# Define the GitHub repository URL
GITHUB_BASE="https://raw.githubusercontent.com/panaversity/ai-native-software-development/main/.claude/skills"

# Array of skill directories to process
SKILLS=(
    "ai-collaborate-teaching"
    "assessment-builder"
    "book-scaffolding"
    "code-example-generator"
    "concept-scaffolding"
    "exercise-designer"
    "learning-objectives"
    "skills-proficiency-mapper"
    "technical-clarity"
    "ai-code-review"
    "ai-documentation-writer"
    "ai-prompt-engineering"
    "ai-testing"
    "claude-code-usage"
    "code-architecture"
    "code-quality"
    "context-engineering"
    "evals-first-development"
    "iterative-convergence"
    "output-validation"
    "spec-first-development"
    "strategic-orchestration"
)

echo "Populating reference, scripts, and templates directories with content from GitHub..."

for skill in "${SKILLS[@]}"; do
    echo "Processing skill: $skill"

    # Create directories if they don't exist
    mkdir -p ".claude/skills/$skill/reference"
    mkdir -p ".claude/skills/$skill/scripts"
    mkdir -p ".claude/skills/$skill/templates"

    # Try to download specific known reference files
    reference_files=(
        "ai-pair-programming-patterns.md"
        "question-types.md"
        "distractor-design.md"
        "blooms-assessment-alignment.md"
        "rubric-guidelines.md"
        "structural-patterns.md"
        "chapter-flow-patterns.md"
        "content-organization.md"
        "chapter-dependencies.md"
        "pedagogical-patterns.md"
        "cognitive-load-principles.md"
        "learning-objectives-framework.md"
        "technical-writing-principles.md"
        "code-quality-standards.md"
        "concept-scaffolding-methods.md"
        "exercise-design-patterns.md"
        "proficiency-mapping-framework.md"
        "clarity-principles.md"
    )

    for file in "${reference_files[@]}"; do
        if curl -s -f -o ".claude/skills/$skill/reference/$file" "$GITHUB_BASE/$skill/reference/$file" 2>/dev/null; then
            echo "  ✓ Downloaded .claude/skills/$skill/reference/$file"
        else
            # File doesn't exist for this skill, which is OK
            continue
        fi
    done

    # Try to download specific known script files
    script_files=(
        "validate-assessment.py"
        "generate-examples.py"
        "check-learning-objectives.py"
        "validate-content.py"
        "build-book.py"
        "test-code-examples.py"
    )

    for file in "${script_files[@]}"; do
        if curl -s -f -o ".claude/skills/$skill/scripts/$file" "$GITHUB_BASE/$skill/scripts/$file" 2>/dev/null; then
            echo "  ✓ Downloaded .claude/skills/$skill/scripts/$file"
        else
            # File doesn't exist for this skill, which is OK
            continue
        fi
    done

    # Try to download specific known template files
    template_files=(
        "assessment-template.yml"
        "rubric-template.yml"
        "learning-objective-template.yml"
        "code-example-template.md"
        "chapter-plan-template.md"
        "skill-template.md"
        "task-template.md"
        "validation-template.yml"
    )

    for file in "${template_files[@]}"; do
        if curl -s -f -o ".claude/skills/$skill/templates/$file" "$GITHUB_BASE/$skill/templates/$file" 2>/dev/null; then
            echo "  ✓ Downloaded .claude/skills/$skill/templates/$file"
        else
            # File doesn't exist for this skill, which is OK
            continue
        fi
    done

    echo ""
done

echo "Completed populating reference, scripts, and templates directories!"
echo ""
echo "Summary of directories created/populated:"
find .claude/skills -type d -name "reference" -o -name "scripts" -o -name "templates" | sort

echo ""
echo "Summary of files downloaded:"
find .claude/skills -name "*.md" -o -name "*.py" -o -name "*.yml" -o -name "*.yaml" | grep -E "(reference|scripts|templates)" | sort