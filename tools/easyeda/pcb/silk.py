"""place.json + 실크 -> build/pcb_apply.js, build/pcb_dry.js"""
import json,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from place import POS,B
k=1/.0254; q=lambda x,y:[round(x*k,3),round(-y*k,3)]
MOVE=[[r,*q(x,y),a] for r,(x,y,a) in POS.items()]
J=json.load(open(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/orig_dump.json'))['pcb']['prim']['String']
old={s['Text']:s for s in J}; f=lambda t:[t,old[t]['X'],old[t]['Y']]
NAMES='3V3 TDO TDI TCK TMS RST GND'.split(); w1=next(x for x in J if x['Text']=='EN' and x['FontSize']<45)      # H5 핀 글자와 같은 크기·굵기·방향
DEL=[]; ADD=[]
for i,t in enumerate(NAMES): ADD.append([t,*q(23.72-2.54*i-.53,43.1),3,w1['FontSize'],w1['LineWidth'],3,270])
# 보드 이름, R1.0, MCU JTAG, OFF, DFU, RST 글자는 사용자가 배치했다. 여기서 지우거나 만들지 않는다
if __name__=='__main__':
    t=open(os.path.dirname(os.path.abspath(__file__))+'/apply.tpl.js').read()
    for fn,d in(('pcb_apply.js','false'),('pcb_dry.js','true')): open(B+fn,'w').write(t.replace('/*MOVE*/',json.dumps(MOVE)).replace('/*DEL*/',json.dumps(DEL,ensure_ascii=False)).replace('/*ADD*/',json.dumps(ADD,ensure_ascii=False)).replace('/*DRY*/false',d))
    print(len(MOVE),DEL,ADD[:4])
