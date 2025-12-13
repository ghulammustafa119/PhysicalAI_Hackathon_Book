#!/bin/bash

# Systematic script to download ALL content from GitHub for reference, scripts, and templates directories
# Based on the structure at https://github.com/panaversity/ai-native-software-development/tree/main/.claude/skills

set +e  # Don't exit on error

# Define the GitHub repository URL
GITHUB_API="https://api.github.com/repos/panaversity/ai-native-software-development/contents/.claude/skills"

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

echo "Systematically downloading ALL content for reference, scripts, and templates directories from GitHub..."

total_downloaded=0

for skill in "${SKILLS[@]}"; do
    echo "Processing skill: $skill"

    # Process each subdirectory
    for subdir in "reference" "scripts" "templates"; do
        # Get the list of files from GitHub API for this subdirectory
        api_url="$GITHUB_API/$skill/$subdir"
        response=$(curl -s "$api_url")

        # Check if the API returned an error (like 404 - Not Found)
        if echo "$response" | grep -q "Not Found\|404"; then
            echo "  Subdirectory $subdir does not exist for $skill, skipping..."
            continue
        fi

        # Extract file names from the API response using a more precise method
        # The response is JSON, and we want the "name" field values
        files=$(echo "$response" | grep -o '"name":[^,}]*' | sed 's/"name"://' | sed 's/"//g')

        if [ -z "$files" ]; then
            echo "  No files found in $subdir for $skill"
            continue
        fi

        # Filter out any empty lines or non-filename entries
        files=$(echo "$files" | grep -v "^$")

        if [ -z "$files" ]; then
            echo "  No valid files found in $subdir for $skill"
            continue
        fi

        echo "  Found files in $skill/$subdir: $files"

        # Download each file
        for file in $files; do
            # Skip if the file is not a valid filename (e.g., "name" or empty)
            if [ -z "$file" ] || [ "$file" = "name" ]; then
                continue
            fi

            file_url="https://raw.githubusercontent.com/panaversity/ai-native-software-development/main/.claude/skills/$skill/$subdir/$file"
            local_path=".claude/skills/$skill/$subdir/$file"

            if curl -s -f -o "$local_path" "$file_url" 2>/dev/null; then
                echo "    ✓ Downloaded $local_path"
                ((total_downloaded++))
            else
                echo "    ⚠ Failed to download $file_url"
            fi
        done
    done

    echo ""
done

echo "Completed systematic download!"
echo "Total files downloaded: $total_downloaded"
echo ""
echo "Summary of files now in reference, scripts, and templates directories:"
find .claude/skills -name "*.md" -o -name "*.py" -o -name "*.yml" -o -name "*.yaml" -o -name "*.json" -o -name "*.txt" -o -name "*.sh" | grep -E "(reference|scripts|templates)" | wc -l