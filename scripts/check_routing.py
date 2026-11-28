#!/usr/bin/env python3
"""Check critical routed paths and power widths against RULES.md."""

from collections import defaultdict
from heapq import heappop, heappush
from math import atan2, cos, degrees, dist, sin

from board_geometry import field, items, load_board, pads, point, segments

PAIRS = {
    "FT232 USB": (("J301.3", "U302.15"), ("J301.2", "U302.16")),
    "ST-Link USB": (("J201.3", "R213.1", "R213.2", "U203.33"),
                    ("J201.2", "R214.1", "R214.2", "U203.32")),
    "Ethernet TX": (("U401.2", "J401.1"), ("U401.1", "J401.2")),
    "Ethernet RX": (("U401.6", "C407.1", "C407.2", "J401.3"),
                    ("U401.5", "C406.1", "C406.2", "J401.6")),
}
CRYSTALS = (
    ("U101.2", "Y101.1"), ("U101.3", "Y101.2"),
    ("U203.5", "Y201.1"), ("U203.6", "Y201.2"),
    ("U401.31", "Y401.1"), ("U401.30", "Y401.2"),
)
PAIR_LIMITS = {
    "FT232 USB": (20.0, 6.82),
    "ST-Link USB": (17.0, 1.27),
    "Ethernet TX": (23.0, 1.27),
    "Ethernet RX": (33.0, 1.27),
}
POWER_WIDTHS = {
    "+5V": 0.5, "+3.3V": 0.3, "+3V3_STL": 0.3, "+3V3_MCU": 0.3,
    "/ft232rl/VBUS_FT": 0.5, "/st_link/VBUS_STL": 0.5,
    "Net-(D204-A)": 0.5, "Net-(D301-A)": 0.5,
}
# Local escape segments identified by net and unordered endpoints on F.Cu.
POWER_ESCAPE_WIDTHS = {
    ("+5V", (152.3, 56.23), (155.0, 56.23)): 0.4,
    ("/ft232rl/VBUS_FT", (151.92, 46.55), (151.92, 47.46)): 0.3,
    ("/st_link/VBUS_STL", (119.4, 46.55), (119.4, 47.46)): 0.3,
}


def shortest(graph: dict, start: list, end: list) -> float:
    queue = [(0.0, node) for node in start]
    visited = set()
    while queue:
        length, node = heappop(queue)
        if node in end:
            return length
        if node not in visited:
            visited.add(node)
            for other, weight in graph[node]:
                heappush(queue, (length + weight, other))
    raise ValueError("no connected route")


def main() -> int:
    board = load_board()
    tracks = list(segments(board))
    pad_index = {ref: (net, center, layers, size, angle)
                 for ref, net, center, _, layers, size, angle in pads(board)}
    graphs = defaultdict(lambda: defaultdict(list))
    via_nets = set()

    def connect(net, a, b, length):
        graphs[net][a].append((b, length))
        graphs[net][b].append((a, length))

    for track in tracks:
        connect(track.net, (track.start, track.layer), (track.end, track.layer),
                dist(track.start, track.end))
    thickness = float(field(next(items(board, "general")), "thickness")[0])
    for via in items(board, "via"):
        net = field(via, "net")[0]
        via_nets.add(net)
        a, b = field(via, "layers")
        xy = point(via, "at")
        if {a, b} == {"F.Cu", "B.Cu"}:
            connect(net, (xy, a), (xy, b), thickness)

    def length(path: tuple[str, ...]) -> float:
        result = 0.0
        for left, right in zip(path[::2], path[1::2]):
            net, *a = pad_index[left]
            other_net, *b = pad_index[right]
            if net != other_net:
                raise ValueError(f"{left} and {right} are on different nets")
            graph = graphs[net]

            def terminals(center, layers, size, angle):
                nodes = []
                for node in graph:
                    if node[1] not in layers and "*.Cu" not in layers:
                        continue
                    dx, dy = node[0][0] - center[0], node[0][1] - center[1]
                    local_x = dx * cos(angle) - dy * sin(angle)
                    local_y = dx * sin(angle) + dy * cos(angle)
                    if abs(local_x) <= size[0] / 2 + 0.000002 and abs(local_y) <= size[1] / 2 + 0.000002:
                        nodes.append(node)
                if not nodes:
                    raise ValueError(f"no routed endpoint in pad at {center}")
                nearest = min(dist(center, node[0]) for node in nodes)
                return [node for node in nodes if dist(center, node[0]) <= nearest + 0.000002]

            result += shortest(graph, terminals(*a), terminals(*b))
        return result

    failures = []
    for name, (left, right) in PAIRS.items():
        try:
            a, b = length(left), length(right)
            skew = abs(a - b)
            print(f"{name}: {a:.3f} / {b:.3f} mm, skew {skew:.3f} mm")
            max_length, max_skew = PAIR_LIMITS[name]
            if max(a, b) > max_length:
                failures.append(f"{name}: route length exceeds {max_length} mm")
            if skew > max_skew:
                failures.append(f"{name}: skew exceeds {max_skew} mm")
        except (KeyError, ValueError) as error:
            failures.append(f"{name}: {error}")

    forbidden = {pad_index[ref][0] for pair in CRYSTALS for ref in pair}
    forbidden.update(pad_index[ref][0] for name in ("Ethernet TX", "Ethernet RX")
                     for path in PAIRS[name] for ref in path)
    failures.extend(f"{net}: via forbidden by RULES.md §4.4" for net in sorted(via_nets & forbidden))

    for track in tracks:
        dx = track.end[0] - track.start[0]
        dy = track.end[1] - track.start[1]
        angle = degrees(atan2(dy, dx))
        if abs(angle - 45 * round(angle / 45)) > 0.01:
            failures.append(f"{track.net} {track.start} {track.layer}: off-angle segment")
        minimum = POWER_WIDTHS.get(track.net)
        if track.layer == "F.Cu":
            start, end = sorted((track.start, track.end))
            minimum = POWER_ESCAPE_WIDTHS.get((track.net, start, end), minimum)
        if minimum is not None and track.width < minimum:
            failures.append(f"{track.net} {track.start} {track.layer}: "
                            f"{track.width} mm < {minimum} mm")
    for arc in items(board, "arc"):
        net = field(arc, "net")[0]
        if net in POWER_WIDTHS and float(field(arc, "width")[0]) < POWER_WIDTHS[net]:
            failures.append(f"{net} {point(arc, 'start')}: power arc too narrow")

    for failure in failures:
        print(failure)
    return int(bool(failures))


if __name__ == "__main__":
    raise SystemExit(main())
