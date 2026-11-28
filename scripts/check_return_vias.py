#!/usr/bin/env python3
"""Check return-path stitching next to through signal vias (RULES.md §4.7)."""

import json
from fnmatch import fnmatchcase
from math import dist
from pathlib import Path

from board_geometry import BOARD, field, items, load_board, point


def main() -> int:
    settings = json.loads(BOARD.with_suffix(".kicad_pro").read_text())["net_settings"]
    power = [entry["pattern"] for entry in settings["netclass_patterns"]
             if entry["netclass"] == "Power"]
    exceptions = {
        (net, x, y): limit for net, x, y, limit in json.loads(
            Path(__file__).with_name("return_via_exceptions.json").read_text())
    }
    vias = [(field(via, "net")[0], point(via, "at")) for via in items(load_board(), "via")
            if set(field(via, "layers")) == {"F.Cu", "B.Cu"}]
    grounds = [location for net, location in vias if net == "GND"]
    checked = failures = existing_exceptions = 0
    for net, location in vias:
        if net == "GND" or any(fnmatchcase(net, pattern) for pattern in power):
            continue
        checked += 1
        distance = min((dist(location, ground) for ground in grounds), default=float("inf"))
        limit = exceptions.get((net, *location), 1.0)
        if distance > limit + 0.000001:
            print(f"{net} {location}: closest GND via is {distance:.3f} mm away, limit {limit:.2f} mm")
            failures += 1
        elif distance > 1.000001:
            existing_exceptions += 1
    print(f"Return vias: {checked - failures}/{checked} passed, "
          f"{existing_exceptions} existing exceptions")
    return int(failures > 0)


if __name__ == "__main__":
    raise SystemExit(main())
