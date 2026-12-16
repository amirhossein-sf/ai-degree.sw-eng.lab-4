#!/usr/bin/env python3
"""check-ci-workflow.py — assert the manual-derived CI pipeline contract in ci.yml (text checks, no yaml dep).

Usage: check-ci-workflow.py [--selftest] <ci.yml>
Exit: 0 = contract present, 1 = missing items / usage failure.
Contract (manual examples, tag M): push main/develop + PR-to-main triggers, ubuntu-latest,
checkout@v4, setup-python@v5 with Python 3.12 + pip cache, install requirements + pytest/pytest-cov,
`python -m compileall src` build step, `pytest --cov=src --cov-report=term-missing`.
"""
import sys

REQUIRED = [
    "pull_request",
    "push:",
    "main",
    "develop",
    "ubuntu-latest",
    "actions/checkout@v4",
    "actions/setup-python@v5",
    "3.12",
    "cache: pip",
    "requirements.txt",
    "pytest",
    "pytest-cov",
    "python -m compileall src",
    "pytest --cov=src --cov-report=term-missing",
]

GOOD = """
name: CI
on:
  push:
    branches: [main, develop]
  pull_request:
    branches: [main]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
          cache: pip
      - run: pip install -r requirements.txt pytest pytest-cov
      - run: python -m compileall src
      - run: pytest --cov=src --cov-report=term-missing
"""

BAD = "name: CI\non: [push]\njobs: {}\n"


def check_text(text: str, label: str) -> int:
    missing = [item for item in REQUIRED if item not in text]
    for item in missing:
        print(f"[MISSING] {label}: {item}", file=sys.stderr)
    return 1 if missing else 0


def selftest() -> int:
    rc = 0
    if check_text(GOOD, "selftest-good") != 0:
        rc = 1
    if check_text(BAD, "selftest-bad") == 0:
        rc = 1
    print("[PASS] check-ci-workflow selftest" if rc == 0 else "[FAIL] check-ci-workflow selftest", file=sys.stderr if rc else sys.stdout)
    return rc


def main(argv: list[str]) -> int:
    if len(argv) == 2 and argv[1] == "--selftest":
        return selftest()
    if len(argv) != 2:
        print("usage: check-ci-workflow.py [--selftest] <ci.yml>", file=sys.stderr)
        return 1
    try:
        text = open(argv[1], encoding="utf-8").read()
    except OSError as exc:
        print(f"[MISSING] cannot read {argv[1]}: {exc}", file=sys.stderr)
        return 1
    return check_text(text, argv[1])


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
