#!/bin/bash

# OpenClaw Evolver - Health Check
# Quick assessment of optimization potential

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
AGENT_DIR="${AGENT_DIR:-$HOME/.openclaw/agents/main/agent}"

echo "═══════════════════════════════════════════"
echo "  OpenClaw Evolver - Health Check"
echo "  $(date '+%Y-%m-%d %H:%M')"
echo "═══════════════════════════════════════════"

echo ""
echo "📝 CONFIGURATION FILES"
echo "─────────────────"

# Check workspace files
for file in SOUL.md TOOLS.md AGENTS.md IDENTITY.md; do
    if [ -f "$AGENT_DIR/$file" ]; then
        size=$(du -h "$AGENT_DIR/$file" | cut -f1)
        echo "  ✅ $file: $size"
    else
        echo "  ⚪ $file: (not found)"
    fi
done

echo ""
echo "📊 SESSION ANALYSIS"
echo "─────────────────"

# Count sessions
session_count=$(ls -1 "$AGENT_DIR/sessions" 2>/dev/null | wc -l)
echo "  Sessions: $session_count"

# Analyze recent sessions
if [ -d "$AGENT_DIR/sessions" ]; then
    total_size=$(du -sh "$AGENT_DIR/sessions" 2>/dev/null | cut -f1)
    echo "  Total size: $total_size"
fi

echo ""
echo "🔧 MODEL PARAMETERS"
echo "─────────────────"

# Check model config
if [ -f "$HOME/.openclaw/openclaw.json" ]; then
    primary=$(grep -o '"primary": *"[^"]*"' "$HOME/.openclaw/openclaw.json" | head -1 | cut -d'"' -f4)
    echo "  Primary model: $primary"
fi

echo ""
echo "🎯 OPTIMIZATION SCORE"
echo "─────────────────"

score=0
max_score=10

# Check if workspace files exist
for file in SOUL.md TOOLS.md; do
    if [ -f "$AGENT_DIR/$file" ]; then
        score=$((score + 2))
    fi
done

# Check session count (lower is better)
if [ "$session_count" -lt 10 ]; then
    score=$((score + 2))
elif [ "$session_count" -lt 50 ]; then
    score=$((score + 1))
fi

# Check for optimization potential
if [ -f "$AGENT_DIR/TOOLS.md" ]; then
    tool_count=$(grep -c "^## " "$AGENT_DIR/TOOLS.md" 2>/dev/null || echo 0)
    if [ "$tool_count" -gt 20 ]; then
        echo "  ⚠️  TOOLS.md has $tool_count sections - consider pruning"
    fi
fi

echo "  Score: $score/$max_score"

if [ "$score" -ge 8 ]; then
    echo "  Status: 🟢 Well optimized"
elif [ "$score" -ge 5 ]; then
    echo "  Status: 🟡 Room for improvement"
else
    echo "  Status: 🔴 Needs optimization"
fi

echo ""
echo "═══════════════════════════════════════════"
echo "Run 'bash optimize.sh' to start evolution"
echo "═══════════════════════════════════════════"
