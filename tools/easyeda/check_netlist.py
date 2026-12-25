"""EasyEDA 넷리스트(build/easyeda.net) <-> 설계(build/netlist.json) <-> 원본 커넥터 <-> HSLink Pro 핀 배치 대조"""
import re,json
from sch import OUT
t=open(OUT+'/easyeda.net',encoding='utf-8-sig').read().replace('\r','')
E={}
for m in re.finditer(r'^\(\n(.*?)\n\)',t,re.S|re.M):
    L=m[1].split('\n'); E[L[0].strip()]={re.match(r'(\S+?)-(\S+)',x)[0].replace('-','.',1) for x in L[1:] if x.strip()}
D={k:set(v) for k,v in json.load(open(OUT+'/netlist.json')).items()}
D={k:v for k,v in D.items() if len(v)>1 or not k.startswith('$')}; E={k:v for k,v in E.items() if len(v)>1 or not k.startswith('$')}
bad=0
sd={frozenset(v):k for k,v in D.items()}; se={frozenset(v):k for k,v in E.items()}
for s,k in sd.items():
    if s not in se: bad+=1; print('설계에만',k,sorted(s-E.get(k,set())),'<>',sorted(E.get(k,set())-s))
    elif not k.startswith('$') and se[s]!=k: bad+=1; print('이름 다름',k,se[s])
for s,k in se.items():
    if s not in sd and k not in D: bad+=1; print('EasyEDA 에만',k,sorted(s))
print('넷',len(D),len(E),'설계<>EasyEDA 불일치',bad)
pin={p:k for k,v in E.items() for p in v}; bad=0
# 1) 원본 보드의 커넥터·스위치·ESD 핀이 같은 넷인지 (바꾼 것: CN3.2 SWDIO)
O={}
for c in json.load(open(OUT+'/../orig_dump.json'))['pcb']['comps']:
    for p in c['pads']:
        if p[3]: O[c['ref']+'.'+str(p[0])]=p[3]
n=0
for p,k in sorted(O.items()):
    r=p.split('.')[0]
    if r not in('CN1','CN2','CN3','H5','USB1','SW1','SW2','SW3','D1','D2','D3','D4','U4','U5','U6'): continue
    want={'CN3.2':'JTAG_TMS','U4.2':'VBUS_F','D1.5':'VBUS_F'}.get(p,k); n+=1; got=pin.get(p)
    if got!=want and not(want.startswith('$') and got and got.startswith('$')): bad+=1; print('원본과 다름',p,want,got)
print('원본 커넥터·전원 핀',n,'불일치',bad)
# 2) MCU 핀 (HSLink Pro v1.3.1, 데이터시트 QFN48 핀 번호)
W=dict(P_SWDO=39,P_SWDI=40,JTAG_=None); bad=0
W={39:'P_SWDO',40:'P_SWDI',41:'SPI_SCK',24:'SPI_SCK',42:'SPI_CS',25:'SPI_CS',23:'P_TDO',18:'P_TDO',22:'P_TDI',21:'P_TRST',2:'P_TX',3:'P_RX',11:'P_RX',12:'ISP_TX',48:'M_TDI',47:'M_TCK',19:'UART_DTR',20:'UART_RTS',
   7:'BOOT1',8:'BOOT0',43:'USB_DM',44:'USB_DP',27:'VREF_ADC',26:'VREF_ADC',37:'LED_ACT',4:'LED_USR',1:'M_TDO',46:'M_TMS',13:'RSTN',35:'XTALI',36:'XTALO',17:'VDD_PMCCAP',10:'VDD_OTPCAP',
   **{i:'VDD_SOC' for i in(5,9,28,33,45)},**{i:'+3V3' for i in(6,34,29,16,31,32)},30:'GND',49:'GND'}
for a,b in W.items():
    if pin.get(f'U1.{a}')!=b: bad+=1; print('MCU 핀',a,b,pin.get(f'U1.{a}'))
print('MCU 핀',len(W),'+ NC 14 38 + 15(DCDC_LP), 불일치',bad)
# 3) 넷 전체의 연결 (새 회로와 ESP32 자동 리셋)
bad=0
for k,v in {'VBUS_F':'U4.2 D1.5 U2.1 C28.1','VBUS':'U2.6 U2.3 C16.2 C18.2 U5.1 U5.3 U6.3 CN2.1 H5.1 D4.4','UART_DTR':'U1.19 R11.2 Q2.2 R26.2','UART_RTS':'U1.20 R15.2 Q1.2 R27.2','M_TCK':'U1.47 H6.4','M_TDI':'U1.48 H6.3','P_TX':'U1.2 R24.1','P_RX':'U1.3 U1.11 R25.1','ISP_TX':'U1.12 R2.1',
  'T_UART_RX':'R24.2 R2.2 CN1.7 CN2.4 CN3.5 H5.5 D2.3','T_UART_TX':'R25.2 CN1.8 CN2.3 CN3.6 H5.4 D2.4','JTAG_TMS':'R5.2 R9.2 CN1.5 CN3.2 D3.6','JTAG_TCK':'R3.2 CN1.4 CN3.3 D3.4','JTAG_TDO':'R14.2 CN1.2 D3.1',
  'BOOT1':'U1.7 SW4.4 R7.1','M_TDO':'U1.1 H6.2','M_TMS':'U1.46 H6.5','RSTN':'U1.13 R1.2 C22.1 SW5.2 R28.2','M_RST':'H6.6 R28.1','LED_ACT':'U1.37 R12.2 R8.2','LED_USR':'U1.4 R13.2 R10.2'}.items():
    if E.get(k)!=set(v.split()): bad+=1; print('연결 다름',k,sorted(E.get(k,set())^set(v.split())))
one=[k for k,v in E.items() if len(v)==1]; bad+=len(one)
print('신호 연결 불일치',bad,'핀이 하나뿐인 넷',one, '원본 FTDI 이름이 남은 넷',[k for k in E if k.startswith('FT_')])
