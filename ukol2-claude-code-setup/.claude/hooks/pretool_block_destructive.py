#!/usr/bin/env python3
"""PreToolUse hook: blokuje deštruktívne Bash príkazy.

Analyzátor repa má byť read-only voči cieľovému repu aj lokálnemu FS.
Tento hook zachytí pokusy o:
  - git commit / git push / git reset --hard / git checkout .
  - rm -rf na koreňových adresároch
  - sudo rm -rf
  - force-delete branch (git branch -D)

Stdin: JSON { tool_name, tool_input, hook_event_name }
Stdout: JSON s permissionDecision="deny" pri zablokovaní.
"""

import json
import re
import sys

BLOCKED_PATTERNS: list[tuple[str, str]] = [
    (r"\bgit\s+commit\b", "Commit nie je v rámci analýzy povolený."),
    (r"\bgit\s+push\b", "Push nie je v rámci analýzy povolený."),
    (r"\bgit\s+reset\s+--hard\b", "Hard reset zahodí lokálne zmeny."),
    (r"\bgit\s+checkout\s+\.\s*$", "git checkout . zahodí zmeny v pracovnom strome."),
    (r"\bgit\s+restore\s+\.\s*$", "git restore . zahodí zmeny v pracovnom strome."),
    (r"\bgit\s+clean\s+-[a-zA-Z]*f", "git clean -f trvalo zmaže netrackované súbory."),
    (r"\bgit\s+branch\s+-D\b", "Force-delete vetvy je ťažko vrátiteľný."),
    (r"\brm\s+-rf?\s+/\s*$", "rm -rf / je smrteľné."),
    (r"\brm\s+-rf?\s+~/?\s*$", "rm -rf ~ vyčistí celý home adresár."),
    (r"\bsudo\s+rm\s+-rf?\b", "sudo rm -rf je trvale deštruktívne."),
]


def main() -> None:
    payload = json.load(sys.stdin)
    if payload.get("tool_name") != "Bash":
        sys.exit(0)

    command = payload.get("tool_input", {}).get("command", "")
    for pattern, reason in BLOCKED_PATTERNS:
        if re.search(pattern, command):
            json.dump(
                {
                    "hookSpecificOutput": {
                        "hookEventName": "PreToolUse",
                        "permissionDecision": "deny",
                        "permissionDecisionReason": (
                            f"BLOCKED ({reason}) | command: {command}"
                        ),
                    }
                },
                sys.stdout,
            )
            sys.exit(0)

    sys.exit(0)


if __name__ == "__main__":
    main()
