<h1 align="center">g0_dev_board</h1>

<p align="center">
  Открытая отладочная плата на STM32G0 для разработки
  <a href="https://github.com/khosta77/stm32-sdk">stm32-sdk</a>
  (C++20, только CMSIS, без HAL).
</p>

<p align="center">
  <a href="LICENSE"><img alt="License: CERN-OHL-P v2" src="https://img.shields.io/badge/License-CERN--OHL--P%20v2-blue.svg" /></a>
  <a href="https://www.oshwa.org/definition/"><img alt="Open Source Hardware" src="https://img.shields.io/badge/Open%20Source-Hardware-0099B0.svg" /></a>
  <img alt="KiCad 10" src="https://img.shields.io/badge/KiCad-10-314CB6.svg" />
</p>

> **Прототип.** Плата ещё не изготавливалась и не проверялась в железе.
> Проект прошёл ERC и DRC, но перед заказом сверьте стек слоёв и ограничения
> выбранного завода (см. раздел «Производство»).

<p align="center">
  <img src="docs/images/board.png" alt="g0_dev_board, 3D-вид верхней стороны" width="100%" />
</p>

## Назначение

Плата для обкатки драйверов и методологии SDK на STM32G0. Расширения
подключаются через шилды Arduino Uno R3 (CNC Shield V3, модули GSM/Wi-Fi),
все сигналы МК выведены на две гребёнки для логического анализатора.

- Встроенный программатор ST-LINK/V2-1-совместимый (DAPLink или Black Magic Probe)
- USB-UART на USART1, через него же работает ROM-загрузчик STM32G0
- Ethernet 10/100 на W5500, флэш 32 Мбит и microSD на общей шине SPI2
- Два датчика температуры TMP100: на верхней и нижней стороне платы
- Перемычки как на Nucleo: измерение тока МК (JP_IDD), отключение программатора

## Основные характеристики

| Параметр | Значение |
| --- | --- |
| МК | STM32G0B1CCT6 (LQFP-48), pin-to-pin совместим с STM32G071CBT6 |
| Программатор | STM32F103CBT6, USB Mini-B (J201), SWD на МК через JP_SWD 2x3 |
| USB-UART | FT232RL, USB Mini-B (J301) |
| Ethernet | W5500 + RJ45 HR911105A (магнитика в разъёме) |
| Память | W25Q32JVSSIQ (4 МБ) + microSD (Hirose DM3AT), общая SPI2 |
| Датчики | 2x TMP100 на I2C1 (0x4E, 0x4A) |
| Питание | от любого из двух USB через диоды Шоттки, LDO AP7361C-33E на 3.3 В |
| Расширение | разъёмы Arduino Uno R3 (без ICSP), 2 гребёнки ЛА 1x27 |
| Плата | 80 x 114 мм, 4 слоя: сигнал / GND / GND / сигнал |

Полная таблица назначения выводов МК — на листе `scheme/cpu.kicad_sch`
(и в [PDF схемы](docs/schematic.pdf)). Подписи выводов гребёнок ЛА нанесены
на шелкографию в формате «сигнал + порт МК».

Для интеграции прошивки см. [полную распиновку](docs/pinout.md) и
[руководство по работе с STM32 SDK](docs/stm32-sdk.md) на английском.

## Содержимое репозитория

- `g0_dev_board.kicad_pro`, `g0_dev_board.kicad_sch`, `scheme/` — схема
  (KiCad 10, 8 листов)
- `g0_dev_board.kicad_pcb`, `g0_dev_board.kicad_dru` — плата и
  дополнительные правила DRC
- `g0_dev_board.kicad_sym`, `g0_dev_board.pretty/` — проектные библиотеки
- [`manufacturing/`](manufacturing/) — Gerber, сверловка, BOM и CPL в формате JLCPCB
- [`docs/`](docs/) — [PDF схемы](docs/schematic.pdf) и изображение платы
- [`scripts/export_manufacturing.py`](scripts/export_manufacturing.py) —
  генерация всех выгрузок одной командой
- [`RULES.md`](RULES.md) — правила расстановки и трассировки платы
- [`AGENTS.md`](AGENTS.md) — состав, соглашения проекта, нюансы для прошивки

## Производство

Файлы в `manufacturing/` подготовлены под JLCPCB и подходят большинству
заводов:

- `gerber/` — медь F/In1/In2/B, маска, паста, шелкография, контур,
  сверловка PTH/NPTH (Excellon) с картами отверстий;
- `BOM-g0_dev_board.csv` — колонки `Comment, Designator, Footprint, LCSC Part #`;
- `CPL-g0_dev_board.csv` — колонки `Designator, Mid X, Mid Y, Layer, Rotation`.

Перед заказом:

- **Стек и ограничения завода.** Геометрия дифпар рассчитана для
  JLC04161H-7628. Переходные отверстия 0.45/0.30 и 0.40/0.30 мм.
  Согласуйте стек и кольцо 0.05 мм для меньших переходных с производителем.
- **Нижняя сторона.** U602 и C602 стоят на нижней стороне: при заводском
  монтаже нужна сборка второй стороны, иначе их паяют вручную.
- **Коды LCSC не заданы** для J201/J301 (USB Mini-B), J805/J806 (гребёнки 1x27)
  и низкопрофильных стоек JP101/JP201/JP801. Заказывайте эти позиции отдельно.
- **Стойки под шилдом.** Для JP101 и JP201 нужны 1×2, для JP801 — 2×3, шаг
  2.54 мм и квадратный штырь 0.64 мм. Выбирайте низкопрофильный корпус и
  высоту голых штырей от платы до 6.2 мм. Для шунтов Samtec SNT нужна длина
  сопряжения от 4.32 мм. Размерный вариант для заказа в серии MTLW —
  корпус 1.52 мм, штырь 4.45 мм и паяемый хвост около 2.54 мм.
  Перед монтажом шилда снимите шунты и проверьте зазор до нижней стороны
  конкретного шилда. [Стойки MTLW](https://suddendocs.samtec.com/catalog_english/tlw_th.pdf) ·
  [Шунты SNT](https://suddendocs.samtec.com/catalog_english/snm.pdf)
- **Не устанавливаются (DNP):** C109, C301, C701, R703 — в BOM и CPL их нет.
- **Повороты в CPL** взяты из KiCad. Для части корпусов нулевой угол JLCPCB
  отличается от KiCad — проверьте ориентацию в предпросмотре сборки на
  сайте завода.

## Лицензия

Оригинальные исходники проекта распространяются под
[CERN Open Hardware Licence Version 2 - Permissive](LICENSE) (CERN-OHL-P v2).
Источник: <https://github.com/khosta77/stm32g0-dev-board>.

Символы и посадочные места из библиотек KiCad распространяются на своих
условиях — см. [NOTICE](NOTICE) и [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md).
Изменения проекта записываются в [CHANGES.txt](CHANGES.txt), авторы — в
[AUTHORS.md](AUTHORS.md), порядок участия — в [CONTRIBUTING.md](CONTRIBUTING.md).
