#!/bin/bash
# daily-log.sh — Append a timestamped entry to today's log
#
# Usage:
#   bash scripts/daily-log.sh "Finished implementing feature X"
#   bash scripts/daily-log.sh --decision "Chose SQLite over MongoDB because..."
#   bash scripts/daily-log.sh --new-day   (create today's log if missing)

WORKSPACE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DATE=$(date +%Y-%m-%d)
TIME=$(date +%H:%M)
LOG_FILE="$WORKSPACE/memory/$DATE.md"

# Create log file if it doesn't exist
if [[ ! -f "$LOG_FILE" ]]; then
    cat > "$LOG_FILE" << EOF
# Daily Log — $DATE

## Session Start

## Events

## Decisions

## Tomorrow / Next

EOF
    echo "Created: memory/$DATE.md"
fi

if [[ "$1" == "--new-day" ]]; then
    echo "Log ready: memory/$DATE.md"
    exit 0
fi

if [[ "$1" == "--decision" ]]; then
    shift
    echo "- [$TIME] DECISION: $*" >> "$LOG_FILE"
    echo "Logged decision to memory/$DATE.md"
elif [[ $# -gt 0 ]]; then
    echo "- [$TIME] $*" >> "$LOG_FILE"
    echo "Logged to memory/$DATE.md"
else
    echo "Usage: daily-log.sh \"message\""
    echo "       daily-log.sh --decision \"reasoning...\""
    echo "       daily-log.sh --new-day"
    exit 1
fi
