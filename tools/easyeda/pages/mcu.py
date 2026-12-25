from sch import *
pg=Page('MCU','b29cbb307686cf29')
# ---- 원본 그대로: USB·전원·홀(아래쪽), ESP32 자동 리셋(Q1/Q2)
pg.keep('MCU',lambda x,y: y<=345 or (870<=x<=1060 and 440<=y<=565),rename={'FT_DTR':'UART_DTR','FT_RTS':'UART_RTS'})
i=pg.f.index(('Power','VBUS',600,340,0)); pg.f[i]=('Power','VBUS_F',600,340,0)   # PTC 뒤, 역전류 차단 앞
# ---- 5 V 역전류 차단 (BARAM-ECAT-H6E 와 같은 회로). 타깃이 자기 전원을 가질 때 PC 로 흐르지 않게
x,y=95,650; pg.pwr('VBUS_F',x,y+20); pg.wire((x,y+20),(x,y)); d=pg.comp('C2869734','U2',x+120,y-10)
c=pg.comp('C52923','C28',x,y-20,270); pg.wire((x,y),c('1')); pg.wire(c('2'),(x,y-70)); pg.gnd(x,y-70); pg.wire((x,y),d('VIN'))
o=(x+200,y); pg.wire(d('VOUT'),o); pg.wire(o,(x+200,y+20)); pg.pwr('VBUS',x+200,y+20)
pg.wire(d('CE#'),(x+60,y-20),(x+60,y-50),(x+200,y-50),o); pg.wire(d('GND'),(x+40,y-10),(x+40,y-70)); pg.gnd(x+40,y-70); pg.nc(d,'ST','NC')
# ---- MCU  HPM5301IEG1 (핀 이름은 HSLink Pro v1.3.1 과 같은 배치)
cx,cy=930,855; u=pg.comp('C49451864','U1',cx,cy); P=lambda n:u(str(n))
for n,net in {20:'UART_RTS',27:'VREF_ADC',26:'VREF_ADC',25:'SPI_CS',24:'SPI_SCK',23:'P_TDO',22:'P_TDI',21:'P_TRST',12:'ISP_TX',11:'P_RX',8:'BOOT0',7:'BOOT1',
              1:'M_TDO',48:'M_TDI',47:'M_TCK',46:'M_TMS',2:'P_TX',3:'P_RX',4:'LED_USR',44:'USB_DP',43:'USB_DM',42:'SPI_CS',41:'SPI_SCK',40:'P_SWDI',39:'P_SWDO',37:'LED_ACT'}.items(): pg.stub(P(n),net,'R')
for n,net in {19:'UART_DTR',18:'P_TDO',35:'XTALI',36:'XTALO',13:'RSTN'}.items(): pg.stub(P(n),net,'L')
pg.nc(u,'PA30','WAKEUP')
def caps(items,xs,y,gy):
    """공통 레일(y)에 커패시터를 걸고 아래도 공통 GND 레일(gy)로 묶는다"""
    pg.rail(y,xs); pg.rail(gy,xs)
    for (ref,v),x in zip(items,xs):
        c=pg.comp(v,ref,x,y-20,270); pg.wire(c('2'),(x,gy))
