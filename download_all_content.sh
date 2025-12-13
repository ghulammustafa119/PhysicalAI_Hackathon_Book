#!/bin/bash

# Script to download ALL content from GitHub for reference, scripts, and templates directories
# Based on the structure at https://github.com/panaversity/ai-native-software-development/tree/main/.claude/skills

set -e  # Exit on any error

# Define the GitHub repository URL
GITHUB_BASE="https://raw.githubusercontent.com/panaversity/ai-native-software-development/main/.claude/skills"

# Array of skill directories to process
SKILLS=(
    "ai-collaborate-teaching"
    "assessment-builder"
    "book-scaffolding"
    "canonical-format-checker"
    "code-example-generator"
    "code-validation-sandbox"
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
    "session-intelligence-harvester"
    "skill-creator"
    "skills-proficiency-mapper"
    "summary-generator"
    "technical-clarity"
    "tool-selection-framework"
    "ux-evaluator"
    "visual-asset-workflow"
    "ai-code-review"
    "research"
)

echo "Downloading ALL content for reference, scripts, and templates directories from GitHub..."

total_downloaded=0

for skill in "${SKILLS[@]}"; do
    echo "Processing skill: $skill"

    # Get list of files in each subdirectory from GitHub
    for subdir in "reference" "scripts" "templates"; do
        # Try to list files in this subdirectory by checking common file extensions
        # We'll try different common file types
        extensions=("md" "py" "yml" "yaml" "json" "txt" "sh")

        for ext in "${extensions[@]}"; do
            # Try to download files with this extension
            # We'll try common filenames that might exist in each subdirectory
            if [ "$subdir" == "reference" ]; then
                common_names=("README" "question-types" "distractor-design" "blooms-assessment-alignment" "rubric-guidelines" "structural-patterns" "chapter-flow-patterns" "content-organization" "chapter-dependencies" "pedagogical-patterns" "cognitive-load-principles" "learning-objectives-framework" "technical-writing-principles" "code-quality-standards" "concept-scaffolding-methods" "exercise-design-patterns" "proficiency-mapping-framework" "clarity-principles" "ai-pair-programming-patterns" "prompt-engineering-pedagogy" "ai-tool-literacy" "ethical-ai-use")
            elif [ "$subdir" == "scripts" ]; then
                common_names=("README" "validate-assessment" "generate-examples" "check-learning-objectives" "validate-content" "build-book" "test-code-examples" "assess-ai-integration" "validate-prompts")
            elif [ "$subdir" == "templates" ]; then
                common_names=("README" "assessment-template" "rubric-template" "learning-objective-template" "code-example-template" "chapter-plan-template" "skill-template" "task-template" "validation-template" "ai-lesson-template" "prompt-design-template")
            fi

            for name in "${common_names[@]}"; do
                file_url="$GITHUB_BASE/$skill/$subdir/$name.$ext"
                local_path=".claude/skills/$skill/$subdir/$name.$ext"

                if curl -s -f -o "$local_path" "$file_url" 2>/dev/null; then
                    echo "  ✓ Downloaded $local_path"
                    ((total_downloaded++))
                fi
            done
        done
    done

    echo ""
done

echo "Completed downloading content!"
echo "Total files downloaded: $total_downloaded"
echo ""
echo "Summary of files now in reference, scripts, and templates directories:"
find .claude/skills -name "*.md" -o -name "*.py" -o -name "*.yml" -o -name "*.yaml" -o -name "*.json" -o -name "*.txt" -o -name "*.sh" | grep -E "(reference|scripts|templates)" | wc -l