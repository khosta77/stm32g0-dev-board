#!/usr/bin/env bash
set -eu

project_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
kicad_cli="${KICAD_CLI:-kicad-cli}"
if [[ $# -gt 0 ]]; then
    report_dir="$1"
    mkdir -p "$report_dir"
else
    report_dir="$(mktemp -d)"
fi

printf 'KiCad reports: %s\n' "$report_dir"
"$kicad_cli" version

status=0
"$kicad_cli" sch erc --exit-code-violations \
    -o "$report_dir/erc.rpt" "$project_root/g0_dev_board.kicad_sch" || status=1
"$kicad_cli" pcb drc --schematic-parity --exit-code-violations \
    -o "$report_dir/drc.rpt" "$project_root/g0_dev_board.kicad_pcb" || status=1

exit "$status"
