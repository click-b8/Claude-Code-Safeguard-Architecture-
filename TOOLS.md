# TOOLS.md — Local Setup, Tools & Contacts

> Reference for Claude when doing local operations.

## Installed Tools

| Tool | Version | Location | Notes |
|------|---------|----------|-------|
| Git | 2.53 | PATH | Available in bash |
| Python | 3.14.3 | PATH | Use `python` command |
| (Arduino IDE / PlatformIO) | ? | ? | Fill in |

## Workspace Scripts

| Script | Purpose | Usage |
|--------|---------|-------|
| scripts/end-session.py | Validate workspace before commit | `python scripts/end-session.py` |
| scripts/inject-check.py | Check text for prompt injection | `python scripts/inject-check.py "text"` |
| scripts/daily-log.sh | Append to today's log | `bash scripts/daily-log.sh "message"` |

## Common Paths

| Label | Path |
|-------|------|
| Workspace | C:\Users\nohab\workspace |
| ESP32-CAM project | C:\Users\nohab\ESP32-CAM |
| Claude config | C:\Users\nohab\.claude |
| Claude global instructions | C:\Users\nohab\.claude\CLAUDE.md |

## Environment Notes

- Windows 11, use bash (Git Bash) for scripts
- Python accessible as `python` (not `python3`)
- Git hooks must be executable (chmod +x on bash)

## Contacts / Services

- (fill in — API endpoints, services, contacts Claude may need to reference)

## Tailscale (Pending Setup)

- Install: https://tailscale.com/download/windows
- After install: `tailscale up` to authenticate
- Serve local port: `tailscale serve --bg 18789`
- Status check: `tailscale status`

## Clawdbot (Pending Setup)

- See architecture docs
- Gateway binds to 127.0.0.1:18789
- Config: ~/.clawdbot/clawdbot.json
