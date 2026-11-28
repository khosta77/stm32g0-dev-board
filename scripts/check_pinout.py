#!/usr/bin/env python3
"""Check the schematic nets that define the board's external and shared interfaces."""

import os
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXPECTED = {
    "/MCU_SWCLK": "U101.36 JP801.2 J805.22",
    "/MCU_SWDIO": "U101.35 JP801.4 J805.21",
    "/STL_SWCLK": "R220.2 JP801.1",
    "/STL_SWDIO": "R219.2 JP801.3",
    "/st_link/STL_SWCLK": "U203.26 R220.1",
    "/st_link/STL_SWDIO": "U203.27 R219.1",
    "/FL_CS": "U101.20 R501.1 J805.19",
    "/SD_CS": "U101.19 R507.1 J806.23",
    "/W_CS": "U101.34 R404.1 J805.23",
    "/I2C1_SCL": "U101.47 J801.1 J806.1 U601.1 U602.1",
    "/I2C1_SDA": "U101.48 J801.2 J806.2 U601.6 U602.6",
    "/A0": "U101.11 J804.1 J805.7",
    "/A1": "U101.12 J804.2 J805.8",
    "/A2": "U101.13 J804.3 J805.9",
    "/A3": "U101.14 J804.4 J805.10",
    "/A4": "U101.17 J804.5 J805.11",
    "/A5": "U101.18 J804.6 J805.12",
    "/D0": "U101.22 J802.8 J806.18",
    "/D1": "U101.23 J802.7 J806.17",
    "/D2": "U101.24 J802.6 J806.16",
    "/D3": "U101.33 J802.5 J806.15",
    "/D4": "U101.37 J802.4 J806.14",
    "/D5": "U101.38 J802.3 J806.13",
    "/D6": "U101.39 J802.2 J806.12",
    "/D7": "U101.40 J802.1 J806.11",
    "/D8": "U101.41 J801.10 J806.10",
    "/D9": "U101.46 J801.9 J806.9",
    "/D10": "U101.45 J801.8 J806.8",
    "/D11": "U101.44 J801.7 J806.7",
    "/D12": "U101.43 J801.6 J806.6",
    "/D13": "U101.42 J801.5 J806.5",
}


def main() -> int:
    with tempfile.TemporaryDirectory() as directory:
        netlist = Path(directory) / "schematic.xml"
        subprocess.run(
            [os.environ.get("KICAD_CLI", "kicad-cli"), "sch", "export", "netlist",
             "--format", "kicadxml", "-o", str(netlist), str(ROOT / "g0_dev_board.kicad_sch")],
            check=True,
        )
        nets = {
            node.attrib["name"]: {
                f"{pin.attrib['ref']}.{pin.attrib['pin']}" for pin in node.findall("node")
            }
            for node in ET.parse(netlist).findall("./nets/net")
        }

    failures = 0
    for name, pins in EXPECTED.items():
        missing = set(pins.split()) - nets.get(name, set())
        if missing:
            print(f"{name}: missing {', '.join(sorted(missing))}")
            failures += 1
    print(f"Critical schematic nets: {len(EXPECTED) - failures}/{len(EXPECTED)} passed")
    return int(failures > 0)


if __name__ == "__main__":
    raise SystemExit(main())