# 3.3 V: VANA VPMC VREFH, VREFL 은 GND 레일로
b=830; xs=[490+50*i for i in range(7)]; y=930
for n in (32,16,31): pg.wire(P(n),(b,P(n)[1]))
pg.wire((b,930),(b,920)); pg.wire((b,920),(b,890))
caps([('C4',C10U)]+[(r,C100N) for r in('C3','C5','C8','C9','C10','C11')],xs,y,880)
pg.wire((xs[-1],y),(b,y)); pg.pwr('+3V3',xs[0],y+20); pg.wire((xs[0],y),(xs[0],y+20)); pg.wire((xs[-1],880),P(30)); pg.wire((xs[0],880),(xs[0],870)); pg.gnd(xs[0],870)
# VIO
for n in (6,34,29): pg.wire(P(n),(b,P(n)[1]))
pg.wire((b,810),(b,800)); pg.wire((b,800),(b,790)); pg.wire((b,810),(690,810)); pg.wire((690,810),(690,830)); pg.pwr('+3V3',690,830)
# DCDC -> VDD_SOC
l=pg.comp('C167874','L1',720,760,180); pg.wire(P(15),l('1')); xs=[360+50*i for i in range(7)]; pg.wire(l('2'),(xs[-1],760))
caps([(r,C100N) for r in('C12','C13','C14','C15','C21')]+[('C26',C22U),('C27',C22U)],xs,760,710)
pg.wire((xs[0],760),(xs[0],780)); pg.pwr('VDD_SOC',xs[0],780); pg.wire((xs[0],710),(xs[0],700)); pg.gnd(xs[0],700)
v=[P(n) for n in(5,9,28,33,45)]
for q in v: pg.wire(q,(q[0],1070))
pg.rail(1070,[q[0] for q in v]); pg.wire((940,1070),(940,1090)); pg.pwr('VDD_SOC',940,1090)
for n,y,net in((10,1080,'VDD_OTPCAP'),(17,1100,'VDD_PMCCAP')): x=P(n)[0]; pg.wire(P(n),(x,y),(860,y)); pg.port(net,860,y,'L')
pg.wire(P(49),(cx,640)); pg.gnd(cx,640)
# ---- 크리스털 (CL 10 pF + 12 pF x2, BARAM-ECAT-H6E 와 같음)
x,y=190,1060; q=pg.comp('C70583','X1',x,y,90); t,bt=y+50,y-50; gx=x-100
c1=pg.comp(C12P,'C1',x-60,t); c2=pg.comp(C12P,'C2',x-60,bt)
pg.wire(q('OSC2'),(x-10,t)); pg.wire(c1('2'),(x-10,t)); pg.wire((x-10,t),(x+90,t)); pg.port('XTALO',x+90,t,'R')
pg.wire(q('OSC1'),(x+10,bt)); pg.wire(c2('2'),(x+10,bt)); pg.wire((x+10,bt),(x+90,bt)); pg.port('XTALI',x+90,bt,'R')
pg.wire(q('2'),(x+10,t+20),(gx,t+20),(gx,t)); pg.wire(c1('1'),(gx,t)); pg.wire((gx,t),(gx,bt)); pg.wire(c2('1'),(gx,bt))
pg.wire(q('4'),(x-10,bt-20),(gx,bt-20)); pg.wire((gx,bt),(gx,bt-20)); pg.wire((gx,bt-20),(gx,bt-40)); pg.gnd(gx,bt-40)
# ---- 리셋
nx,y=190,850; r=pg.comp(R10K,'R1',nx,y+30,270); pg.pwr('+3V3',nx,y+60); pg.wire((nx,y+60),r('1')); pg.wire(r('2'),(nx,y))
c=pg.comp(C100N,'C22',nx,y-30,270); pg.wire((nx,y),c('1')); pg.wire(c('2'),(nx,y-70)); pg.gnd(nx,y-70); pg.stub((nx,y),'RSTN','R',60)
sw=pg.comp('C139797','SW5',nx-80,y-5); pg.wire(sw('2'),(nx,y)); pg.wire(sw('4'),(nx-40,y-20),(nx-40,y-70)); pg.gnd(nx-40,y-70); pg.nc(sw,1,3)      # MCU 리셋 버튼
# ---- 부트: SW4 를 누른 채 전원을 넣으면 ROM ISP(UART0), 동작 중에는 펌웨어 업데이트 버튼
def pd(ref,x,y,net,l):
    r=pg.comp(R10K,ref,x,y-30,270); pg.wire((x,y),r('1')); pg.wire(r('2'),(x,y-70)); pg.gnd(x,y-70); pg.stub((x,y),net,'R',l)
nx,y=460,1080; sw=pg.comp('C139797','SW4',nx-80,y+15); pg.wire(sw('2'),(nx,y+20),(nx,y+45)); pg.pwr('+3V3',nx,y+45); pg.nc(sw,1,3)
pg.wire(sw('4'),(nx,y)); pd('R7',nx,y,'BOOT1',40); pd('R6',610,y,'BOOT0',40)
# ---- LED: 리셋 직후 IO 가 상태 유지라 10k 로 내려 둔다
for x,rs,led,lc,rl,rd,net in((95,'C25879','LED1','C2286','R12','R8','LED_ACT'),(300,'C25890','LED2','C2290','R13','R10','LED_USR')):
    o=5 if lc=='C2290' else 0; GEO[lc]=[('2','K',-20,-o),('1','A',20,-o)]; GEO[rs]=GEO[R10K]   # C2290 심볼은 핀이 원점에서 5 어긋나 있다
    r=pg.comp(rs,rl,x,485,90); d=pg.comp(lc,led,x-o,440,90); pg.wire(d('A'),r('1')); pg.wire(d('K'),(x,415)); pg.gnd(x,415)
    pg.wire(r('2'),(x,525)); pg.wire((x,525),(x+50,525)); r=pg.comp(R10K,rd,x+50,485,90); pg.wire(r('2'),(x+50,525)); pg.wire(r('1'),(x+50,415)); pg.gnd(x+50,415); pg.stub((x+50,525),net,'R')
