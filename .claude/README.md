# Claude Agents and Skills

This directory contains reusable agents and skills for the PhysicalAI Book project.

## Folder Structure

```
.claude/
├── agents/
│   ├── search/
│   ├── research/
│   ├── writing/
│   ├── analysis/
│   └── template/
│       └── agent_template.py
└── skills/
    ├── ai-collaborate-teaching/
    │   ├── reference/
    │   ├── scripts/
    │   ├── templates/
    │   └── SKILL.md
    ├── assessment-builder/
    │   ├── reference/
    │   ├── scripts/
    │   ├── templates/
    │   └── SKILL.md
    ├── book-scaffolding/
    │   ├── reference/
    │   ├── scripts/
    │   ├── templates/
    │   └── SKILL.md
    ├── canonical-format-checker/
    │   ├── reference/
    │   ├── scripts/
    │   ├── templates/
    │   └── SKILL.md
    ├── code-example-generator/
    │   ├── reference/
    │   ├── scripts/
    │   ├── templates/
    │   └── SKILL.md
    ├── concept-scaffolding/
    │   ├── reference/
    │   ├── scripts/
    │   ├── templates/
    │   └── SKILL.md
    ├── content-evaluation-framework/
    │   ├── reference/
    │   ├── scripts/
    │   ├── templates/
    │   └── SKILL.md
    ├── docusaurus-deployer/
    │   ├── reference/
    │   ├── scripts/
    │   ├── templates/
    │   └── SKILL.md
    ├── exercise-designer/
    │   ├── reference/
    │   ├── scripts/
    │   ├── templates/
    │   └── SKILL.md
    ├── image-generator/
    │   ├── reference/
    │   ├── scripts/
    │   ├── templates/
    │   └── SKILL.md
    ├── learning-objectives/
    │   ├── reference/
    │   ├── scripts/
    │   ├── templates/
    │   └── SKILL.md
    ├── mcp-builder/
    │   ├── reference/
    │   ├── scripts/
    │   ├── templates/
    │   └── SKILL.md
    ├── prompt-template-designer/
    │   ├── reference/
    │   ├── scripts/
    │   ├── templates/
    │   └── SKILL.md
    ├── quiz-generator/
    │   ├── reference/
    │   ├── scripts/
    │   ├── templates/
    │   └── SKILL.md
    ├── research/
    │   ├── reference/
    │   ├── scripts/
    │   ├── templates/
    │   └── SKILL.md
    ├── skill-creator/
    │   ├── reference/
    │   ├── scripts/
    │   ├── templates/
    │   └── SKILL.md
    ├── skills-proficiency-mapper/
    │   ├── reference/
    │   ├── scripts/
    │   ├── templates/
    │   └── SKILL.md
    ├── summary-generator/
    │   ├── reference/
    │   ├── scripts/
    │   ├── templates/
    │   └── SKILL.md
    ├── technical-clarity/
    │   ├── reference/
    │   ├── scripts/
    │   ├── templates/
    │   └── SKILL.md
    ├── tool-selection-framework/
    │   ├── reference/
    │   ├── scripts/
    │   ├── templates/
    │   └── SKILL.md
    ├── ux-evaluator/
    │   ├── reference/
    │   ├── scripts/
    │   ├── templates/
    │   └── SKILL.md
    └── visual-asset-workflow/
        ├── reference/
        ├── scripts/
        ├── templates/
        └── SKILL.md
```

## Purpose

- **Agents**: Higher-level components that can perform complex tasks, often orchestrating multiple skills
- **Skills**: Focused, reusable functions that perform specific tasks

## Creating New Agents

1. Create a new file in the appropriate agents subfolder
2. Inherit from `BaseAgent` class (see template)
3. Implement the `execute` method
4. Use the factory function pattern for instantiation

Example:
```python
from .claude.agents.template.agent_template import BaseAgent

class MyNewAgent(BaseAgent):
    def __init__(self, config=None):
        super().__init__(
            name="MyNewAgent",
            description="Description of what this agent does",
            config=config
        )

    async def execute(self, *args, **kwargs):
        # Your implementation here
        pass
```

## Creating New Skills

1. Create a new file in the appropriate skills subfolder
2. Inherit from `BaseSkill` class (see template)
3. Implement the `execute` method
4. Use the factory function pattern for instantiation

Example:
```python
from .claude.skills.template.skill_template import BaseSkill

class MyNewSkill(BaseSkill):
    def __init__(self, config=None):
        super().__init__(
            name="MyNewSkill",
            description="Description of what this skill does",
            config=config
        )

    def execute(self, *args, **kwargs):
        # Your implementation here
        pass
```

## Using Agents and Skills

### Using an Agent
```python
from .claude.agents.template.agent_template import create_agent

# Create and use an agent
agent = create_agent('example', config={'param': 'value'})
result = await agent.execute(input_data={'data': 'example'})
```

### Using a Skill
```python
from .claude.skills.template.skill_template import create_skill

# Create and use a skill
skill = create_skill('text_processing', config={'param': 'value'})
result = skill.execute(text="Input text", operation="clean")
```

## Best Practices

1. **Follow the template**: Always use the provided templates as a starting point
2. **Clear naming**: Use descriptive names for agents and skills
3. **Documentation**: Document what each agent/skill does and its expected inputs/outputs
4. **Error handling**: Implement proper error handling in all agents and skills
5. **Configuration**: Allow for configurable behavior through the config parameter
6. **Reusability**: Design agents and skills to be as general-purpose as possible while still being effective

## Adding New Categories

To add new categories to either agents or skills:

1. Create a new subfolder in the respective directory
2. Add the category to the factory function if needed
3. Update this documentation if the new category is significant

This structure allows for easy organization, discovery, and reuse of agents and skills throughout the PhysicalAI Book project.