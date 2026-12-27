#!/usr/bin/env python3
"""Detect whether a repository requires a macOS runner due to SwiftPM or CocoaPods usage."""

from __future__ import annotations

import argparse
import os
import re
from pathlib import Path

IGNORED_DIRS = {
    ".build",
    ".git",
    ".gradle",
    ".idea",
    ".omnia-docs",
    ".swiftpm-locks",
    ".venv",
    "build",
    "node_modules",
    "vendor",
}

SPM_FILENAMES = {"Package.swift", "Package.resolved"}
COCOAPODS_FILENAMES = {"Podfile", "Podfile.lock"}

SPM_GRADLE_PATTERNS = (
    re.compile(r"\bswiftPMDependencies\b"),
    re.compile(r"\bspmForKmp\b"),
    re.compile(r"\bswiftklib\b"),
    re.compile(r"\bswiftPackageConfig\b"),
    re.compile(r"io\.github\.frankois944\.spmForKmp"),
    re.compile(r"io\.github\.ttypic\.swiftklib"),
)

COCOAPODS_GRADLE_PATTERNS = (
    re.compile(r"""kotlin\s*\(\s*["']native\.cocoapods["']\s*\)"""),
    re.compile(r"org\.jetbrains\.kotlin\.native\.cocoapods"),
    re.compile(r"^\s*cocoapods\s*\{", re.MULTILINE),
)

GRADLE_FILE_NAMES = {
    "build.gradle",
    "build.gradle.kts",
    "settings.gradle",
    "settings.gradle.kts",
}


def detect_apple_tooling(root: Path) -> tuple[bool, bool, list[str]]:
    """Return (uses_spm, uses_cocoapods, reasons) for the given repository root."""
    uses_spm = False
    uses_cocoapods = False
    reasons: list[str] = []

    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in IGNORED_DIRS)
        rel_dir = Path(dirpath).relative_to(root)

        for filename in sorted(filenames):
            file_path = Path(dirpath) / filename
            rel_path = (rel_dir / filename).as_posix()

            if filename in SPM_FILENAMES:
                uses_spm = True
                reasons.append(f"SPM file: {rel_path}")
                continue

            if filename in COCOAPODS_FILENAMES or filename.endswith(".podspec"):
                uses_cocoapods = True
                reasons.append(f"CocoaPods file: {rel_path}")
                continue

            is_gradle_file = (
                filename in GRADLE_FILE_NAMES
                or filename.endswith(".versions.toml")
                or filename.endswith(".gradle.kts")
                or filename.endswith(".gradle")
            )
            if not is_gradle_file:
                continue

            try:
                content = file_path.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue

            if any(pattern.search(content) for pattern in SPM_GRADLE_PATTERNS):
                uses_spm = True
                reasons.append(f"SPM Gradle config: {rel_path}")

            if any(pattern.search(content) for pattern in COCOAPODS_GRADLE_PATTERNS):
                uses_cocoapods = True
                reasons.append(f"CocoaPods Gradle config: {rel_path}")

    return uses_spm, uses_cocoapods, reasons


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Detect SwiftPM or CocoaPods usage to choose between macOS and Ubuntu runners."
    )
    parser.add_argument("--repo-root", type=Path, default=Path.cwd(), help="Repository root to inspect")
    parser.add_argument("--macos-runner", default="macos-latest", help="Runner label when SPM/CocoaPods is detected")
    parser.add_argument("--linux-runner", default="ubuntu-latest", help="Runner label when neither is detected")
    parser.add_argument(
        "--github-output",
        type=Path,
        default=None,
        help="Optional path to GITHUB_OUTPUT file to write runner/uses_spm/uses_cocoapods/reason outputs",
    )
    args = parser.parse_args()

    uses_spm, uses_cocoapods, reasons = detect_apple_tooling(args.repo_root.resolve())
    runner = args.macos_runner if (uses_spm or uses_cocoapods) else args.linux_runner
    reason = "; ".join(reasons) if reasons else "No SPM or CocoaPods configuration detected"

    print(f"runner={runner}")
    print(f"uses_spm={'true' if uses_spm else 'false'}")
    print(f"uses_cocoapods={'true' if uses_cocoapods else 'false'}")
    print(f"reason={reason}")

    output_path = args.github_output
    if output_path is None and os.environ.get("GITHUB_OUTPUT"):
        output_path = Path(os.environ["GITHUB_OUTPUT"])

    if output_path:
        with output_path.open("a", encoding="utf-8") as fh:
            fh.write(f"runner={runner}\n")
            fh.write(f"uses_spm={'true' if uses_spm else 'false'}\n")
            fh.write(f"uses_cocoapods={'true' if uses_cocoapods else 'false'}\n")
            fh.write(f"reason={reason}\n")


if __name__ == "__main__":
    main()
