#!/bin/bash

# OpenClaw Evolver - Optimization Script
# Self-improving optimization for OpenClaw agents

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
AGENT_DIR="${AGENT_DIR:-$HOME/.openclaw/agents/main/agent}"
LOG_FILE="$SCRIPT_DIR/logs/evolution-$(date +%Y%m%d).log"

# Create logs directory
mkdir -p "$SCRIPT_DIR/logs"

log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1" | tee -a "$LOG_FILE"
}

echo "═══════════════════════════════════════════"
echo "  OpenClaw Evolver - Starting Optimization"
echo "  $(date '+%Y-%m-%d %H:%M')"
echo "═══════════════════════════════════════════"

log "Starting evolution process..."

# 1. Analyze current state
log "Step 1: Analyzing current state..."

echo ""
echo "📊 Current State Analysis"
echo "─────────────────────────"

# Analyze workspace files
for file in SOUL.md TOOLS.md AGENTS.md; do
    if [ -f "$AGENT_DIR/$file" ]; then
        size=$(wc -c < "$AGENT_DIR/$file")
        lines=$(wc -l < "$AGENT_DIR/$file")
        log "  $file: $lines lines, $size bytes"
        echo "  $file: $lines lines, $size bytes"
    fi
done

# 2. Generate optimization suggestions
log "Step 2: Generating optimization suggestions..."

echo ""
echo "💡 Optimization Suggestions"
echo "──────────────────────────"

suggestions=()

# Check SOUL.md
if [ -f "$AGENT_DIR/SOUL.md" ]; then
    soul_size=$(wc -c < "$AGENT_DIR/SOUL.md")
    if [ "$soul_size" -gt 2048 ]; then
        msg="SOUL.md is large (${soul_size} bytes). Consider keeping under 2KB for faster loading."
        suggestions+=("$msg")
        echo "  ⚠️  $msg"
    else
        echo "  ✅ SOUL.md size is optimal"
    fi
fi

# Check TOOLS.md
if [ -f "$AGENT_DIR/TOOLS.md" ]; then
    tool_count=$(grep -c "^## " "$AGENT_DIR/TOOLS.md" 2>/dev/null || echo 0)
    if [ "$tool_count" -gt 15 ]; then
        msg="TOOLS.md has $tool_count sections. Consider archiving unused tools."
        suggestions+=("$msg")
        echo "  ⚠️  $msg"
    else
        echo "  ✅ TOOLS.md structure is good"
    fi
fi

# Check sessions
session_count=$(ls -1 "$AGENT_DIR/sessions" 2>/dev/null | wc -l)
if [ "$session_count" -gt 50 ]; then
    msg="High session count ($session_count). Run session cleanup."
    suggestions+=("$msg")
    echo "  ⚠️  $msg"
else
    echo "  ✅ Session count is healthy"
fi

# 3. Create optimized versions
log "Step 3: Creating optimized versions..."

echo ""
echo "🔧 Applying Optimizations"
echo "────────────────────────"

# Backup current files
backup_dir="$SCRIPT_DIR/backups/$(date +%Y%m%d-%H%M%S)"
mkdir -p "$backup_dir"

for file in SOUL.md TOOLS.md AGENTS.md; do
    if [ -f "$AGENT_DIR/$file" ]; then
        cp "$AGENT_DIR/$file" "$backup_dir/$file.bak"
        log "Backed up $file"
    fi
done

# 4. Run optimization (example: prune old sessions)
if [ "$session_count" -gt 50 ]; then
    echo "  🧹 Pruning old sessions..."
    
    # Find sessions older than 7 days
    find "$AGENT_DIR/sessions" -type f -name "*.jsonl" -mtime +7 | while read session; do
        # Archive instead of delete
        archived_dir="$SCRIPT_DIR/archived-sessions"
        mkdir -p "$archived_dir"
        mv "$session" "$archived_dir/" 2>/dev/null || true
    done
    
    new_count=$(ls -1 "$AGENT_DIR/sessions" 2>/dev/null | wc -l)
    echo "  ✅ Sessions: $session_count -> $new_count"
    log "Pruned sessions: $session_count -> $new_count"
fi

# 5. Summary
echo ""
echo "═══════════════════════════════════════════"
echo "  Optimization Complete!"
echo "═══════════════════════════════════════════"

echo ""
echo "📈 Summary"
echo "─────────"
echo "  Suggestions generated: ${#suggestions[@]}"
echo "  Backups saved to: $backup_dir"
echo "  Log file: $LOG_FILE"

log "Evolution process completed"

echo ""
echo "Next steps:"
echo "  1. Review suggestions above"
echo "  2. Manually apply if needed"
echo "  3. Run 'bash health-check.sh' to verify"
