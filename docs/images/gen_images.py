"""BARAM-HPM-JTAG README 그림 생성기.

    python3 docs/images/gen_images.py

pinout.svg(커넥터 핀맵), block.svg(블록도) 를 만든다. 커넥터 위치는 PCB 좌표(mm, 왼쪽 위 원점)다.
핀을 고치면 README.md 의 핀맵 표도 함께 고친다.
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = "Helvetica, Arial, 'Apple SD Gothic Neo', 'Malgun Gothic', sans-serif"
C = {"pwr": "#d64545", "gnd": "#3b3b3b", "jtag": "#2f6fd6", "uart": "#2e9e5b", "esp": "#d9801a", "mcu": "#7a4fc9"}
KIND = {"5V": "pwr", "3V3": "pwr", "GND": "gnd", "T_TX": "uart", "T_RX": "uart", "EN": "esp", "BOOT": "esp"}
BOARD, EDGE = "#3563ae", "#1f3f75"

# 번호 순서대로 1번부터
CN1 = "3V3 TDO TDI TCK TMS TRST T_RX T_TX GND GND".split()
CN2 = "5V GND T_TX T_RX EN BOOT".split()
CN3 = "3V3 SWDIO SWCLK GND T_RX T_TX".split()
H5 = "5V 3V3 GND T_TX T_RX EN BOOT".split()
H6 = "3V3 TDO TDI TCK TMS RST GND".split()

parts = []
add = parts.append


def text(x, y, s, size=14, weight="normal", anchor="start", fill="#222", rotate=None):
    tr = f' transform="rotate({rotate} {x:g} {y:g})"' if rotate is not None else ""
    add(f'<text x="{x:g}" y="{y:g}" font-family="{FONT}" font-size="{size}" font-weight="{weight}" '
        f'text-anchor="{anchor}" fill="{fill}"{tr}>{s}</text>')


def rect(x, y, w, h, fill, stroke="none", rx=0, sw=1):
    add(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')


def circle(x, y, r, fill, stroke="none"):
    add(f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}" stroke="{stroke}"/>')


def path(pts, color="#9a9a9a", sw=1.3, extra=""):
    add('<path d="M' + "L".join(f"{x:g} {y:g}" for x, y in pts) + f'" stroke="{color}" stroke-width="{sw}" fill="none"{extra}/>')


def begin(w, h, title):
    parts.clear()
    add(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" '
        f'aria-labelledby="t"><title id="t">{title}</title>')
    rect(0, 0, w, h, "#fff")


def save(name):
    add("</svg>")
    open(os.path.join(HERE, name), "w", encoding="utf-8").write("\n".join(parts) + "\n")
    print("ok", name)


# ------------------------------------------------------------------ 핀맵
def pinout():
    W, H, BX, BY, S = 1400, 1130, 250, 262, 12
    BW, BH = 70 * S, 50 * S
    X = lambda mm: BX + mm * S
    Y = lambda mm: BY + mm * S

    def pin(x, y, w=9, h=9):
        rect(x - w / 2, y - h / 2, w, h, "#d9b54a", "#7a5d10")

    def vtag(x, y, num, label, kind, up=True, h=76, w=22):
        """세로 이름표. up: 번호 칸이 아래(보드 위쪽 커넥터)"""
        rect(x - w / 2, y, w, h, C[kind], rx=4)
        ny = y + h - 21 if up else y + 3
        rect(x - w / 2 + 2, ny, w - 4, 18, "#fff", rx=3)
        text(x, ny + 13, num, 12, "bold", "middle", C[kind])
        ly = y + (h - 21) / 2 if up else y + 21 + (h - 21) / 2
        text(x + 4.5, ly, label, 13, "bold", "middle", "#fff", rotate=-90)

    def tag(x, y, num, label, kind, sub="", w=180, h=21):
        rect(x, y - h / 2, w, h, C[kind], rx=4)
        rect(x + 3, y - h / 2 + 2, 22, h - 4, "#fff", rx=3)
        text(x + 14, y + 4.5, num, 12, "bold", "middle", C[kind])
        text(x + 33, y + 5, label, 13.5, "bold", "start", "#fff")
        if sub:
            text(x + w - 8, y + 4.5, sub, 11, "normal", "end", "#fff")

    begin(W, H, "BARAM-HPM-JTAG R1.0 커넥터 핀맵")
    text(40, 50, "BARAM-HPM-JTAG R1.0 — Connector Pinout", 26, "bold")
    text(40, 78, "보드 윗면 기준 · T_TX/T_RX 는 타깃 기준 이름 (타깃의 TX 를 T_TX 에, RX 를 T_RX 에 그대로 연결)", 15, fill="#555")

    rect(BX, BY, BW, BH, BOARD, EDGE, 20, 2)
    for mx in (3, 67):
        for my in (3, 47):
            circle(X(mx), Y(my), 24, "#c98a5a")
            circle(X(mx), Y(my), 15, "#fff")

    # 보드 안쪽
    rect(X(34) - 46, Y(25.1) - 46, 92, 92, "#1d1d1d", rx=5)
    text(X(34), Y(25.1) + 1, "HPM5301", 16, "bold", "middle", "#eee")
    text(X(34), Y(25.1) + 20, "RISC-V", 12, "normal", "middle", "#aaa")
    text(X(34), Y(36), "BARAM-HPM-JTAG", 25, "bold", "middle", "#fff")
    text(X(34), Y(38.2), "R1.0", 15, "bold", "middle", "#fff")
    for x, n, col in ((9.4, "ACT", "#ff6b6b"), (14.2, "USR", "#f4f4f4")):
        rect(X(x) - 11, Y(2.7) - 6, 22, 12, col, rx=2)
        text(X(x), Y(5.4), n, 13, "bold", "middle", "#fff")
    rect(X(6.2) - 11, Y(15.5) - 6, 22, 12, "#7fe07f", rx=2)
    text(X(7.6), Y(15.9), "PWR", 13, "bold", "start", "#fff")
    for x, n in ((19.05, "EN"), (23.4, "BOOT")):
        rect(X(x) - 18, Y(3.4) - 24, 36, 48, "#e4dfd5", "#999", 5)
        circle(X(x), Y(3.4), 12, "#bfb4a2")
        text(X(x), Y(7.1), n, 13, "bold", "middle", "#fff")
    for y, n in ((35.2, "DFU"), (39.8, "RST")):
        rect(X(3.3) - 24, Y(y) - 18, 48, 36, "#e4dfd5", "#999", 5)
        circle(X(3.3), Y(y), 12, "#bfb4a2")
        text(X(5.8), Y(y) + 5, n, 13, "bold", "start", "#fff")
    rect(X(40) - 40, Y(47.1) - 14, 80, 28, "#e8e8e8", "#999", 4)
    rect(X(40) + 4, Y(47.1) - 9, 30, 18, "#555", rx=3)
    text(X(40), Y(45.2), "3V3_O", 13, "bold", "middle", "#fff")
    text(X(40) - 48, Y(47.1) + 5, "OFF", 13, "bold", "end", "#fff")
    text(X(40) + 48, Y(47.1) + 5, "ON", 13, "bold", "start", "#fff")
    rect(X(48.9) - 11, Y(47.6) - 6, 22, 12, "#ff6b6b", rx=2)

    # USB-C (왼쪽)
    rect(X(-0.8), Y(25) - 56, 100, 112, "#d5d7db", "#777", 11)
    text(BX - 26, Y(25) - 10, "USB-C", 17, "bold", "end")
    text(BX - 26, Y(25) + 11, "5V 입력", 13, "normal", "end", "#555")
    text(BX - 26, Y(25) + 30, "USB 2.0 High-Speed", 13, "normal", "end", "#555")
    text(BX - 26, Y(37.5) - 5, "DFU 를 누른 채 RST", 13, "normal", "end", "#555")
    text(BX - 26, Y(37.5) + 14, "→ 다운로드 모드", 13, "normal", "end", "#555")

    # 위쪽: H5(1번이 왼쪽), CN2(1번이 오른쪽)
    rect(X(26.3), Y(0.8), 18.0 * S, 2.76 * S, "#1d1d1d", rx=2)
    for i, s in enumerate(H5):
        x = X(27.69 + 2.54 * i)
        pin(x, Y(2.16))
        path([(x, Y(2.16) - 5), (x, BY - 20)])
        vtag(x, BY - 96, str(i + 1), s, KIND[s])
    circle(X(27.69), Y(4.4), 4.5, "#fff")
    text(X(35.31), BY - 127, "H5 · ESP32 헤더", 16, "bold", "middle")
    text(X(35.31), BY - 109, "2.54 mm 1×7", 12, "normal", "middle", "#666")
    rect(X(48.2), Y(0), 12.1 * S, 4.2 * S, "#e9dc9a", "#8d8146", 3)
    for i, s in enumerate(CN2):
        x, tx = X(57.35 - 1.25 * i), X(54.225) + (2.5 - i) * 25
        pin(x, Y(4.87), 7, 12)
        path([(x, Y(4.87) - 6), (x, BY - 3), (tx, BY - 16), (tx, BY - 20)])
        vtag(tx, BY - 96, str(i + 1), s, KIND[s])
    circle(X(58.7), Y(5.2), 4.5, "#fff")
    text(X(54.225), BY - 127, "CN2 · ESP32", 16, "bold", "middle")
    text(X(54.225), BY - 109, "1.25 mm 6핀", 12, "normal", "middle", "#666")

    # 오른쪽: CN3, CN1 (1번이 아래)
    TX = BX + BW + 62
    for name, title, sub, pins, y1, notes, col, y0, y9 in (
            ("SWD", "CN3 · SWD", "1.25 mm 6핀", CN3, 17.35, {"3V3": "3V3_O 스위치", "SWDIO": "= TMS", "SWCLK": "= TCK"}, "#e9dc9a", 8.2, 20.2),
            ("JTAG", "CN1 · JTAG", "1.25 mm 10핀", CN1, 39.02, {"3V3": "3V3_O 스위치", "TDO": "SWO", "TCK": "SWCLK", "TMS": "SWDIO"}, "#8d8a80", 24.9, 41.9)):
        n = len(pins)
        mid = Y(y1 - 1.25 * (n - 1) / 2)
        rect(X(65.9), Y(y0), 4.1 * S, (y9 - y0) * S, col, "#555", 3)
        for i, s in enumerate(pins):
            y, ty = Y(y1 - 1.25 * i), mid + ((n - 1) / 2 - i) * 23.5
            pin(X(65.0), y, 14, 7)
            path([(X(65.0) + 7, y), (BX + BW + 6, y), (TX - 14, ty), (TX, ty)])
            tag(TX, ty, str(i + 1), s, KIND.get(s, "jtag"), notes.get(s, ""))
        circle(X(63.6), Y(y1), 4.5, "#fff")
        top = mid - (n - 1) / 2 * 23.5 - 23
        text(TX, top, title, 16, "bold")
        text(TX + 102, top, sub, 12, fill="#666")
        text(X(61.6), Y(y0) + 6 if name == "SWD" else mid - 118, name, 16, "bold", "middle", "#fff")

    # 아래쪽: H6 (1번이 오른쪽)
    text(X(16.1), Y(44.7), "MCU JTAG", 14, "bold", "middle", "#fff")
    for i, s in enumerate(H6):
        x = X(23.72 - 2.54 * i)
        if i:
            circle(x, Y(47.4), 9.5, "#d9b54a", "#7a5d10")
        else:
            rect(x - 9.5, Y(47.4) - 9.5, 19, 19, "#d9b54a", "#7a5d10")
        circle(x, Y(47.4), 5, "#fff")
        path([(x, Y(47.4) + 10), (x, BY + BH + 20)])
        vtag(x, BY + BH + 20, str(i + 1), s, KIND.get(s, "mcu"), up=False)
    text(X(16.1), BY + BH + 118, "H6 · MCU JTAG (이 보드의 MCU 용)", 16, "bold", "middle")
    text(X(16.1), BY + BH + 136, "2.54 mm 1×7 패드, 부품 없음", 12, "normal", "middle", "#666")
    text(X(40), BY + BH + 38, "3V3_O 를 ON 으로 두면 H5 · CN1 · CN3 의 3V3 핀으로 타깃에 3.3 V 를 공급합니다.", 14, fill="#333")
    text(X(40), BY + BH + 60, "타깃에 자체 전원이 있으면 OFF 로 둡니다.", 14, fill="#333")

    # 범례
    x, y = 40, H - 60
    for k, s, w in (("pwr", "전원 (5V · 3V3)", 120), ("gnd", "GND", 50), ("jtag", "JTAG · SWD", 95), ("uart", "타깃 UART (모든 커넥터 공통)", 205),
                    ("esp", "ESP32 자동 다운로드", 148), ("mcu", "이 보드의 MCU 디버그", 150)):
        rect(x, y - 13, 16, 16, C[k], rx=3)
        text(x + 22, y, s, 13)
        x += w + 40
    circle(48, y + 24, 4.5, "#fff", EDGE)
    text(62, y + 29, "1번 핀", 13, fill="#333")
    text(130, y + 29, "신호는 모두 3.3 V 전용이다. CN1 과 CN3 은 신호를 함께 쓰므로 한 번에 하나만 연결한다.", 13, fill="#333")
    save("pinout.svg")


# ------------------------------------------------------------------ 블록도
def block():
    W, H = 1400, 960
    begin(W, H, "BARAM-HPM-JTAG R1.0 블록도")
    cols = {"g": "#666", "j": C["jtag"], "u": C["uart"], "e": C["esp"]}
    add("<defs>" + "".join(
        f'<marker id="{k}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
        f'<path d="M0 0L10 5L0 10z" fill="{v}"/></marker>' for k, v in cols.items()) + "</defs>")
    text(40, 50, "BARAM-HPM-JTAG R1.0 — Block Diagram", 26, "bold")

    def box(x, y, w, h, t, sub="", col="#2f6fd6", bg="#f5f8fe"):
        rect(x, y, w, h, bg, col, 8, 1.8)
        cy = y + h / 2
        text(x + w / 2, cy + (5 if not sub else -4), t, 15, "bold", "middle")
        if sub:
            text(x + w / 2, cy + 16, sub, 12.5, "normal", "middle", "#555")

    def wire(pts, both=True, k="g", end=True):
        path(pts, cols[k], 1.8, (f' marker-start="url(#{k})"' if both else "") + (f' marker-end="url(#{k})"' if end else ""))

    MX, MW, MY, MH = 500, 300, 100, 480
    rect(MX, MY, MW, MH, BOARD, EDGE, 14, 2)
    text(MX + MW / 2, MY + MH - 66, "HPM5301IEG1", 23, "bold", "middle", "#fff")
    text(MX + MW / 2, MY + MH - 42, "RISC-V 360 MHz · 플래시 1 MB · SRAM 288 KB", 13, "normal", "middle", "#dfe8f7")
    text(MX + MW / 2, MY + MH - 22, "USB High-Speed PHY 내장", 13, "normal", "middle", "#dfe8f7")

    J, U, E, G, M = ((C["jtag"], "#f5f8fe"), (C["uart"], "#f3fbf6"), (C["esp"], "#fef8f1"), ("#777", "#f7f7f7"), (C["mcu"], "#f8f5fd"))
    bh = 58
    left = [(("USB-C", "PC 연결"), ("USBLC6-2SC6", "ESD 보호"), "USB0", J, True), (("H6 MCU JTAG", "패드, 다운로드 지그용"), None, "JTAG", M, True),
            (("DFU · RST 버튼", "다운로드 모드 · 리셋"), None, "BOOT1 · RESETN", G, False), (("크리스털", "24 MHz"), None, "XTAL", G, False),
            (("ACT · USR LED", "빨강 · 흰색"), None, "GPIO", G, False)]
    for k, (a, b, port, col, both) in enumerate(left):
        y = MY + 14 + k * 78
        c = y + bh / 2
        box(40, y, 180, bh, *a, *col)
        if b:
            box(262, y, 150, bh, *b, *col)
            wire([(222, c), (260, c)])
            wire([(414, c), (MX - 2, c)])
        elif "LED" in a[0]:
            wire([(MX - 2, c), (222, c)], False)
        else:
            wire([(222, c), (MX - 2, c)], both)
        text(MX + 14, c + 5, port, 13, "bold", "start", "#fff")

    # 오른쪽: 신호 묶음 세 개가 커넥터 네 개로 갈라진다
    CX, CW, step = 1170, 190, 100
    cy = [MY + 14 + bh / 2 + k * step for k in range(4)]
    for c, (t, s) in zip(cy, (("CN1 JTAG", "1.25 mm 10핀"), ("CN3 SWD", "1.25 mm 6핀"), ("H5 ESP32", "2.54 mm 7핀 헤더"), ("CN2 ESP32", "1.25 mm 6핀"))):
        box(CX, c - bh / 2, CW, bh, t, s, "#777", "#f7f7f7")
    BXX, BWW = 860, 170
    for yc, a, port, col, k, b1, lo, hi, dy, both in (
            ((cy[0] + cy[1]) / 2 - 14, ("JTAG · SWD", "33 Ω · ESD"), "SPI1 · SPI2 · GPIO", J, "j", 1066, 0, 1, -14, True),
            ((cy[1] + cy[2]) / 2, ("타깃 UART", "TX 33 Ω · RX 1 kΩ"), "UART2 (ISP: UART0)", U, "u", 1100, 0, 3, 14, True),
            ((cy[2] + cy[3]) / 2 + 14, ("자동 다운로드", "DTR · RTS → Q1 · Q2"), "GPIO", E, "e", 1066, 2, 3, -14, False)):
        box(BXX, yc - bh / 2, BWW, bh, *a, *col)
        wire([(MX + MW + 2, yc), (BXX - 2, yc)], both, k)
        text(MX + MW - 14, yc + 5, port, 13, "bold", "end", "#fff")
        path([(BXX + BWW, yc), (b1, yc)], cols[k], 1.8)
        path([(b1, cy[lo] + dy), (b1, cy[hi] + dy)], cols[k], 1.8)
        for q in range(lo, hi + 1):
            wire([(b1, cy[q] + dy), (CX - 2, cy[q] + dy)], False, k)

    # 전원
    P = (C["pwr"], "#fef5f5")
    PY = 640
    rect(24, PY, W - 48, 290, "#fffdfd", "#e3b5b5", 10)
    text(40, PY + 28, "전원", 16, "bold", fill=P[0])
    y = PY + 124
    for x, w, t, s in ((40, 130, "USB-C", "5 V"), (212, 130, "PTC", "0.5 A"), (384, 150, "LM66100", "역전류 차단"), (576, 110, "5 V", "VBUS")):
        box(x, y, w, 54, t, s, *P)
    for a, b in ((172, 210), (344, 382), (536, 574)):
        wire([(a, y + 27), (b, y + 27)], False)
    path([(686, y + 27), (726, y + 27)], "#666", 1.8)
    path([(726, PY + 65), (726, PY + 243)], "#666", 1.8)
    for yy, chain in ((PY + 38, (("XC6210B332", "3.3 V LDO", 150), ("+3V3", "", 150), ("MCU · 주변 회로", "VDD_SOC 는 MCU 내장 DCDC", 210))),
                      (PY + 124, (("LDL1117S33", "3.3 V LDO", 150), ("3V3_O 스위치", "SW1, 표시 LED", 150), ("커넥터 3V3 핀", "H5 · CN1 · CN3 (타깃 전원)", 210))),
                      (PY + 216, (("커넥터 5V 핀", "H5 · CN2", 150),))):
        x = 768
        wire([(726, yy + 27), (x - 2, yy + 27)], False)
        for k, (t, s, w) in enumerate(chain):
            box(x, yy, w, 54, t, s, *P)
            if k < len(chain) - 1:
                wire([(x + w + 2, yy + 27), (x + w + 40, yy + 27)], False)
            x += w + 42
    save("block.svg")


if __name__ == "__main__":
    pinout()
    block()
