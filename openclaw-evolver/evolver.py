#!/usr/bin/env python3
"""
OpenClaw Evolver - LLM-Powered Optimization
Uses AI to analyze and improve agent configuration
"""

import json
import os
import sys
from pathlib import Path
from datetime import datetime

AGENT_DIR = Path(os.path.expanduser("~/.openclaw/agents/main/agent"))
CONFIG_FILE = Path(os.path.expanduser("~/.openclaw/openclaw.json"))


class Evolver:
    def __init__(self):
        self.agent_dir = AGENT_DIR
        self.workspace_files = ["SOUL.md", "TOOLS.md", "AGENTS.md", "IDENTITY.md"]
        
    def analyze_workspace(self) -> dict:
        """Analyze current workspace configuration"""
        analysis = {
            "files": {},
            "issues": [],
            "suggestions": []
        }
        
        for filename in self.workspace_files:
            filepath = self.agent_dir / filename
            if filepath.exists():
                content = filepath.read_text()
                analysis["files"][filename] = {
                    "size": len(content),
                    "lines": len(content.splitlines()),
                    "exists": True
                }
                
                # Check for issues
                if filename == "SOUL.md" and len(content) > 2048:
                    analysis["issues"].append({
                        "file": filename,
                        "severity": "warning",
                        "message": f"SOUL.md is {len(content)} bytes (recommended < 2KB)"
                    })
                    analysis["suggestions"].append({
                        "file": filename,
                        "action": "prune",
                        "message": "Remove unnecessary details from SOUL.md"
                    })
                elif filename == "TOOLS.md":
                    tool_count = content.count("## ")
                    if tool_count > 15:
                        analysis["issues"].append({
                            "file": filename,
                            "severity": "warning", 
                            "message": f"TOOLS.md has {tool_count} sections (recommended < 15)"
                        })
                        analysis["suggestions"].append({
                            "file": filename,
                            "action": "archive",
                            "message": "Archive unused tool configurations"
                        })
            else:
                analysis["files"][filename] = {"exists": False}
                
        return analysis
    
    def analyze_sessions(self) -> dict:
        """Analyze session history"""
        sessions_dir = self.agent_dir / "sessions"
        if not sessions_dir.exists():
            return {"count": 0, "total_size": 0}
            
        sessions = list(sessions_dir.glob("*.jsonl"))
        total_size = sum(f.stat().st_size for f in sessions)
        
        # Find old sessions
        old_sessions = []
        for session in sessions:
            age_days = (datetime.now().timestamp() - session.stat().st_mtime) / 86400
            if age_days > 7:
                old_sessions.append({
                    "name": session.name,
                    "age_days": round(age_days, 1)
                })
        
        return {
            "count": len(sessions),
            "total_size_mb": round(total_size / 1024 / 1024, 2),
            "old_sessions": old_sessions
        }
    
    def analyze_model_config(self) -> dict:
        """Analyze model configuration"""
        if not CONFIG_FILE.exists():
            return {"error": "Config file not found"}
            
        config = json.loads(CONFIG_FILE.read_text())
        
        model_config = config.get("agents", {}).get("defaults", {}).get("model", {})
        
        return {
            "primary": model_config.get("primary", "unknown"),
            "fallbacks": model_config.get("fallbacks", [])
        }
    
    def generate_report(self) -> str:
        """Generate full optimization report"""
        report = []
        report.append("=" * 50)
        report.append("  OpenClaw Evolver - Analysis Report")
        report.append("=" * 50)
        report.append("")
        
        # Workspace analysis
        workspace = self.analyze_workspace()
        report.append("📝 WORKSPACE FILES")
        report.append("-" * 30)
        for filename, info in workspace["files"].items():
            status = "✅" if info["exists"] else "❌"
            if info["exists"]:
                report.append(f"  {status} {filename}: {info['lines']} lines, {info['size']} bytes")
            else:
                report.append(f"  {status} {filename}: not found")
        
        if workspace["issues"]:
            report.append("")
            report.append("⚠️  ISSUES FOUND")
            report.append("-" * 30)
            for issue in workspace["issues"]:
                report.append(f"  [{issue['severity'].upper()}] {issue['file']}: {issue['message']}")
        
        if workspace["suggestions"]:
            report.append("")
            report.append("💡 SUGGESTIONS")
            report.append("-" * 30)
            for suggestion in workspace["suggestions"]:
                report.append(f"  • {suggestion['message']}")
        
        # Session analysis
        report.append("")
        sessions = self.analyze_sessions()
        report.append("📊 SESSIONS")
        report.append("-" * 30)
        report.append(f"  Total: {sessions['count']} sessions")
        if sessions.get("total_size_mb"):
            report.append(f"  Size: {sessions['total_size_mb']} MB")
        if sessions.get("old_sessions"):
            report.append(f"  Old (>7 days): {len(sessions['old_sessions'])}")
        
        # Model config
        report.append("")
        model = self.analyze_model_config()
        report.append("🔧 MODEL CONFIG")
        report.append("-" * 30)
        report.append(f"  Primary: {model.get('primary', 'N/A')}")
        if model.get("fallbacks"):
            report.append(f"  Fallbacks: {len(model['fallbacks'])} configured")
        
        report.append("")
        report.append("=" * 50)
        
        return "\n".join(report)


def main():
    evolver = Evolver()
    print(evolver.generate_report())


if __name__ == "__main__":
    main()
