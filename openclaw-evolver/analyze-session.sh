#!/bin/bash

# OpenClaw Evolver - Session Performance Analyzer
# Analyze session performance and generate optimization suggestions

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
AGENT_DIR="${AGENT_DIR:-$HOME/.openclaw/agents/main/agent}"

SESSION_ID="$1"

if [ -z "$SESSION_ID" ]; then
    echo "Usage: $0 <session-id>"
    echo ""
    echo "Analyze a specific session for optimization opportunities"
    echo ""
    echo "Example:"
    echo "  $0 884ec2b4-4513-4ca8-9c68-4e8824fbd517"
    exit 1
fi

SESSION_FILE="$AGENT_DIR/sessions/$SESSION_ID.jsonl"

if [ ! -f "$SESSION_FILE" ]; then
    echo "Error: Session not found: $SESSION_FILE"
    exit 1
fi

echo "═══════════════════════════════════════════"
echo "  Session Performance Analysis"
echo "  Session: $SESSION_ID"
echo "═══════════════════════════════════════════"

# Basic stats
line_count=$(wc -l < "$SESSION_FILE")
file_size=$(du -h "$SESSION_FILE" | cut -f1)

echo ""
echo "📊 Session Stats"
echo "───────────────"
echo "  Lines: $line_count"
echo "  Size: $file_size"

# Count message types
user_msgs=$(grep -c '"role": "user"' "$SESSION_FILE" || echo 0)
assistant_msgs=$(grep -c '"role": "assistant"' "$SESSION_FILE" || echo 0)
tool_msgs=$(grep -c '"role": "tool"' "$SESSION_FILE" || echo 0)

echo ""
echo "💬 Message Counts"
echo "────────────────"
echo "  User messages: $user_msgs"
echo "  Assistant messages: $assistant_msgs"
echo "  Tool calls: $tool_msgs"

# Estimate token usage (rough approximation)
# Average ~50 chars per token
total_chars=$(wc -c < "$SESSION_FILE")
estimated_tokens=$((total_chars / 50))

echo ""
echo "📈 Estimated Usage"
echo "────────────────"
echo "  Estimated tokens: ~$estimated_tokens"

# Calculate efficiency
if [ "$assistant_msgs" -gt 0 ]; then
    avg_user_per_response=$(echo "scale=2; $user_msgs / $assistant_msgs" | bc)
    echo "  Avg user msgs per response: $avg_user_per_response"
fi

# Identify potential issues
echo ""
echo "⚠️  Optimization Opportunities"
echo "────────────────────────────"

issues=0

# Check for very long sessions
if [ "$line_count" -gt 1000 ]; then
    echo "  🔴 Very long session (>1000 lines). Consider starting fresh."
    issues=$((issues + 1))
fi

# Check for high tool usage
if [ "$tool_msgs" -gt 100 ]; then
    echo "  🟡 High tool usage ($tool_msgs calls). Check for efficiency."
    issues=$((issues + 1))
fi

# Check for repeated patterns
repeated_lines=$(sort "$SESSION_FILE" | uniq -d | wc -l)
if [ "$repeated_lines" -gt 10 ]; then
    echo "  🟡 Repeated patterns detected ($repeated_lines duplicates)"
    issues=$((issues + 1))
fi

if [ "$issues" -eq 0 ]; then
    echo "  ✅ Session looks healthy"
fi

echo ""
echo "═══════════════════════════════════════════"

# Suggest action
if [ "$line_count" -gt 500 ]; then
    echo ""
    echo "💡 Recommendation:"
    echo "  This session may benefit from context pruning."
    echo "  Consider starting a new session for better performance."
fi
