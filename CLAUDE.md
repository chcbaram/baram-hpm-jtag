# BARAM-HPM-JTAG

BARAM-FTDI-JTAG(JTAG-LIGHT R1.1)의 보드 외형과 커넥터를 그대로 두고 FT2232HL 을 HPM5301IEG1 로 바꾼 디버그 프로브. EasyEDA Pro 로 회로도와 PCB 를 만든다.

- **이어서 작업할 때는 먼저 `docs/STATUS.md` 를 읽는다.** 진행 상태와 남은 일이 있다.
- 결정과 이유: `docs/changes.md`
- 회로도·PCB 생성 도구: `tools/easyeda/README.md`
- 작업 단계가 끝날 때마다 `docs/STATUS.md` 를 갱신한다.

## 신호 이름

- **`T_` 가 붙은 신호는 타깃 기준이다.** `T_UART_TX` = 타깃의 TX = MCU 입력(PA09), `T_UART_RX` = 타깃의 RX = MCU 출력(PA08).
- `P_` = MCU 핀 쪽(직렬 저항 앞), `M_` = MCU 자신의 JTAG, `JTAG_` = 커넥터 쪽.

## 유지할 것

- 보드 외곽 70 x 50 mm(R2), 홀, 커넥터·스위치·LED 의 위치와 실크는 원본과 같게 둔다.
- 원본 저장소 `../baram-ftdi-jtag` 와 온라인 프로젝트, `../baram-ecat-h6e` 는 읽기 전용이다.
- `hardware/reference/BARAM-FTDI-JTAG.epro2` 는 원본 내보내기 파일이다. 고치지 않는다.

## 도면 규칙 (사용자 스타일, baram-ecat-h6e 와 같음)

- 블록은 격자에 맞추고 여백을 고르게, 같은 회로는 같은 모양으로 그린다. 한 블록 안의 GND 심볼은 같은 높이.
- 전원 심볼은 위, GND 는 아래. 전원 심볼은 레일 끝 부품 바로 위. IC 핀에서 짧은 선을 빼 오각형 넷 포트를 붙인다.
- 안 쓰는 핀은 NC(X) 표시.
- 실크: 부품 번호는 숨기고 기능 이름, 1번 핀·극성 표시, 보드 이름/리비전, 로고만 남긴다.
- **수정은 바뀐 부분만 한다.** 사용자가 옮기거나 고친 것을 덮어쓰지 않는다. 잠근(Lock) 부품은 옮기지 않는다.
- 치수는 mm 로 말한다. 부품을 너무 붙이지 않는다. 배치는 라우팅이 쉬운 쪽을 우선한다.

## 부품

- JLCPCB 재고를 확인한다(`tools/easyeda/jlc.py`). 같은 사양이면 Basic 부품, 최대한 저렴하게.

## 주의

- 커밋/푸시는 요청이 있을 때만. 커밋 메시지와 PR 에 Claude 서명을 넣지 않는다.
- EasyEDA 는 창을 띄워(`headless:false`) half_offline 로 연다.
