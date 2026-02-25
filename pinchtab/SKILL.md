---
name: Pinchtab
description: High-performance browser automation via HTTP API. Standalone Go binary with accessibility-first approach - framework-agnostic, any agent/language can use.
read_when:
  - Controlling browsers via HTTP API
  - Framework-agnostic browser automation
  - Low-token browser interactions
  - Multi-instance browser management
metadata: {"clawdbot":{"emoji":"🦀","requires":{"bins":["pinchtab"]}}}
allowed-tools: Bash(pinchtab:*)
---

# Pinchtab - Browser Control via HTTP

Pinchtab is a 12MB Go binary that provides browser control via HTTP API. It's framework-agnostic - any agent, language, or even curl can use it.

## Why Pinchtab?

- **Framework-agnostic**: Works with any AI agent, not tied to OpenClaw
- **Low token usage**: Uses accessibility trees (~800 tokens vs 10,000+ for screenshots)
- **Standalone**: Single binary, zero config
- **Multi-instance**: Built-in profile/orchestrator mode
- **Stealth**: Advanced stealth injection for anti-detection

## Installation

### Quick Install (Linux/macOS)

```bash
# Download latest release
curl -sL https://github.com/pinchtab/pinchtab/releases/latest/download/pinchtab-linux-amd64 -o pinchtab
chmod +x pinchtab
sudo mv pinchtab /usr/local/bin/
```

### From Source

```bash
git clone https://github.com/pinchtab/pinchtab
cd pinchtab
go build -o pinchtab .
./pinchtab install  # Install Chrome if needed
```

### Docker

```bash
docker run -d -p 9867:9867 \
  --shm-size=2gb \
  -v pinchtab-data:/data \
  pinchtab/pinchtab
```

## Quick Start

```bash
# Start server (headless by default)
pinchtab serve

# Or with dashboard/orchestrator mode
pinchtab dashboard

# In another terminal - interact via HTTP
curl localhost:9867/text
curl localhost:9867/action -X POST -d '{"kind":"click","ref":"e5"}'
```

## Core Concepts

### 1. Tab Management

```bash
# List all tabs
curl localhost:9867/tabs

# Create new tab
curl -X POST localhost:9867/tabs -d '{"url":"https://example.com"}'

# Close tab
curl -X DELETE localhost:9867/tabs/{tabId}
```

### 2. Page Reading

```bash
# Get full accessibility tree (800 tokens vs 10000+ screenshot)
curl localhost:9867/text?tabId={tabId}

# Get interactive elements only
curl localhost:9867/snapshot?tabId={tabId}

# Get page URL and title
curl localhost:9867/info?tabId={tabId}
```

### 3. Interactions

```bash
# Click by ref (from snapshot)
curl -X POST localhost:9867/action \
  -d '{"kind":"click","ref":"e5","tabId":"{tabId}"}'

# Type text
curl -X POST localhost:9867/action \
  -d '{"kind":"type","ref":"e2","text":"hello world","tabId":"{tabId}"}'

# Navigate to URL
curl -X POST localhost:9867/action \
  -d '{"kind":"navigate","url":"https://example.com","tabId":"{tabId}"}'

# Scroll
curl -X POST localhost:9867/action \
  -d '{"kind":"scroll","direction":"down","amount":500,"tabId":"{tabId}"}'

# Wait
curl -X POST localhost:9867/action \
  -d '{"kind":"wait","ms":2000,"tabId":"{tabId}"}'
```

### 4. Screenshot

```bash
# Screenshot
curl localhost:9867/screenshot?tabId={tabId} -o screenshot.png

# Full page
curl localhost:9867/screenshot?tabId={tabId}&full=true -o full.png
```

## API Reference

### Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/tabs` | List all tabs |
| POST | `/tabs` | Create new tab |
| DELETE | `/tabs/{id}` | Close tab |
| GET | `/text` | Get accessibility tree |
| GET | `/snapshot` | Get interactive elements |
| GET | `/info` | Get tab URL/title |
| POST | `/action` | Perform action |
| GET | `/screenshot` | Take screenshot |

