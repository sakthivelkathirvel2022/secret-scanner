import json
import re
import sys
from pathlib import Path
from scanner.entropy import Finding, mask_secret, shannon_entropy
from scanner.rules import DUMMY_MARKERS, PATTERNS

TOKEN_RE = re.compile(r'[A-Za-z0-9_\-+/=]{20,}')


def scan_text(text: str, file_path: str, entropy_threshold: float = 4.5) -> list[Finding]:
    findings: list[Finding] = []
    for line_no, line in enumerate(text.splitlines(), start=1):
        lowered = line.lower()
        for name, pattern in PATTERNS.items():
            for match in pattern.finditer(line):
                raw = match.group(0)
                findings.append(Finding(file_path, line_no, f'regex:{name}', mask_secret(raw), round(shannon_entropy(raw), 2)))
        for match in TOKEN_RE.finditer(line):
            raw = match.group(0)
            ent = shannon_entropy(raw)
            if ent >= entropy_threshold and not any(m in lowered for m in DUMMY_MARKERS):
                findings.append(Finding(file_path, line_no, 'entropy', mask_secret(raw), round(ent, 2)))
    return findings


def main() -> int:
    target = Path(sys.argv[1] if len(sys.argv) > 1 else '.')
    findings: list[Finding] = []
    paths = [target] if target.is_file() else [p for p in target.rglob('*') if p.is_file() and not any(part in {'.git', '.venv', '__pycache__'} for part in p.parts)]
    for path in paths:
        try:
            findings.extend(scan_text(path.read_text(encoding='utf-8'), str(path)))
        except UnicodeDecodeError:
            continue
    print(json.dumps([f.__dict__ for f in findings], indent=2))
    return 1 if findings else 0


if __name__ == '__main__':
    raise SystemExit(main())
