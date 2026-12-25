# 회로도 생성 도구

`../baram-ecat-h6e/tools/easyeda` 를 이 보드에 맞게 고친 것이다. API 동작은 그쪽 README 를 본다.

1. `pages/*.py` 에 좌표로 회로를 적는다. `keep()` 은 원본(`orig_dump.json`)의 블록을 그대로 가져온다.
2. `python3 run.py` : 쇼트, 끊긴 선, 떠 있는 핀을 검사하고 `build/<PAGE>.js`, `build/<PAGE>.dry.js` 를 만든다.
3. EasyEDA MCP 로 `.eprj3` 를 `headless:false`, `half_offline` 으로 열고 `dry.js` 로 바뀔 항목을 본 뒤 `<PAGE>.js` 를 invoke 한다. 달라진 부품·포트·글자만 바꾼다(선은 하나라도 다르면 페이지 전체를 다시 그린다).
4. `nets.js` invoke -> `python3 check_netlist.py`.

- `dump.js` : 회로도와 PCB 상태를 `build/dump.json` 으로 저장(읽기만 한다).
- `jlc.py` : JLCPCB 재고와 가격.
- 문서 UUID: MCU `b29cbb307686cf29`, CONNECTOR `67e7bd42302adb37`, PCB `326da06ae8052838`.

## PCB (`pcb/`, `route/`)

좌표는 mm(왼쪽 위 원점, 아래 +y), 저장 파일은 mil 이다.

1. `pcb/import.js` : 회로도 변경을 가져오고 `build/pcb_parts.json` 저장. 회로도를 다시 그렸으면 이름 없는 넷($1N…)의 번호가 바뀌므로, 가져오기 전 `build/route_board.json` 을 복사해 두고 `route/rename.py <복사본>` 을 돌린다.
2. `python3 pcb/place.py`(겹침 검사, `build/place.png`) -> `python3 pcb/silk.py` -> `build/pcb_dry.js`, `build/pcb_apply.js`. `POS` 에 없는 부품은 옮기지 않는다.
3. `route/export.js` : 보드를 읽어 `build/route_board.json` 저장(읽기만 한다).
4. `route/run.sh 15` : `keep.py`(살릴 원본 배선, `orig_tracks.json`) + `manual.py`(손으로 정한 배선) + `pf.cpp`(나머지, 시드 8개) + `check.py`. `위반 0, 열린 넷 0` 인 `build/rN.json` 을 고른다.
5. `route/stitch.py build/rN.json build/final.json` -> `check.py` -> `mkapply.py build/final.json` -> `build/route_dry.js` 로 확인하고 `route_apply.js`. `userOwn`/`gone` 이 0 이 아니면 사용자가 고친 것이니 먼저 반영한다.
6. `pcb/drc.js` -> `python3 pcb/drc.py`. `pcb/hide.js` 는 부품 번호를 숨긴다.

- `check.py` 의 동박 계산은 EasyEDA 처럼 GND 패드를 십자 살로 잇고 0.2 mm 보다 좁은 목은 끊긴 것으로 본다.
- `manual.py` 의 끝점은 0.1 mm 격자(y 는 .05 어긋남) 위에 두어야 배선기가 이어 붙일 수 있다.

스크립트는 PCB 탭을 스스로 앞으로 가져온다(3D 보기가 앞에 있으면 API 가 동작하지 않는다). 끝나면 사용자가 보던 탭으로 돌려놓는다.

- `pcb/parts.js` : 부품·패드 좌표를 읽기만 한다. 사용자가 배치를 바꾼 뒤에 쓴다.
- `pcb/refs.py` -> `build/refs.js` : 부품 번호를 읽히는 자리로 옮기고 숨긴다. `build/silk_bb.json`(위층 실크 글자 영역)이 최신이어야 한다.

### 배선 모양

- `route/style.sh <초>` : 조건(비아 값, 대각선 값) 8개를 동시에 배선하고 `align.py` 로 다듬어 `build/s1..8.json` 을 만든다. `위반 0, 열린 넷 0` 가운데 비아와 긴 대각선이 적은 것을 고른다. 그다음은 `stitch.py` -> `check.py` -> `tidy_check.py` -> `mkapply.py`.
- `route/align.py` : 패드 옆 비아를 패드 중심선에 맞추고, 비스듬한 선을 0/45/90도로 바꾸고, 꼬리를 자르고, 긴 대각선을 ㄱ자로 바꾼다. USB 쌍, 원본에서 온 배선, 0.55 mm 보다 굵은 전원선은 건드리지 않는다.
- `route/tidy_check.py` : 모양 검사(비스듬한 선, 꼬리, 끝이 막힌 비아, 중심에서 벗어난 접촉). DRC 는 이런 것을 잡지 못하므로 적용하기 전에 꼭 본다.

### 생산 파일

`pcb/production.js` (원본을 `build/prod/` 에 저장) -> `python3 pcb/production.py build/prod` -> `hardware/production/`. 비아 구멍이 두 번 들어가는 문제를 고치고, 홀과 H6 을 좌표에서 뺀다.

### 형식 검사

`format.validate` 는 이 프로젝트에서 오류를 보고한다. 원본 라이브러리의 필수 필드 누락(`SCHEMA_REQUIRED`)과, 원본에서 온 부품의 풋프린트 참조 표기(`REF_DANGLING`) 때문이다. 추가한 부품에는 끊긴 참조가 없다.
