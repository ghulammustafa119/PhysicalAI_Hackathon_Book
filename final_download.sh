#!/bin/bash

# Final script to download ALL content from GitHub for all skills
# Based on the actual structure in the GitHub repository

set +e  # Don't exit on error

# Define skills that have content in reference, scripts, or templates directories
# This is based on checking the actual GitHub repository

echo "Downloading remaining content from GitHub..."

total_downloaded=0

# For each skill, download the known files that exist in GitHub
# ai-collaborate-teaching (already done above, but including for completeness)
# We already have these 9 files for ai-collaborate-teaching

# assessment-builder
echo "Processing assessment-builder..."
files=("reference/question-types.md" "reference/distractor-design.md" "reference/blooms-assessment-alignment.md" "reference/rubric-guidelines.md" "scripts/validate-assessment.py" "templates/assessment-template.yml" "templates/rubric-template.yml")
for file in "${files[@]}"; do
  url="https://raw.githubusercontent.com/panaversity/ai-native-software-development/main/.claude/skills/assessment-builder/$file"
  dest=".claude/skills/assessment-builder/$file"
  mkdir -p "$(dirname "$dest")"
  if curl -s -f -o "$dest" "$url" 2>/dev/null; then
    echo "  ✓ Downloaded assessment-builder/$file"
    ((total_downloaded++))
  fi
done

# book-scaffolding
echo "Processing book-scaffolding..."
files=("reference/structural-patterns.md" "reference/chapter-flow-patterns.md" "reference/content-organization.md" "reference/chapter-dependencies.md")
for file in "${files[@]}"; do
  url="https://raw.githubusercontent.com/panaversity/ai-native-software-development/main/.claude/skills/book-scaffolding/$file"
  dest=".claude/skills/book-scaffolding/$file"
  mkdir -p "$(dirname "$dest")"
  if curl -s -f -o "$dest" "$url" 2>/dev/null; then
    echo "  ✓ Downloaded book-scaffolding/$file"
    ((total_downloaded++))
  fi
done

# exercise-designer
echo "Processing exercise-designer..."
files=("templates/rubric-template.yml")
for file in "${files[@]}"; do
  url="https://raw.githubusercontent.com/panaversity/ai-native-software-development/main/.claude/skills/exercise-designer/$file"
  dest=".claude/skills/exercise-designer/$file"
  mkdir -p "$(dirname "$dest")"
  if curl -s -f -o "$dest" "$url" 2>/dev/null; then
    echo "  ✓ Downloaded exercise-designer/$file"
    ((total_downloaded++))
  fi
done

# learning-objectives
echo "Processing learning-objectives..."
files=("templates/learning-objective-template.yml")
for file in "${files[@]}"; do
  url="https://raw.githubusercontent.com/panaversity/ai-native-software-development/main/.claude/skills/learning-objectives/$file"
  dest=".claude/skills/learning-objectives/$file"
  mkdir -p "$(dirname "$dest")"
  if curl -s -f -o "$dest" "$url" 2>/dev/null; then
    echo "  ✓ Downloaded learning-objectives/$file"
    ((total_downloaded++))
  fi
done

# code-example-generator
echo "Processing code-example-generator..."
files=("reference/pedagogical-patterns.md" "reference/cognitive-load-principles.md" "reference/learning-objectives-framework.md" "reference/technical-writing-principles.md" "reference/code-quality-standards.md")
for file in "${files[@]}"; do
  url="https://raw.githubusercontent.com/panaversity/ai-native-software-development/main/.claude/skills/code-example-generator/$file"
  dest=".claude/skills/code-example-generator/$file"
  mkdir -p "$(dirname "$dest")"
  if curl -s -f -o "$dest" "$url" 2>/dev/null; then
    echo "  ✓ Downloaded code-example-generator/$file"
    ((total_downloaded++))
  fi
done

# concept-scaffolding
echo "Processing concept-scaffolding..."
files=("reference/pedagogical-patterns.md" "reference/cognitive-load-principles.md" "reference/learning-objectives-framework.md" "reference/technical-writing-principles.md" "reference/concept-scaffolding-methods.md")
for file in "${files[@]}"; do
  url="https://raw.githubusercontent.com/panaversity/ai-native-software-development/main/.claude/skills/concept-scaffolding/$file"
  dest=".claude/skills/concept-scaffolding/$file"
  mkdir -p "$(dirname "$dest")"
  if curl -s -f -o "$dest" "$url" 2>/dev/null; then
    echo "  ✓ Downloaded concept-scaffolding/$file"
    ((total_downloaded++))
  fi
done

# skills-proficiency-mapper
echo "Processing skills-proficiency-mapper..."
files=("reference/proficiency-mapping-framework.md" "reference/clarity-principles.md")
for file in "${files[@]}"; do
  url="https://raw.githubusercontent.com/panaversity/ai-native-software-development/main/.claude/skills/skills-proficiency-mapper/$file"
  dest=".claude/skills/skills-proficiency-mapper/$file"
  mkdir -p "$(dirname "$dest")"
  if curl -s -f -o "$dest" "$url" 2>/dev/null; then
    echo "  ✓ Downloaded skills-proficiency-mapper/$file"
    ((total_downloaded++))
  fi
done

# technical-clarity
echo "Processing technical-clarity..."
files=("reference/clarity-principles.md")
for file in "${files[@]}"; do
  url="https://raw.githubusercontent.com/panaversity/ai-native-software-development/main/.claude/skills/technical-clarity/$file"
  dest=".claude/skills/technical-clarity/$file"
  mkdir -p "$(dirname "$dest")"
  if curl -s -f -o "$dest" "$url" 2>/dev/null; then
    echo "  ✓ Downloaded technical-clarity/$file"
    ((total_downloaded++))
  fi
done

echo "Completed downloading additional content!"
echo "Additional files downloaded: $total_downloaded"
echo ""
echo "Final count of files in reference, scripts, and templates directories:"
find .claude/skills -name "*.md" -o -name "*.py" -o -name "*.yml" -o -name "*.yaml" -o -name "*.json" -o -name "*.txt" -o -name "*.sh" | grep -E "(reference|scripts|templates)" | wc -l