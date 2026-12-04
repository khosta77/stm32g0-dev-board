# STM32 SDK integration

Use this hardware reference when adding a board configuration or a bring-up
example to [stm32-sdk](https://github.com/khosta77/stm32-sdk). Use C++20 and CMSIS.
The SDK checkout inspected for this reference (`develop`, `a72d14b`) has a
STM32F4 device layer. A G0 build first needs device registration, CMSIS headers,
Cortex-M0+ startup and vectors, clock configuration, and a linker layout for
the selected part. Follow the SDK's porting instructions and use the STM32G0
peripheral register definitions.

The target is U101, STM32G0B1CCT6 (LQFP-48, 256 KiB flash). STM32G071CBT6 is
the intended pin-compatible alternative. Use its own device and memory
configuration. Avoid variants with the `N` suffix, which use pins 30 and 31
for VSS and VDDIO2 instead of the board's PC6 and PC7. STM32F103CBT6 (U203) runs
separate debugger firmware. For package pads, electrical net names, and
connector numbering, see the [board pinout](pinout.md).

## On-board peripherals

Directions are from U101's perspective. AF numbers are from the
[CPU sheet](../scheme/cpu.kicad_sch) and its device datasheet references.

| Function | U101 pins and mode | Wiring and initial behavior |
| --- | --- | --- |
| User LEDs | PA5 and PC7, GPIO outputs | `LED0` (LD701, green) and `LED1` (LD702, red), both active high. Optional PWM is TIM2_CH1 AF2 and TIM3_CH2 AF1, respectively. |
| USER button | PC13, GPIO input | SW702 drives `BTN` low when pressed. The board provides a pull-up and a capacitor. |
| RESET button | PF2/NRST | SW701 drives `NRST` low. Keep this pad in reset mode. |
| ADC potentiometer | PA4, ADC_IN4 | RV101 wiper feeds `POT`. RV101 uses the target supply after JP101. PA4 and PA5 are not 5 V tolerant. |
| Target low-speed crystal | PC14 / PC15 | Y101, 32.768 kHz LSE. The target has no HSE crystal. PF0 and PF1 are available at J805. |
| USB serial via FT232RL | PA9 TX, PA10 RX, USART1 AF1 | USB J301. MCU TX connects to U302 RXD, MCU RX to U302 TXD. The same connection is used for the ROM USART bootloader when boot conditions select it. |
| Shield serial | PB10 RX, PB11 TX, LPUART1 AF1 | Uno D0 and D1. This is a separate serial interface from J301. |
| Shield SPI | PB3 SCK, PB4 MISO, PB5 MOSI, SPI1 AF0 | Uno D13/D12/D11. D10 (PB6) is a GPIO chip select when needed. |
| Shared SPI | PB13 SCK, PB14 MISO, PB15 MOSI, SPI2 AF0 | Used by Ethernet, NOR flash and microSD. See below for chip selects. |
| Temperature I²C | PB8 SCL, PB9 SDA, I2C1 AF6 | Open-drain with board pull-ups to 3.3 V. Also exposed at J801/J806. TMP100 U601 on top is at 7-bit address `0x4E`. U602 on the bottom is at `0x4A` when fitted. |
| SWD | PA13 SWDIO, PA14 SWCLK, plus NRST | Target side of JP801. Keep PA13/PA14 reserved during bring-up. |

Keep PA9/PA10 on their USART1 pads. The schematic uses PA11 for Uno D3
and PA12 for Ethernet chip select. Uno A4/A5 are PA6/PA7. The shield's
I2C1 SDA/SCL are on the separate SDA/SCL contacts. LED1 and Uno D11
both offer TIM3_CH2, and D6/D9 share TIM17 as complementary outputs.
Treat these as shared timer resources when configuring PWM.

### SPI2 devices

| Device | Chip select | Other lines |
| --- | --- | --- |
| W5500 (U401) | PA12, `W_CS`, active low | PA8 is `W_INT` (active low). PC6 is `W_RST` (active low). |
| W25Q32JVSSIQ (U501) | PB1, `FL_CS`, active low | Standard single-bit SPI uses DI/DO. |
| microSD socket (J501) | PB0, `SD_CS`, active low | PB2 is `CARD_DET` (active low when a card is inserted). In SPI mode, CMD is MOSI, DAT0 is MISO and DAT3 is CS. |

Set all chip selects high before driving SCK. Serialize access to SPI2 and
apply each device's clock and mode settings while the bus is idle. With a
card fitted, initialize it first, with at least 74 clocks while CS is high
before sending CMD0. Clock another byte with CS high after releasing the
card. On G0B1 account for the UCPD dead-battery pull-downs on PA8, PB15,
PD0 and PD2. Apply the device's SYSCFG UCPD strobe sequence before relying
on those pins. See the [project firmware notes](../AGENTS.md).

## Power, programming, and first bring-up

- Close JP101 to feed U101, or bridge it with an ammeter for current
  measurement. The target and peripherals have separate supply paths.
  Opening JP101 with external signals or powered peripherals can back-feed
  the target through its inputs. RV101 itself contributes to the measured
  current.
- The default option bytes select software boot configuration and leave
  PA14 available for SWCLK. A blank target can enter the system ROM
  bootloader. Treat changes to option bytes as a separate operation.
- JP201 powers the F103 programmer. For on-board debugging, bridge JP801
  pairs 1–2 (SWCLK), 3–4 (SWDIO) and 5–6 (reset). For an external probe
  connected to U101, remove these bridges and use target-side pins 2, 4 and
  6, plus board ground and target voltage reference as required by the probe.
  J202 programs the F103 itself. J201 is the F103 USB connection. A blank
  F103 requires debugger firmware before it can serve as a probe. The G0
  Cortex-M0+ target has no ITM/SWO.
- Start with SWD attach, a GPIO LED test, USER input and USART1 loopback
  through J301. Then exercise the potentiometer ADC, I2C and each SPI2
  device. Bring up LSE separately from the initial GPIO and serial smoke
  tests.
- The first production order populates the top SMD side only. Check the
  headers, USB connectors, RJ45 and through-hole crystals before using
  those interfaces. J501 and bottom-side U602/C602 also require manual
  population on that batch. Treat an absent card or bottom temperature
  sensor as an optional hardware configuration in bring-up firmware.

This document describes schematic intent. Prototype bring-up results are
still pending.
