# STM32G0 development board pinout

Hardware baseline: v1.0 silkscreen, manufacturing revision `59d1ead`.
This reference describes board wiring. For firmware setup and alternate
functions, see [SDK integration](stm32-sdk.md). The
[root schematic](../g0_dev_board.kicad_sch), [CPU sheet](../scheme/cpu.kicad_sch)
and [header sheet](../scheme/headers.kicad_sch) define the connections.

## U101 — STM32G0B1CCT6, LQFP-48

Pin numbers are physical package pads. In the signal column, PA11 and PA12
are the GPIOs the firmware should use for pads 33 and 34. The KiCad symbol
also lists PA9 and PA10 for their alternate pad mapping. Port names and
KiCad net names use different namespaces.

| Pad | MCU pin | KiCad net | Direct breakout |
| ---: | --- | --- | --- |
| 1 | `PC13` | `/BTN` | `J805.14` |
| 2 | `PC14` | `/cpu/OSC32_IN` | — |
| 3 | `PC15` | `/cpu/OSC32_OUT` | — |
| 4 | `VBAT` | `+3V3_MCU` | `JP101.2` |
| 5 | `VREF+` | `/cpu/VREF+` | — |
| 6 | `VDD` | `+3V3_MCU` | `JP101.2` |
| 7 | `VSS` | `GND` | `J202.5`, `J801.4`, `J803.6`, `J803.7`, `J805.1`, `J805.13`, `J805.26`, `J805.27`, `J805.5`, `J806.19`, `J806.4` |
| 8 | `PF0` | `/GPIO_PF0` | `J805.15` |
| 9 | `PF1` | `/GPIO_PF1` | `J805.16` |
| 10 | `PF2/NRST` | `/NRST` | `J805.3`, `JP801.6` |
| 11 | `PA0` | `/A0` | `J804.1`, `J805.7` |
| 12 | `PA1` | `/A1` | `J804.2`, `J805.8` |
| 13 | `PA2` | `/A2` | `J804.3`, `J805.9` |
| 14 | `PA3` | `/A3` | `J804.4`, `J805.10` |
| 15 | `PA4` | `/POT` | `J805.17` |
| 16 | `PA5` | `/LED0` | `J805.18` |
| 17 | `PA6` | `/A4` | `J804.5`, `J805.11` |
| 18 | `PA7` | `/A5` | `J804.6`, `J805.12` |
| 19 | `PB0` | `/SD_CS` | `J806.23` |
| 20 | `PB1` | `/FL_CS` | `J805.19` |
| 21 | `PB2` | `/CARD_DET` | `J805.20` |
| 22 | `PB10` | `/D0` | `J802.8`, `J806.18` |
| 23 | `PB11` | `/D1` | `J802.7`, `J806.17` |
| 24 | `PB12` | `/D2` | `J802.6`, `J806.16` |
| 25 | `PB13` | `/SPI2_SCK` | `J806.20` |
| 26 | `PB14` | `/SPI2_MISO` | `J806.21` |
| 27 | `PB15` | `/SPI2_MOSI` | `J806.22` |
| 28 | `PA8` | `/W_INT` | `J806.24` |
| 29 | `PA9` | `/U1_TX` | `J806.25` |
| 30 | `PC6` | `/W_RST` | `J805.25` |
| 31 | `PC7` | `/LED1` | `J805.24` |
| 32 | `PA10` | `/U1_RX` | `J806.26` |
| 33 | `PA11` | `/D3` | `J802.5`, `J806.15` |
| 34 | `PA12` | `/W_CS` | `J805.23` |
| 35 | `PA13` | `/MCU_SWDIO` | `J805.21`, `JP801.4` |
| 36 | `PA14` | `/MCU_SWCLK` | `J805.22`, `JP801.2` |
| 37 | `PA15` | `/D4` | `J802.4`, `J806.14` |
| 38 | `PD0` | `/D5` | `J802.3`, `J806.13` |
| 39 | `PD1` | `/D6` | `J802.2`, `J806.12` |
| 40 | `PD2` | `/D7` | `J802.1`, `J806.11` |
| 41 | `PD3` | `/D8` | `J801.10`, `J806.10` |
| 42 | `PB3` | `/D13` | `J801.5`, `J806.5` |
| 43 | `PB4` | `/D12` | `J801.6`, `J806.6` |
| 44 | `PB5` | `/D11` | `J801.7`, `J806.7` |
| 45 | `PB6` | `/D10` | `J801.8`, `J806.8` |
| 46 | `PB7` | `/D9` | `J801.9`, `J806.9` |
| 47 | `PB8` | `/I2C1_SCL` | `J801.1`, `J806.1` |
| 48 | `PB9` | `/I2C1_SDA` | `J801.2`, `J806.2` |

## Headers and jumpers

Each row lists the net of every physical pin in ascending pin order,
starting at pin 1. `NC` denotes an intentionally unconnected pin. Use the
PCB pin-1 markings and footprint numbering when attaching wiring.
J805/J806 are the left/right logic-analyzer headers as viewed from the top.
J801–J804 carry the Uno shield interface. The board has no separate ICSP
header.

| Reference | Function | Nets from pin 1 onward |
| --- | --- | --- |
| `J801` | Uno digital high | `/I2C1_SCL`, `/I2C1_SDA`, `NC`, `GND`, `/D13`, `/D12`, `/D11`, `/D10`, `/D9`, `/D8` |
| `J802` | Uno digital low | `/D7`, `/D6`, `/D5`, `/D4`, `/D3`, `/D2`, `/D1`, `/D0` |
| `J803` | Uno power | `NC`, `+3.3V`, `/headers/SH_RESET`, `+3.3V`, `+5V`, `GND`, `GND`, `/headers/VIN_SH` |
| `J804` | Uno analog | `/A0`, `/A1`, `/A2`, `/A3`, `/A4`, `/A5` |
| `J805` | Left logic analyzer | `GND`, `+3.3V`, `/NRST`, `+5V`, `GND`, `/headers/VIN_SH`, `/A0`, `/A1`, `/A2`, `/A3`, `/A4`, `/A5`, `GND`, `/BTN`, `/GPIO_PF0`, `/GPIO_PF1`, `/POT`, `/LED0`, `/FL_CS`, `/CARD_DET`, `/MCU_SWDIO`, `/MCU_SWCLK`, `/W_CS`, `/LED1`, `/W_RST`, `GND`, `GND` |
| `J806` | Right logic analyzer | `/I2C1_SCL`, `/I2C1_SDA`, `+3.3V`, `GND`, `/D13`, `/D12`, `/D11`, `/D10`, `/D9`, `/D8`, `/D7`, `/D6`, `/D5`, `/D4`, `/D3`, `/D2`, `/D1`, `/D0`, `GND`, `/SPI2_SCK`, `/SPI2_MISO`, `/SPI2_MOSI`, `/SD_CS`, `/W_INT`, `/U1_TX`, `/U1_RX`, `+5V` |
| `J202` | F103 programming | `+3V3_STL`, `/st_link/F103_SWDIO`, `/st_link/F103_SWCLK`, `/st_link/F103_NRST`, `GND` |
| `JP101` | Target supply / current measurement | `+3.3V`, `+3V3_MCU` |
| `JP201` | F103 supply | `+3.3V`, `+3V3_STL` |
| `JP801` | Target SWD isolation | `/STL_SWCLK`, `/MCU_SWCLK`, `/STL_SWDIO`, `/MCU_SWDIO`, `/STL_RESET`, `/NRST` |
