#!/usr/bin/env python3
"""Regenerate manufacturing outputs (Gerber, drill, JLCPCB BOM/CPL, schematic PDF).

Usage:
    python3 scripts/export_manufacturing.py [--kicad-cli PATH]
"""

import argparse
import csv
import os
import shutil
import subprocess
import sys
import tempfile
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROJECT = "g0_dev_board"
PCB = ROOT / f"{PROJECT}.kicad_pcb"
SCH = ROOT / f"{PROJECT}.kicad_sch"
MFG = ROOT / "manufacturing"
DOCS = ROOT / "docs"
MACOS_CLI = Path("/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli")
LAYERS = (
    "F.Cu,In1.Cu,In2.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,"
    "F.Mask,B.Mask,Edge.Cuts"
)
EXCLUDED_REF_PREFIXES = ("FID", "H")


def run(cli: str, *args: str) -> None:
    result = subprocess.run([cli, *args], capture_output=True, text=True)
    if result.returncode != 0:
        sys.stderr.write(result.stdout + result.stderr)
        raise SystemExit(f"kicad-cli failed: {' '.join(args[:3])}")


def export_gerbers(cli: str, output: Path) -> None:
    gerber_dir = output / "gerber"
    shutil.rmtree(gerber_dir, ignore_errors=True)
    gerber_dir.mkdir(parents=True)
    run(cli, "pcb", "export", "gerbers", "--layers", LAYERS, "--no-protel-ext",
        "--subtract-soldermask", "--check-zones", "-o", f"{gerber_dir}/", str(PCB))
    run(cli, "pcb", "export", "drill", "--format", "excellon", "--excellon-separate-th",
        "--generate-map", "--map-format", "pdf", "--drill-origin", "absolute",
        "-o", f"{gerber_dir}/", str(PCB))


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def write_csv(path: Path, header: list[str], rows: list[list[str]]) -> None:
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def ref_key(ref: str) -> tuple[str, int]:
    prefix = ref.rstrip("0123456789")
    number = ref[len(prefix):]
    return prefix, int(number) if number else 0


def export_bom(cli: str, tmp: Path, output: Path) -> set[str]:
    raw = tmp / "bom.csv"
    run(cli, "sch", "export", "bom", "--fields", "Reference,Value,Footprint,LCSC,${DNP}",
        "--labels", "Ref,Value,Footprint,LCSC,DNP", "--group-by", "",
        "-o", str(raw), str(SCH))
    groups: dict[tuple[str, str, str], list[str]] = defaultdict(list)
    for row in read_csv(raw):
        ref = row["Ref"]
        if row["DNP"] or ref.startswith(EXCLUDED_REF_PREFIXES):
            continue
        footprint = row["Footprint"].split(":")[-1]
        groups[(row["Value"], footprint, row["LCSC"])].append(ref)
    rows = []
    placed: set[str] = set()
    for (value, footprint, lcsc), refs in groups.items():
        refs.sort(key=ref_key)
        placed.update(refs)
        rows.append([value, ",".join(refs), footprint, lcsc])
    rows.sort(key=lambda r: ref_key(r[1].split(",")[0]))
    write_csv(output / f"BOM-{PROJECT}.csv", ["Comment", "Designator", "Footprint", "LCSC Part #"], rows)
    return placed


def export_cpl(cli: str, tmp: Path, placed: set[str], output: Path) -> None:
    raw = tmp / "pos.csv"
    run(cli, "pcb", "export", "pos", "--side", "both", "--format", "csv", "--units", "mm",
        "--exclude-dnp", "-o", str(raw), str(PCB))
    rows = []
    for row in read_csv(raw):
        ref = row["Ref"]
        if ref not in placed:
            continue
        layer = "top" if row["Side"] == "top" else "bottom"
        rows.append([ref, row["Val"], row["Package"], f"{float(row['PosX']):.4f}mm",
                     f"{float(row['PosY']):.4f}mm", layer, f"{float(row['Rot']):.1f}"])
    rows.sort(key=lambda r: ref_key(r[0]))
    write_csv(output / f"CPL-{PROJECT}.csv",
              ["Designator", "Val", "Package", "Mid X", "Mid Y", "Layer", "Rotation"], rows)


def export_docs(cli: str) -> None:
    DOCS.mkdir(exist_ok=True)
    run(cli, "sch", "export", "pdf", "-o", str(DOCS / "schematic.pdf"), str(SCH))


def default_cli() -> str:
    return os.environ.get("KICAD_CLI") or shutil.which("kicad-cli") or (
        str(MACOS_CLI) if MACOS_CLI.is_file() else "kicad-cli"
    )


def export_manufacturing(cli: str, output: Path) -> None:
    output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        export_gerbers(cli, output)
        placed = export_bom(cli, tmp, output)
        export_cpl(cli, tmp, placed, output)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--kicad-cli", default=default_cli(), help="path to kicad-cli")
    args = parser.parse_args()
    export_manufacturing(args.kicad_cli, MFG)
    export_docs(args.kicad_cli)
    print(f"outputs written to {MFG.relative_to(ROOT)}/ and {DOCS.relative_to(ROOT)}/")


if __name__ == "__main__":
    main()
