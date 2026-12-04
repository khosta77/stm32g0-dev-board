# g0_dev_board

Отладочная плата на STM32G0 для разработки SDK https://github.com/khosta77/stm32-sdk
(C++20, CMSIS-only, без HAL). Порт SDK на G0 запланирован в вехе v0.4.x (issues #3, #11, #94).
Плата нужна для обкатки драйверов и методологии; расширения — через шилды Arduino Uno
(CNC Shield V3, модули GSM/WiFi).

## Порядок работы

- Перед правкой проверьте `git status --short --branch` и `git diff`. Учитывайте
  правки пользователя в рабочей копии.
- Перед изменением файлов схемы или платы убедитесь, что проект закрыт в KiCad
  и в репозитории нет файлов `*.lck`.
- Для расстановки и трассировки соблюдайте [RULES.md](RULES.md).
- После правки схемы или платы запустите `bash scripts/check_kicad.sh`.
  Скрипт проверяет ERC, DRC и соответствие платы схеме. Настройку пути к KiCad
  и расположение отчётов см. в [CONTRIBUTING.md](CONTRIBUTING.md#проверки-kicad).

## Состав

- Главный МК: **STM32G0B1CCT6** (LQFP-48, 256K/144K). Pin-to-pin совместим с **STM32G071CBT6**.
  Версии с суффиксом `N` не ставить (VDDIO2 на пинах 30/31).
  DAC в плате не используется; критичные функции не завязаны на USB/FDCAN/SPI3/I2C3/USART5-6
  (их нет у G071).
- Программатор: ST-LINK/V2-1-совместимый на STM32F103CBT6, прошивка DAPLink (HIC stm32f103xb)
  или Black Magic Probe. Официальная прошивка ST на чистый F103 не ставится.
- USB-UART: FT232RL на USART1 (PA9/PA10, там же ROM-загрузчик G0).
- Ethernet: W5500 + RJ45 HR911105A (магнитика внутри).
- Флэш W25Q32JVSSIQ + microSD (Hirose DM3AT) — на общей SPI2 с W5500, раздельные CS.
- 2× TMP100 на I2C1: U601 0x4E на верхней стороне, U602 0x4A на нижней (сравнение температуры сторон).
- Питание: USB ST-Link и USB FT232, каждый VBUS через свой Шоттки на общую +5V;
  LDO AP7361C-33E (SOT-223) → +3.3V.
- Перемычки как на Nucleo/Discovery: JP_IDD (питание МК), JP_STL_PWR (питание программатора),
  JP_SWD 2x3 (подключение программатора к МК, без джамперов — SWD для внешней платы).
- Разъёмы Arduino Uno R3 без ICSP; однорядные гребёнки логического анализатора 1x27 с двух сторон.

Полная таблица назначения выводов МК — на листе `scheme/cpu.kicad_sch` (объект table).

## Структура проекта

KiCad **10** (формат `version 20260306`). Корневая схема — `g0_dev_board.kicad_sch`, листы — в `scheme/`, плата — `g0_dev_board.kicad_pcb`.
Позиционные обозначения нумеруются по схеме «номер листа × 100»:

| Лист | Содержимое | Обозначения |
|---|---|---|
| cpu | STM32G0B1CCT6, обвязка, LSE, подстроечник ADC, JP_IDD | 1xx |
| st_link | ST-LINK на F103, USB J201, LDO, JP_STL_PWR | 2xx |
| ft232rl | FT232RL, USB J301 | 3xx |
| w5500 | W5500, RJ45 | 4xx |
| w32 | флэш W25Q32, microSD | 5xx |
| tmp10x | 2× TMP100 | 6xx |
| leds | светодиоды, кнопки RESET/USER | 7xx |
| headers | разъёмы Uno, гребёнки ЛА, JP_SWD | 8xx |

Новый компонент получает следующий свободный номер своего листа. Существующие обозначения не менять.

## Правила работы со схемой

- Перед крупной правкой — бэкап (`g0_dev_board-backups/`) или чистое состояние git.
- После любой правки: ERC (`kicad-cli sch erc`) без ошибок и предупреждений, и сравнение
  нетлистов до/после (`kicad-cli sch export netlist`), если связность не должна была меняться.
- Пассивка: корпус 0805, ряд E24. Исключения (E96: 49.9 Ом, 12.4 кОм у W5500) — только с обоснованием.
- Спорные решения документируются прямо на схеме текстовыми блоками на русском:
  что сделано, почему, ссылка на источник (документ + таблица/страница).
- Факты о компонентах — только из даташитов и официальных референсов. Не подтверждённое помечать.
- Координаты объектов — на сетке 1.27 мм.

`kicad-cli`: `/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli`.

## Плата

Правила расстановки и трассировки — в `RULES.md` (обязательно к соблюдению, ссылки вида `RULES.md §N.M`).

- Форм-фактор: портрет ~80×114 мм, зона шилда Uno повёрнута (POWER/A0-A5 слева, D0-D13 справа),
  гребёнки ЛА 1x27 по краям с полосой под подписи. Под шилдом — только низкие компоненты
  (высота ≤ ~8 мм); USB, RJ45, microSD, кнопки, LED, перемычки — вне зоны шилда.
- 4 слоя: F.Cu (сигналы) / In1.Cu (GND) / In2.Cu (GND) / B.Cu (сигналы и магистрали питания). Дифпары: USB 90 Ом, Ethernet MDI 100 Ом —
  ширины уточнить по стеку выбранного завода.
- Компоновка по критичным связям: F103 у USB J201, FT232 у USB J301, W5500 у RJ45,
  кварцы вплотную к своим чипам, LDO между USB-входами и потребителями.
- Производство: проект должен подходить для трёх вариантов — полная сборка на заводе,
  частичная (завод паяет R/C/разъёмы, микросхемы вручную), голая плата.
  Отсюда: компоненты по возможности из библиотеки JLCPCB/LCSC, BOM и файл расстановки,
  реперные знаки, маркировка полярности на шелкографии, компоненты на верхней стороне
  (исключение — U602 и C602 на B.Cu: при заводской сборке нужна нижняя сторона или ручная пайка).
- Переходные отверстия: минимум 0.3/0.4 мм (сверло/площадка). Кольцо 0.05 мм — проверить,
  что выбранный завод его допускает.
- Завод (JLCPCB / PCBWay / российский) ещё не выбран.
- Производственные выходы (`manufacturing/`: Gerber, сверловка, BOM/CPL в формате JLCPCB;
  `docs/schematic.pdf`) генерирует `python3 scripts/export_manufacturing.py`.
  После правок схемы или платы — перегенерировать и добавить запись в `CHANGES.txt`.

## Лицензия

CERN-OHL-P v2 (`LICENSE`, `NOTICE`), автор — `AUTHORS.md`, сторонние материалы —
`THIRD-PARTY-NOTICES.md`.

## Материалы

Ссылки на даташиты компонентов также находятся в полях `Datasheet` на схеме.
Источники по трассировке и согласованию цепей перечислены в [RULES.md](RULES.md#источники).

| Узел | Документ и раздел |
|---|---|
| STM32G0B1 | [ST DS13560](https://www.st.com/resource/en/datasheet/stm32g0b1cc.pdf): выводы, электрические характеристики, защита NRST. [ST AN5096](https://www.st.com/resource/en/application_note/an5096-getting-started-with-stm32g0-mcus-hardware-development-stmicroelectronics.pdf): питание, тактирование и отладка. |
| ST-Link | [ST STM32F103x8/xB](https://www.st.com/resource/en/datasheet/stm32f103cb.pdf): выводы, питание и тактирование. |
| USB–UART | [FTDI FT232R USB UART IC Data Sheet](https://ftdichip.com/document/usb-ic-data-sheets/): Pin Out and Signal Description, Application Examples. |
| Ethernet | [WIZnet W5500 Datasheet](https://docs.wiznet.io/Product/Chip/Ethernet/W5500/datasheet): Pin Assignment и SPI. |
| Питание | [Diodes AP7361C](https://www.diodes.com/assets/Datasheets/AP7361C.pdf): Pin Descriptions и тепловые характеристики. |
| Датчики температуры | [TI TMP100](https://www.ti.com/product/TMP100): даташит TMP10x, адресация и подключение ADD0/ADD1. |

## Известные нюансы для прошивки SDK

Read the [board pinout](docs/pinout.md) and [STM32 SDK integration guide](docs/stm32-sdk.md)
before assigning firmware pins or configuring board peripherals.

- UCPD dead battery: после сброса на PA8, PB15 (SPI2_MOSI), PD0, PD2 может быть включён Rd ~5.1 кОм;
  в начале инициализации выставить `UCPDx_STROBE` в `SYSCFG_CFGR1`.
- SPI2 общая для W5500/флэша/SD: мьютекс на шину; SD инициализировать первой
  (≥74 такта при CS=1, CMD0) и после снятия CS_card слать dummy-байт.
- Option bytes по умолчанию: nBOOT_SEL=1 — вывод BOOT0 игнорируется, пустая flash → ROM-загрузчик.
- На Cortex-M0+ нет ITM/SWO — линия SWO программатора не используется.

## Git

Conventional Commits: заголовок на английском, тело на русском. Пример:

```
feat(schematic): fix peripheral sheets and integrate STM32G0B1CCT6

Главный МК заменён на ...
```

Текущая рабочая ветка — `master`. Используйте другую ветку, если её указал пользователь.
