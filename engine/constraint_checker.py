"""
ContextCov Constraint Checker — extract NEVER/ALWAYS/MUST rules from .md files
and validate changed files against file-pattern constraints.

Pure functions: Path in, dicts out. No ProjectContext coupling.
"""
import re
from pathlib import Path

# Match lines containing uppercase NEVER, ALWAYS, or MUST as whole words
_CONSTRAINT_RE = re.compile(
    r'^.*?\b(NEVER|ALWAYS|MUST)\b.*$', re.MULTILINE
)

# Extract file/dir patterns from backtick-wrapped content (e.g. `autoagent/`)
# Matches path-like tokens: word/ or word/word or ./word
_BACKTICK_PATH_RE = re.compile(r'`[^`]*?(\b[\w._-]+/[\w._/-]*)`|`(\./[\w._/-]+)`')

# Also catch .ext patterns like .env, .secret
_DOT_FILE_RE = re.compile(r'`(\.[a-zA-Z0-9_]+)`')


def extract_constraints(md_path: Path) -> list[dict]:
    """Parse a single .md file for NEVER/ALWAYS/MUST constraint lines.

    Returns list of dicts: {keyword, rule, source_file, line_num}
    """
    if not md_path.exists():
        return []

    text = md_path.read_text(encoding="utf-8", errors="replace")
    results = []

    for i, line in enumerate(text.splitlines(), start=1):
        m = _CONSTRAINT_RE.match(line)
        if m:
            keyword = m.group(1)
            results.append({
                "keyword": keyword,
                "rule": line.strip(),
                "source_file": str(md_path),
                "line_num": i,
            })

    return results


def extract_all_constraints(directory: Path) -> list[dict]:
    """Scan all .md files in a directory for constraints."""
    if not directory.exists():
        return []

    results = []
    for md_file in sorted(directory.glob("*.md")):
        results.extend(extract_constraints(md_file))
    return results


def classify_constraint(rule: dict) -> dict:
    """Add type and file_pattern fields to a constraint dict.

    - If the rule text contains a backtick-wrapped path (with /), set file_pattern
    - If the rule text contains a backtick-wrapped .ext, set file_pattern
    - Otherwise, mark as behavioral (not auto-checkable)
    """
    text = rule["rule"]
    classified = dict(rule)

    # Try backtick path first (e.g. `autoagent/`, `secrets/`)
    path_match = _BACKTICK_PATH_RE.search(text)
    if path_match:
        classified["file_pattern"] = path_match.group(1) or path_match.group(2)
        classified["type"] = "file_pattern"
        return classified

    # Try dot-file pattern (e.g. `.env`)
    dot_match = _DOT_FILE_RE.search(text)
    if dot_match:
        classified["file_pattern"] = dot_match.group(1)
        classified["type"] = "file_pattern"
        return classified

    classified["file_pattern"] = None
    classified["type"] = "behavioral"
    return classified


def check_file_constraints(
    rules: list[dict], changed_files: list[str]
) -> list[dict]:
    """Check changed files against file-pattern constraints.

    Args:
        rules: list of constraint dicts (must have file_pattern key)
        changed_files: list of file paths (relative to repo root)

    Returns:
        list of violation dicts: {file, rule}
    """
    violations = []
    for rule in rules:
        pattern = rule.get("file_pattern")
        if not pattern:
            continue
        for f in changed_files:
            if pattern in f:
                violations.append({"file": f, "rule": rule})
    return violations
