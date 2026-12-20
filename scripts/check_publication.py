#!/usr/bin/env python3
"""Fail when a reviewed public tree contains Atlas operational material."""

from __future__ import annotations

import ipaddress
import os
import re
import subprocess
import sys
from pathlib import Path


BLOCKED_SUFFIXES = {".crt", ".key", ".kubeconfig", ".p12", ".p8", ".pem"}
BLOCKED_TEXT = (
    re.compile(r"-----BEGIN (?:EC |OPENSSH |RSA )?PRIVATE KEY-----"),
    re.compile(r"\b(?:[a-z0-9-]+\.)*home\.arpa\b", re.I),
    re.compile(r"\bATLAS-[A-Z0-9-]*(?:PASSWORD|PASSPHRASE|TOKEN|PRIVATE-KEY)[A-Z0-9-]*-v\d+\b"),
    re.compile(r"\b(?:password|passphrase|api[_-]?key|token|secret)\s*[:=]\s*['\"]?[^\s<'\"${}]{8,}", re.I),
)
IPV4 = re.compile(r"(?<![\d.])(?:\d{1,3}\.){3}\d{1,3}(?![\d.])")


def tracked(root: Path) -> list[Path]:
    output = subprocess.check_output(["git", "ls-files", "-z"], cwd=root)
    return [root / name.decode() for name in output.split(b"\0") if name]


def private_terms() -> tuple[str, ...]:
    raw = os.environ.get("ATLAS_PUBLICATION_DENY_TERMS", "")
    terms = tuple(term.strip() for term in raw.splitlines() if term.strip())
    if not terms:
        raise ValueError("private publication policy is unavailable")
    return terms


def findings(
    root: Path,
    paths: list[Path] | None = None,
    deny_terms: tuple[str, ...] = (),
) -> list[str]:
    problems: list[str] = []
    for path in paths or tracked(root):
        relative = path.relative_to(root)
        if relative == Path("tests/test_publication.py"):
            continue
        if path.suffix.lower() in BLOCKED_SUFFIXES:
            problems.append(f"{relative}: blocked sensitive file type")
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, IsADirectoryError):
            continue
        for number, line in enumerate(text.splitlines(), 1):
            if any(pattern.search(line) for pattern in BLOCKED_TEXT) or any(
                term.casefold() in line.casefold() for term in deny_terms
            ):
                problems.append(f"{relative}:{number}: blocked operational or credential material")
            for candidate in IPV4.findall(line):
                try:
                    address = ipaddress.ip_address(candidate)
                except ValueError:
                    continue
                if address.is_private:
                    problems.append(f"{relative}:{number}: private address")
    return problems


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    try:
        deny_terms = private_terms()
    except ValueError as error:
        print(f"PUBLICATION_SAFETY_STOP reason={error}", file=sys.stderr)
        return 2
    problems = findings(root, deny_terms=deny_terms)
    if problems:
        print("\n".join(problems), file=sys.stderr)
        return 1
    print(f"PUBLICATION_SAFETY_PASS files={len(tracked(root))}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
