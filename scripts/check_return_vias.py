#!/usr/bin/env python3
"""Check return-path stitching at signal layer changes (RULES.md §4.7)."""

import json
from fnmatch import fnmatchcase
from math import dist
from pathlib import Path

from board_geometry import BOARD, field, items, load_board, pads, point, segments


def check_through_pads(board, grounds, power):
    exceptions = {
        (ref, net, x, y): limit for ref, net, x, y, limit in json.loads(
            Path(__file__).with_name("return_pad_exceptions.json").read_text())
    }
    through_pads = [pad for pad in pads(board) if pad[3] == "thru_hole"]
    ground_contacts = grounds + [location for _, net, location, *_ in through_pads
                                 if net == "GND"]
    endpoints = {(track.net, track.layer, location)
                 for track in segments(board) for location in (track.start, track.end)}
    checked = failures = 0
    for ref, net, location, *_ in through_pads:
        if net == "GND" or any(fnmatchcase(net, pattern) for pattern in power):
            continue
        if not all((net, layer, location) in endpoints for layer in ("F.Cu", "B.Cu")):
            continue
        checked += 1
        distance = min((dist(location, ground) for ground in ground_contacts), default=float("inf"))
        limit = exceptions.get((ref, net, *location), 1.0)
        if distance > limit + 0.000001:
            print(f"{ref} {net} {location}: closest ground contact is {distance:.3f} mm away, "
                  f"limit {limit:.2f} mm")
            failures += 1
    print(f"Through-pad layer changes: {checked - failures}/{checked} passed")
    return failures


def main() -> int:
    settings = json.loads(BOARD.with_suffix(".kicad_pro").read_text())["net_settings"]
    power = [entry["pattern"] for entry in settings["netclass_patterns"]
             if entry["netclass"] == "Power"]
    exceptions = {
        (net, x, y): limit for net, x, y, limit in json.loads(
            Path(__file__).with_name("return_via_exceptions.json").read_text())
    }
    board = load_board()
    vias = [(field(via, "net")[0], point(via, "at")) for via in items(board, "via")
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
    return int(failures + check_through_pads(board, grounds, power) > 0)


if __name__ == "__main__":
    raise SystemExit(main())