### Action Types

```json
{
  "kind": "click",
  "ref": "e5",
  "tabId": "tab-xxx"
}
```

```json
{
  "kind": "type",
  "ref": "e2", 
  "text": "input text",
  "tabId": "tab-xxx"
}
```

```json
{
  "kind": "navigate",
  "url": "https://example.com",
  "tabId": "tab-xxx"
}
```

```json
{
  "kind": "scroll",
  "direction": "down",
  "amount": 500,
  "tabId": "tab-xxx"
}
```

### Environment Variables

```bash
PORT=9867                    # Server port (default: 9867)
BRIDGE_HEADLESS=false        # Show browser window
DATA_DIR=/path/to/data       # Data directory
PROFILE=default              # Browser profile
```

## OpenClaw Integration

### Option 1: Direct HTTP Calls

Use `Bash` tool to call Pinchtab HTTP API:

```bash
# Get page content
curl -s localhost:9867/text?tabId=$TAB_ID

# Click element
curl -s -X POST localhost:9867/action \
  -H "Content-Type: application/json" \
  -d '{"kind":"click","ref":"e5","tabId":"'$TAB_ID'"}'
```

### Option 2: Wrapper Script

Create a wrapper script `pinchtab-browse`:

```bash
#!/bin/bash
BASE_URL="${PINCHTAB_URL:-http://localhost:9867}"

case "$1" in
  open)
    curl -s -X POST "$BASE_URL/tabs" -d "{\"url\":\"$2\"}" | jq -r '.id'
    ;;
  snapshot)
    curl -s "$BASE_URL/text?tabId=$2"
    ;;
  click)
    curl -s -X POST "$BASE_URL/action" \
      -d "{\"kind\":\"click\",\"ref\":\"$2\",\"tabId\":\"$3\"}"
    ;;
  *)
    echo "Usage: pinchtab-browse {open|snapshot|click} <args>"
    ;;
esac
```

### Workflow

1. **Start Pinchtab**: `pinchtab serve &`
2. **Create tab**: Get `tabId` from new tab
3. **Read page**: `GET /text?tabId=X` → returns elements with refs
4. **Interact**: `POST /action` with ref from step 3
5. **Repeat**: Re-snapshot after significant changes

## Advanced Features

### Dashboard Mode

```bash
pinchtab dashboard
```

Opens web UI at http://localhost:9867 for:
- Profile management
- Multi-instance orchestration
- Visual browser control

### Profiles

```bash
# List profiles
curl localhost:9867/profiles

# Start profile
curl -X POST localhost:9867/profiles/{name}/start

# Stop profile
curl -X POST localhost:9867/profiles/{name}/stop
```

### Stealth Mode

Pinchtab includes advanced stealth injection:
- Randomized viewport sizes
- Realistic timing
- Canvas fingerprint randomization
- WebGL spoofing

Enable via environment:
```bash
STEALTH=true pinchtab serve
```

## Comparison with OpenClaw Browser

| Feature | OpenClaw Browser | Pinchtab |
|---------|-----------------|----------|
| Integration | Native | External HTTP |
| Token cost | High (DOM/screenshot) | Low (accessibility tree) |
| Stealth | Basic | Advanced |
| Multi-instance | Manual | Built-in dashboard |
| Framework | Playwright | Custom + CDP |

## Troubleshooting

- **Port already in use**: Change port with `PORT=9876 pinchtab serve`
- **Chrome not found**: Run `pinchtab install`
- **Tab not found**: Check `curl localhost:9867/tabs` for valid IDs
- **Timeout**: Increase with `--timeout 30000`

## Links

- Website: https://pinchtab.com
- GitHub: https://github.com/pinchtab/pinchtab
- Issues: https://github.com/pinchtab/pinchtab/issues