# ---- 내부 레귤레이터 출력
for k,x,big,sm in(('VDD_PMCCAP',540,'C6','C23'),('VDD_OTPCAP',690,'C7','C24')):
    pg.pwr(k,x,525); pg.wire((x,525),(x,505)); caps([(big,C4U7),(sm,C100N)],[x,x+50],505,435); pg.wire((x,435),(x,415)); pg.gnd(x,415)
# ---- 디버그 신호: 직렬 33 옴
L,R=1250,1350
def ser(ref,v,y,a,b):
    r=pg.comp(v,ref,(L+R)//2,y); pg.wire((L,y),r('1')); pg.port(a,L,y,'L'); pg.wire(r('2'),(R,y))
    if b: pg.port(b,R,y,'R')
for i,(ref,a,b) in enumerate((('R3','SPI_SCK','JTAG_TCK'),('R4','P_TDI','JTAG_TDI'),('R14','P_TDO','JTAG_TDO'),('R21','P_TRST','JTAG_TRST'),('R5','P_SWDO','JTAG_TMS'),('R9','P_SWDI',None))): ser(ref,R33,1110-30*i,a,b)
pg.wire((R,960),(R,990))
# UART. T_UART_TX/RX 는 타깃 기준 이름이다: MCU TX -> T_UART_RX, MCU RX <- T_UART_TX. RX 의 1k 는 5 V 타깃 보호
ser('R24',R33,910,'P_TX','T_UART_RX'); ser('R25',R1K,880,'P_RX','T_UART_TX')
# 첫 다운로드(ROM UART0 TXD). 1k 이므로 PA08(UART2) 과 부딪히지 않는다
ser('R2',R1K,850,'ISP_TX','T_UART_RX')
# ---- 타깃 전압 측정
x,y=1530,1040; r=pg.comp(R100K,'R22',x,y+40,270); pg.pwr('+3V3_OUT',x,y+80); pg.wire((x,y+80),r('1')); pg.wire(r('2'),(x,y))
r=pg.comp(R100K,'R23',x,y-40,270); pg.wire((x,y),r('1')); pg.wire(r('2'),(x,y-80)); pg.gnd(x,y-80); pg.wire((x,y),(x+50,y))
c=pg.comp(C100N,'C25',x+50,y-40,270); pg.wire((x+50,y),c('1')); pg.wire(c('2'),(x+50,y-80)); pg.gnd(x+50,y-80); pg.stub((x,y),'VREF_ADC','L')
# ---- MCU 자체 JTAG 패드 (부품 없음)
h=pg.comp('C32713273','H6',1400,710); h.nobom=True; a=h('1')[0]
pg.wire(h('1'),(a-40,h('1')[1]),(a-40,h('1')[1]+30)); pg.pwr('+3V3',a-40,h('1')[1]+30)
for n,net,s in((2,'M_TDO','TDO'),(3,'M_TDI','TDI'),(4,'M_TCK','TCK'),(5,'M_TMS','TMS'),(6,'M_RST','RST')): pg.stub(h(n),net,'L',60); pg.text(1425,h(n)[1],s,8)
ser('R28',R1K,590,'M_RST','RSTN')      # 지그의 프로브가 High 로 잡고 있을 때 SW5 를 눌러도 단락되지 않게
pg.wire(h('7'),(a-40,h('7')[1]),(a-40,h('7')[1]-30)); pg.gnd(a-40,h('7')[1]-30)
pg.text(1240,820,'UART0 ISP: first download via T_TX/T_RX',10); pg.text(1425,755,'MCU JTAG pads (not mounted)',10)
# ---- DTR/RTS: PY00, PB15 (PA05/PA06 은 MCU JTAG 전용). 펌웨어가 돌기 전에도 ESP32 가 리셋되지 않게 둘 다 올려 둔다
for x,ref,net in((1180,'R26','UART_DTR'),(1320,'R27','UART_RTS')):
    r=pg.comp(R10K,ref,x,500,270); pg.pwr('+3V3',x,540); pg.wire((x,540),r('1')); pg.wire(r('2'),(x,460)); pg.stub((x,460),net,'R')
