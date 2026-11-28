#!/usr/bin/env python3
"""Compare regenerated machine-readable manufacturing files with the repository."""

import difflib
import json
import re
import tempfile
from pathlib import Path

from export_manufacturing import MFG, default_cli, export_manufacturing

SUFFIXES = {".gbr", ".gbrjob", ".drl", ".csv"}
GERBER_DATE = re.compile(r"^%TF\.CreationDate,[^\n]*\*%$")
DATE_STAMP = re.compile(r" date \d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}:\d{2}(?=\*?$)")


def manifest(root: Path) -> set[Path]:
    return {file.relative_to(root) for file in root.rglob("*")
            if file.is_file() and file.suffix in SUFFIXES}


def normalized(path: Path) -> list[str]:
    contents = path.read_text(encoding="utf-8")
    if path.suffix == ".gbrjob":
        job = json.loads(contents)
        job.get("Header", {}).pop("CreationDate", None)
        return json.dumps(job, sort_keys=True, ensure_ascii=False, indent=2).splitlines()
    lines = contents.splitlines()
    if path.suffix == ".gbr":
        return [DATE_STAMP.sub("", line) if line.startswith("G04 Created by KiCad ") else line
                for line in lines if not GERBER_DATE.fullmatch(line)]
    if path.suffix == ".drl":
        return [DATE_STAMP.sub("", line) if line.startswith("; DRILL file KiCad ") else line
                for line in lines if not line.startswith("; #@! TF.CreationDate,")]
    return lines


def main() -> int:
    with tempfile.TemporaryDirectory() as directory:
        generated = Path(directory)
        export_manufacturing(default_cli(), generated)
        checked_in = manifest(MFG)
        refreshed = manifest(generated)
        failures = len(checked_in ^ refreshed)
        for path in sorted(checked_in - refreshed):
            print(f"Obsolete: {path}")
        for path in sorted(refreshed - checked_in):
            print(f"Missing from repository: {path}")
        for path in sorted(checked_in & refreshed):
            before, after = normalized(MFG / path), normalized(generated / path)
            if before != after:
                failures += 1
                print(f"Outdated: {path}")
                for index, line in enumerate(difflib.unified_diff(before, after, n=2)):
                    if index >= 18:
                        print("...")
                        break
                    print(line)
    if failures:
        print("Regenerate with: python3 scripts/export_manufacturing.py")
    else:
        print(f"Manufacturing: {len(refreshed)} files match")
    return int(failures > 0)


if __name__ == "__main__":
    raise SystemExit(main())
