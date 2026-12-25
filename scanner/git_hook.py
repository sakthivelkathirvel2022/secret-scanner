import stat
import subprocess
import sys
from pathlib import Path
from scanner.cli import scan_text

HOOK_CONTENT = """#!/usr/bin/env sh
PYTHONPATH=. python -m scanner.git_hook
"""


def get_staged_additions() -> dict[str, str]:
    """Return {file_path: added_lines_text} for staged changes."""
    cmd = ["git", "diff", "--cached", "--unified=0", "--diff-filter=ACMR"]
    result = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if result.returncode != 0:
        print("Error: unable to read git staged diff.", file=sys.stderr)
        return {}

    additions: dict[str, list[str]] = {}
    current_file: str | None = None

    for line in result.stdout.splitlines():
        if line.startswith("+++ b/"):
            current_file = line[6:]
            additions.setdefault(current_file, [])
        elif line.startswith("+") and not line.startswith("+++") and current_file:
            additions[current_file].append(line[1:])

    return {path: "\n".join(lines) for path, lines in additions.items() if lines}


def install_hook(repo_root: Path = Path(".")) -> Path:
    hooks_dir = repo_root / ".git" / "hooks"
    if not hooks_dir.exists():
        raise FileNotFoundError(f"Not a git repository: {repo_root.resolve()}")

    hook_path = hooks_dir / "pre-commit"
    hook_path.write_text(HOOK_CONTENT, encoding="utf-8")
    mode = hook_path.stat().st_mode
    hook_path.chmod(mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    return hook_path


def run_hook() -> int:
    staged = get_staged_additions()
    findings = []

    for file_path, added_text in staged.items():
        if any(part in {".git", ".venv", "node_modules", "tests"} for part in Path(file_path).parts):
            continue
        findings.extend(scan_text(added_text, file_path))

    if not findings:
        return 0

    print("\n[secret-scanner] Potential secrets detected in staged changes:")
    for f in findings:
        print(
            f"  - {f.file_path} (staged line {f.line_no}) "
            f"[{f.detector}] entropy={f.entropy} match={f.masked_match}"
        )
    print("\nCommit blocked. Remove the secret or add an approved allowlist marker.")
    return 1


if __name__ == "__main__":
    if "--install" in sys.argv:
        path = install_hook()
        print(f"Installed pre-commit hook at {path}")
        raise SystemExit(0)
    raise SystemExit(run_hook())