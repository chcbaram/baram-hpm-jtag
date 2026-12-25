# BARAM-HPM-JTAG

HPM5301(RISC-V) 한 칩으로 만든 USB 디버거 보드입니다. JTAG, SWD, 타깃 UART, ESP32 자동 다운로드를 USB-C 하나로 연결합니다. [BARAM-FTDI-JTAG](https://github.com/chcbaram/baram-ftdi-jtag) 의 외형과 커넥터를 그대로 두고 FT2232HL 을 MCU 로 바꿨습니다.

<img src="docs/images/board-3d.png" width="760" alt="BARAM-HPM-JTAG R1.0 3D 모습. 왼쪽 USB-C 와 DFU·RST 버튼, 위쪽 EN·BOOT 버튼과 ESP32 커넥터 두 개, 오른쪽 SWD 와 JTAG 커넥터, 아래쪽 MCU JTAG 패드와 3V3_O 스위치">

> **현재 상태:** 하드웨어 R1.0 설계와 생산 파일까지 끝났습니다. 아직 제작해서 동작을 확인하지 않았고, 펌웨어도 없습니다. 아래 기능은 회로가 지원하는 범위이며, 실제로 쓰려면 펌웨어가 필요합니다.

## 프로젝트 개요

- **프로브 안에서 직접 처리하는 디버거.** FTDI 방식은 PC 툴이 JTAG/SWD 신호를 만들지만, 이 보드는 MCU 펌웨어가 만듭니다. CMSIS-DAP 펌웨어를 올리면 툴마다 드라이버를 맞출 필요가 없습니다.
- **공개 펌웨어를 고쳐 쓸 예정입니다.** 핀 배치를 HSLink Pro 에 맞췄습니다. [CherryDAP](https://github.com/cherry-embedded/CherryDAP) 와 [ProbeX](https://github.com/probex-embedded/probex-firmware) 를 이 보드에 맞게 고치는 일은 아직 시작하지 않았습니다.
- **외형과 커넥터가 기존 보드와 같습니다.** 보드 크기, 홀, 커넥터 위치를 BARAM-FTDI-JTAG 에서 그대로 가져왔습니다.
- **AI 와 함께 설계했습니다.** Claude Code 를 EasyEDA Pro 에 연결해 회로도, 배치, 배선, 검사를 진행했습니다. 그때 쓴 스크립트가 [`tools/easyeda`](tools/easyeda/README.md) 에 있습니다.
- **JLCPCB 에서 저렴하게 만드는 것을 기준으로 했습니다.** 부품은 모두 JLCPCB 재고품이고 윗면에만 있습니다.

## 주요 사양

| 항목 | 내용 |
|---|---|
| MCU | HPM5301IEG1 (RISC-V 360 MHz, 내장 플래시 1 MB, QFN48) |
| USB | USB-C, USB 2.0 High-Speed (MCU 내장 PHY) |
| 디버그 | JTAG 10핀(CN1), SWD 6핀(CN3). SWO 는 CN1 의 TDO 핀 |
| UART | 타깃 UART 1개, 모든 커넥터 공통 |
| ESP32 | 7핀 헤더(H5), 6핀 커넥터(CN2). DTR/RTS 자동 다운로드 회로, EN·BOOT 버튼 |
| 타깃 전원 | 3.3 V 출력, 3V3_O 스위치로 켜고 끔 |
| 신호 전압 | 3.3 V 전용 |
| 보호 | USB·JTAG·SWD·UART·ESP32 신호 ESD, 0.5 A 복귀형 퓨즈, 5 V 역전류 차단(LM66100) |
| 버튼·LED | DFU, RST, EN, BOOT 버튼 / ACT, USR, PWR, 3V3_O LED |
| MCU 다운로드 | UART0 부트로더(기존 커넥터 사용), MCU JTAG 패드(H6) |
| 기판 | 70 × 50 mm, 2층, 1.6 mm, 홀 4개 (간격 64 × 44 mm) |

## MCU: HPM5301IEG1

HPMicro 의 HPM5300 계열 가운데 기본형입니다. High-Speed USB PHY 와 플래시가 칩 안에 있어 외부 부품이 적습니다.

| 항목 | MCU 사양 | 이 보드에서 |
|---|---|---|
| CPU | RISC-V(RV32-IMAFDCBP) 360 MHz, 배정밀도 FPU, DSP | 24 MHz 크리스털 |
| 캐시·로컬 메모리 | L1 명령/데이터 캐시 16 KB씩, ILM/DLM 128 KB씩 | |
| SRAM | 총 288 KB (ILM/DLM 포함) | |
| 플래시 | 내장 1 MB | 외부 플래시와 EEPROM 없음 |
| USB | USB 2.0 OTG 1개, HS PHY 내장 | USB-C |
| SPI | 4개 | SPI1 은 SWD, SPI2 는 JTAG |
| UART | 5개 | UART2 는 타깃 UART, UART0 은 다운로드와 SWO |
| ADC | 16비트 1개 | 타깃 3V3 전압 측정 (1/2 분압) |
| GPIO | 29개 (QFN48) | |
| 동작 온도 | -40 ~ 105 °C (주변 온도) | MCU 기준. 보드는 다른 부품에 따라 달라짐 |

출처: [HPM5300 데이터시트 Rev0.12](https://www.hpmicro.com/Public/Uploads/uploadfile/files/20251126/HPM5300DSV012.pdf) (중국어). SPI·UART 등의 개수는 HPM5301 기준이며, 패키지에 따라 핀으로 나오는 수가 다릅니다.

## 블록도

<a href="docs/images/block.svg"><img src="docs/images/block.svg" width="900" alt="BARAM-HPM-JTAG 블록도. HPM5301 을 중심으로 왼쪽에 USB-C, MCU JTAG 패드, 버튼, 크리스털, LED, 오른쪽에 JTAG·SWD, 타깃 UART, 자동 다운로드 신호와 커넥터 네 개, 맨 아래에 전원 흐름"></a>

## 커넥터 핀맵

<a href="docs/images/pinout.svg"><img src="docs/images/pinout.svg" width="1000" alt="BARAM-HPM-JTAG R1.0 커넥터 핀맵. 위쪽 H5 와 CN2 ESP32, 오른쪽 CN3 SWD 와 CN1 JTAG, 아래쪽 H6 MCU JTAG 의 핀 번호와 신호 이름"></a>

<table>
<tr><th>CN1 · JTAG (1.25 mm 10핀)</th><th>CN3 · SWD (1.25 mm 6핀)</th><th>H5 · ESP32 (2.54 mm 1×7)</th><th>CN2 · ESP32 (1.25 mm 6핀)</th><th>H6 · MCU JTAG (2.54 mm 1×7 패드)</th></tr>
<tr valign="top"><td>

| 핀 | 신호 |
|---|---|
| 1 | 3V3 |
| 2 | TDO (SWO) |
| 3 | TDI |
| 4 | TCK (SWCLK) |
| 5 | TMS (SWDIO) |
| 6 | TRST |
| 7 | T_RX |
| 8 | T_TX |
| 9, 10 | GND |

</td><td>

| 핀 | 신호 |
|---|---|
| 1 | 3V3 |
| 2 | SWDIO |
| 3 | SWCLK |
| 4 | GND |
| 5 | T_RX |
| 6 | T_TX |

</td><td>

| 핀 | 신호 |
|---|---|
| 1 | 5V |
| 2 | 3V3 |
| 3 | GND |
| 4 | T_TX |
| 5 | T_RX |
| 6 | EN |
| 7 | BOOT |

</td><td>

| 핀 | 신호 |
|---|---|
| 1 | 5V |
| 2 | GND |
| 3 | T_TX |
| 4 | T_RX |
| 5 | EN |
| 6 | BOOT |

</td><td>

| 핀 | 신호 |
|---|---|
| 1 | 3V3 |
| 2 | TDO |
| 3 | TDI |
| 4 | TCK |
| 5 | TMS |
| 6 | RST |
| 7 | GND |

</td></tr>
</table>

- `T_TX`/`T_RX` 는 **타깃 기준** 이름입니다. 타깃의 TX 를 `T_TX` 에, RX 를 `T_RX` 에 그대로 연결합니다.
- CN1 과 CN3 은 신호를 함께 쓰므로 한 번에 하나만 연결합니다.
- CN1, CN3, H5 의 `3V3` 은 3V3_O 스위치를 거친 타깃용 3.3 V 입니다. 타깃에 자체 전원이 있으면 스위치를 OFF 로 둡니다.
- H5, CN2 의 `5V` 는 USB 5 V(퓨즈와 역전류 차단 뒤)입니다. 타깃 쪽 5 V 가 PC 로 흐르지 않습니다.
- H6 은 **이 보드의 MCU** 를 굽고 디버깅하는 패드입니다. 타깃용이 아니고, 부품은 달지 않습니다.
- CN1 은 [BARAM-ECAT-H6E](https://github.com/chcbaram/baram-ecat-h6e) 의 JTAG 커넥터와 핀 순서가 같습니다.

### MCU 핀 배정

펌웨어를 만들 때 쓰는 표입니다. HSLink Pro v1.3.1 과 다른 것은 **DTR 과 RTS** 입니다.

<details>
<summary><b>MCU 핀 배정 표</b></summary>

<!-- MCU -->

| 신호 | MCU 핀 | 기능 | 비고 |
|---|---|---|---|
| TCK / SWCLK | PA27, PB11 | SPI1_SCLK, SPI2_SCLK | 두 핀이 묶여 있음. 쓰지 않는 쪽은 입력으로 |
| TMS / SWDIO | PA29, PA28 | SPI1_MOSI, SPI1_MISO | 두 핀을 33 Ω 으로 묶음 |
| TDI | PB13 | SPI2_MOSI | |
| TDO / SWO | PB12, PY01 | SPI2_MISO, UART0_RXD | 두 핀이 묶여 있음 |
| TRST | PB14 | GPIO | |
| SPI CS 연결 | PA26, PB10 | SPI1_CS_0, SPI2_CS_0 | 보드 안에서 서로 연결 |
| 타깃 UART | PA08, PA09 | UART2_TXD, UART2_RXD | PA08 → T_RX, T_TX → PA09 |
| 부트로더 UART | PA00, PA01 | UART0_TXD, UART0_RXD | 타깃 UART 와 같은 선. 평소에는 입력으로 |
| DTR | PY00 | GPIO | HSLink Pro 는 PA06 |
| RTS | PB15 | GPIO | HSLink Pro 는 PA05 |
| 타깃 전압 | PB08, PB09 | ADC | 3V3 의 1/2 |
| ACT LED | PA31 | GPIO | HIGH 에서 켜짐 |
| USR LED | PA10 | GPIO | HIGH 에서 켜짐 |
| DFU 버튼 | PA03 | BOOT1, GPIO | 누르면 HIGH |
| MCU JTAG | PA04, PA05, PA06, PA07 | TDO, TDI, TCK, TMS | H6 전용. 다른 기능으로 바꾸지 않음 |

<!-- /MCU -->

</details>

## 스위치, 버튼, LED

| 이름 | 동작 |
|---|---|
| RST | MCU 리셋 |
| DFU | 누른 채 RST 를 누르면 다운로드 모드. 동작 중에는 펌웨어가 버튼으로 읽을 수 있음 |
| EN | ESP32 리셋 |
| BOOT | ESP32 다운로드 모드 (IO0) |
| 3V3_O 스위치 | 커넥터 3V3 핀으로 타깃에 3.3 V 공급 |
| PWR | 디버거 3.3 V 전원 (녹색) |
| ACT, USR | 펌웨어가 제어 (적색, 흰색) |
| 3V3_O 옆 LED | 타깃 3.3 V 공급 중 (적색) |

## 이 보드에 펌웨어 굽기

| 하고 싶은 것 | 방법 |
|---|---|
| 첫 다운로드 | USB-UART 를 `T_TX`, `T_RX`, `GND` 에 연결하고 MCU 내장 부트로더(UART0)로 굽습니다. 빈 칩은 스스로 다운로드 모드로 들어갑니다 |
| 다시 굽기 | DFU 를 누른 채 RST 를 눌러 다운로드 모드로 들어갑니다 |
| JTAG 으로 굽기, 디버깅 | H6 패드에 다운로드 지그나 핀을 연결합니다. JTAG 전용 핀이라 펌웨어가 도는 중에도 쓸 수 있습니다 |

- USB-UART 의 TX 는 `T_TX` 에, RX 는 `T_RX` 에 연결합니다. 이때는 이 보드가 다운로드를 받는 쪽이므로 어댑터의 TX 가 MCU 입력(`T_TX`)으로 들어가야 합니다. BARAM-FTDI-JTAG 로 구울 때는 두 보드의 `T_TX` 와 `T_RX` 를 서로 바꿔 연결합니다.
- 이 패키지(QFN48)는 내장 부트로더의 USB 다운로드를 지원하지 않습니다. USB 로 업데이트하려면 UF2 같은 부트로더를 먼저 구워야 합니다.
- 위 방법은 사용자 매뉴얼을 기준으로 설계한 것이며, 보드로 확인하지는 않았습니다.

## BARAM-FTDI-JTAG 와 다른 점

| 항목 | BARAM-FTDI-JTAG | BARAM-HPM-JTAG |
|---|---|---|
| 칩 | FT2232HL + EEPROM + 버퍼 | HPM5301IEG1 |
| SWDIO | CN3 2번이 TDO 신호에 연결 | CN3 2번이 TMS 신호에 연결. CN1 에서도 5번(TMS)이 SWDIO |
| 5 V 역전류 차단 | 없음 | LM66100 |
| ACT·USR LED | 대기 중 희미하게 켜짐 (R1.0) | 풀다운으로 방지 |
| 추가된 것 | - | DFU·RST 버튼, MCU JTAG 패드(H6) |

보드 외형, 홀, 커넥터의 위치와 핀 순서는 같습니다. 바꾼 이유는 [`docs/changes.md`](docs/changes.md) 에 있습니다.

## 보드 윗면

<img src="docs/images/board-top.png" width="760" alt="BARAM-HPM-JTAG R1.0 윗면 3D 모습">

## 생산 파일

[`hardware/production`](hardware/production) 에 JLCPCB 주문용 거버, BOM, 부품 좌표(CPL)가 있습니다. 부품은 34종 83개입니다.

- 2층, 1.6 mm 입니다.
- 비아는 모두 지름 0.61 mm, 구멍 0.305 mm 관통입니다.
- H6 은 패드만 쓰므로 BOM 에 없습니다.
- 주문할 때 미리보기에서 부품 방향을 확인합니다. 실물 검증은 아직입니다.

## 폴더

| 위치 | 내용 |
|---|---|
| [`hardware/BARAM-HPM-JTAG`](hardware/BARAM-HPM-JTAG) | EasyEDA Pro 프로젝트 (회로도 2페이지, PCB) |
| [`hardware/production`](hardware/production) | 거버, BOM, CPL |
| [`hardware/reference`](hardware/reference) | 원본 BARAM-FTDI-JTAG 의 EasyEDA 프로젝트 |
| [`docs/STATUS.md`](docs/STATUS.md) | 진행 상태, 남은 확인 항목 |
| [`docs/changes.md`](docs/changes.md) | 설계 결정과 이유 |
| [`tools/easyeda`](tools/easyeda/README.md) | 회로도·PCB 생성, 배선, 검사 스크립트 |

핀맵과 블록도는 `python3 docs/images/gen_images.py` 로 다시 만듭니다.

## 라이선스

[MIT](LICENSE)
