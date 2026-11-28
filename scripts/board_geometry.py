"""Read the geometric objects used by the board regression checks."""

import json
import re
from dataclasses import dataclass
from pathlib import Path
from math import cos, radians, sin

BOARD = Path(__file__).resolve().parent.parent / "g0_dev_board.kicad_pcb"
TOKEN = re.compile(r'"(?:\\.|[^"\\])*"|[^\s()"]+|[()]')
Point = tuple[float, float]


def load_board() -> list:
    stack: list[list] = [[]]
    for token in TOKEN.finditer(BOARD.read_text(encoding="utf-8")):
        value = token.group()
        if value == "(":
            stack.append([])
        elif value == ")":
            item = stack.pop()
            stack[-1].append(item)
        else:
            stack[-1].append(json.loads(value) if value.startswith('"') else value)
    return stack[0][0]


def items(node: list, tag: str):
    return (item for item in node if isinstance(item, list) and item[0] == tag)


def field(node: list, tag: str) -> list:
    return next(items(node, tag))[1:]


def point(node: list, tag: str) -> Point:
    x, y, *_ = field(node, tag)
    return float(x), float(y)


@dataclass(frozen=True)
class Segment:
    start: Point
    end: Point
    layer: str
    net: str
    width: float


def segments(board: list):
    for item in items(board, "segment"):
        yield Segment(point(item, "start"), point(item, "end"),
                      field(item, "layer")[0], field(item, "net")[0],
                      float(field(item, "width")[0]))


def pads(board: list):
    for footprint in items(board, "footprint"):
        ref = next(prop[2] for prop in items(footprint, "property") if prop[1] == "Reference")
        x, y = point(footprint, "at")
        rotation = field(footprint, "at")[2:]
        angle = radians(float(rotation[0])) if rotation else 0.0
        for pad in items(footprint, "pad"):
            net = next(items(pad, "net"), None)
            if net is None:
                continue
            dx, dy = point(pad, "at")
            center = round(x + dx * cos(angle) + dy * sin(angle), 6), round(
                y - dx * sin(angle) + dy * cos(angle), 6)
            size = point(pad, "size")
            pad_rotation = field(pad, "at")[2:]
            pad_angle = radians(float(pad_rotation[0])) if pad_rotation else 0.0
            yield (f"{ref}.{pad[1]}", net[1], center, pad[2],
                   field(pad, "layers"), size, pad_angle)
