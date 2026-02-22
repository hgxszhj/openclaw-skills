# OpenClaw Evolver Skill

## Overview

Self-improving optimization skill for OpenClaw agents. Automatically optimizes agent prompts, parameters, and workflows based on performance evaluation.

## Core Functions

- **Prompt Optimization**: Improve SOUL.md, TOOLS.md instructions
- **Parameter Tuning**: Auto-adjust model temperature, maxTokens
- **Workflow Optimization**: Optimize multi-agent collaboration

## Usage

```bash
# Run health check
bash skills/openclaw-evolver/health-check.sh

# Run optimization
bash skills/openclaw-evolver/optimize.sh

# Analyze session performance
bash skills/openclaw-evolver/analyze-session.sh <session-id>
```

## Configuration

Edit `config.yaml` to set:
- Target agent (default: main)
- Optimization goals
- Evaluation criteria
- Max iterations

## How It Works

1. **Execute** - Run agent on sample tasks
2. **Evaluate** - Score output quality
3. **Hypothesize** - Propose improvements
4. **Test** - Run variations in parallel
5. **Learn** - Record what works
6. **Repeat** - Continue until optimized
