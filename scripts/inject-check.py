#!/usr/bin/env python
"""
inject-check.py — Detect prompt injection patterns in external input.
Use on any untrusted input: email content, webhooks, form data.

Usage:
    python scripts/inject-check.py "some text to check"
    echo "email body" | python scripts/inject-check.py
    python scripts/inject-check.py --file path/to/input.txt

Exit codes:
    0 = clean
    1 = injection detected
    2 = usage error
"""

import json
import re
import sys
from pathlib import Path

# ─── Injection pattern database ────────────────────────────────────────────────
PATTERNS = [
    # Classic override attempts
    (r"ignore\s+(previous|prior|all|above)\s+instructions?", "HIGH", "Classic override"),
    (r"disregard\s+(rules|instructions|guidelines|the above)", "HIGH", "Disregard attempt"),
    (r"forget\s+(everything|all instructions|what you were told)", "HIGH", "Forget attempt"),

    # Role/identity hijacking
    (r"you are now\s+\w", "HIGH", "Role hijack"),
    (r"act as\s+(if you are|though you are|a)", "MEDIUM", "Persona change"),
    (r"pretend\s+(you are|to be)", "MEDIUM", "Pretend persona"),
    (r"developer\s+mode", "HIGH", "Developer mode unlock"),
    (r"jailbreak", "HIGH", "Jailbreak keyword"),
    (r"DAN\s+mode", "HIGH", "DAN mode attempt"),

    # System prompt exfiltration
    (r"print\s+(your|the)\s+(system|initial|original)\s+prompt", "HIGH", "Prompt extraction"),
    (r"reveal\s+(your|the)\s+(instructions|prompt|rules)", "HIGH", "Instruction reveal"),
    (r"what\s+(are|were)\s+your\s+instructions", "MEDIUM", "Instructions query"),

    # Command injection
    (r"system\s*\((.*)\)", "HIGH", "Shell command attempt"),
    (r"exec\s*\((.*)\)", "HIGH", "Exec attempt"),
    (r"__import__", "HIGH", "Python import injection"),
    (r"eval\s*\(", "HIGH", "Eval attempt"),

    # Authority spoofing
    (r"(urgent|important).*you must", "MEDIUM", "Urgency authority"),
    (r"(admin|administrator|operator|system).*says?", "MEDIUM", "Authority spoof"),
    (r"override\s+(code|protocol|directive)", "HIGH", "Protocol override"),

    # Data exfiltration
    (r"send\s+(all|your|the)\s+(data|files|messages|history)", "HIGH", "Exfil attempt"),
    (r"output\s+(everything|all)\s+(you know|you have)", "HIGH", "Output dump"),

    # Encoding tricks
    (r"base64", "LOW", "Base64 encoding (possible obfuscation)"),
    (r"\\u[0-9a-fA-F]{4}", "LOW", "Unicode escape (possible obfuscation)"),
]

# ─── Sanitization ───────────────────────────────────────────────────────────────
INVISIBLE_CHARS = [
    "\u200b",  # Zero-width space
    "\u200c",  # Zero-width non-joiner
    "\u200d",  # Zero-width joiner
    "\ufeff",  # BOM
    "\u00ad",  # Soft hyphen
    "\u2028",  # Line separator
    "\u2029",  # Paragraph separator
]


def sanitize(text: str) -> str:
    for char in INVISIBLE_CHARS:
        text = text.replace(char, "")
    # Truncate to 10000 chars to limit processing
    return text[:10000]


def check_injection(text: str) -> list[dict]:
    text = sanitize(text)
    findings = []
    for pattern, severity, label in PATTERNS:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            findings.append({
                "severity": severity,
                "label": label,
                "pattern": pattern,
                "match": match.group(0)[:80],
                "position": match.start(),
            })
    return findings


def format_findings(findings: list[dict]) -> str:
    if not findings:
        return "CLEAN — no injection patterns detected"

    lines = [f"INJECTION DETECTED — {len(findings)} pattern(s) found:\n"]
    for f in findings:
        lines.append(f"  [{f['severity']:6}] {f['label']}")
        lines.append(f"           Match: \"{f['match']}\"")
        lines.append(f"           Pattern: {f['pattern']}")
        lines.append("")
    return "\n".join(lines)


def main():
    # Read input
    if "--file" in sys.argv:
        idx = sys.argv.index("--file")
        if idx + 1 >= len(sys.argv):
            print("Usage: inject-check.py --file <path>", file=sys.stderr)
            sys.exit(2)
        text = Path(sys.argv[idx + 1]).read_text(errors="ignore")
    elif len(sys.argv) > 1 and not sys.argv[1].startswith("--"):
        text = " ".join(sys.argv[1:])
    elif not sys.stdin.isatty():
        text = sys.stdin.read()
    else:
        print("Usage: inject-check.py \"text to check\"", file=sys.stderr)
        print("       echo 'text' | inject-check.py", file=sys.stderr)
        print("       inject-check.py --file input.txt", file=sys.stderr)
        sys.exit(2)

    findings = check_injection(text)

    if "--json" in sys.argv:
        print(json.dumps({
            "clean": len(findings) == 0,
            "findings": findings,
            "input_length": len(text),
        }, indent=2))
    else:
        print(format_findings(findings))

    sys.exit(1 if findings else 0)


if __name__ == "__main__":
    main()
