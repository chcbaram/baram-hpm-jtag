"""배치. 좌표 mm, 왼쪽 위 원점, 아래가 +y. 여기 없는 부품은 원본 위치 그대로 둔다. python3 pcb/place.py -> build/place.json, build/place.png"""
import json,math,os,sys
B=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/build/'; m=.0254
CX,CY=34.0,24.75
POS={'U1':(CX,CY,90),
 # 위쪽 핀: VIO_B00, VDD_SOC, VANA/VREFH, VIO_B01, VDD_SOC, VREF_ADC
 'C8':(31.9,19.6,90),'C12':(33.1,19.6,90),'C3':(34.3,19.6,90),'C5':(34.3,17.3,90),'C9':(35.5,19.6,90),'C13':(36.7,19.6,90),'C25':(37.9,19.6,90),
 'R22':(38.6,16.2,180),'R23':(38.6,17.5,0),
 'X1':(28.5,18.8,180),'R28':(9.6,41.8,180),'D2':(59.055,30.6,0),'D3':(59.055,36.2,0),'C1':(24.7,19.6,0),'C2':(29.18,15.75,0),
 # 왼쪽 핀: TMS 직렬, VDD_SOC
 'R5':(28.2,22.5,180),'R9':(28.2,23.7,180),'C21':(28.6,26.6,180),
 # 아래쪽 핀: VDD_SOC, VIO, VDD_SOC, OTPCAP, 부트
 'C14':(32.6,30.6,270),'C10':(33.8,30.6,270),'C15':(36.0,30.6,270),'C24':(37.15,30.6,270),'C7':(38.3,30.6,270),
 'R7':(30.2,31.7,180),'R6':(30.2,33.0,180),'R1':(37.6,33.0,180),'C22':(37.6,34.2,0),
 # 오른쪽 핀: PMCCAP, VPMC, DCDC
 'C23':(39.4,24.9,0),'C6':(41.6,24.9,0),'C11':(39.4,26.4,0),'C4':(42.2,26.5,0),'L1':(42.0,30.6,0),'C26':(46.9,29.7,0),'C27':(46.9,31.8,0),
 # 직렬 저항
 'R3':(45.2,20.4,0),'R14':(45.2,21.6,0),'R4':(45.2,22.8,0),'R21':(45.2,24.0,0),'R24':(33.0,33.4,270),'R25':(35.4,33.4,270),'R2':(34.2,33.4,270),
 'R26':(42.93,18.45,180),'R27':(46.61,18.6,180),
 'R10':(15.57,11.45,0),'R8':(15.57,15.27,0),
 'U2':(17.6,35.7,-90),'C28':(15.3,35.4,270),
 # DFU/RST 버튼(SW4, SW5)은 사용자가 직접 배치한다. 여기에 넣지 않는다
 # MCU 다운로드용 JTAG: 집게(포고핀 클램프)로 물리도록 아래쪽 가장자리. GND 가 홀(H3) 쪽.
 # 홀 랜드와 상자 사이 2.1 mm. 자리를 내려고 LDO 묶음(U6,C18,C19)을 오른쪽으로 2 mm 옮겼다
 'H6':(16.1,47.4,180),'U6':(31.08,45.47,180),'C19':(25.97,43.69,-90),'C18':(25.97,47.24,90)}
def parts():
    P=json.load(open(B+'pcb_parts.json')); out=[]
    for c in P:
        r=c['ref']; x,y,a=c['x']*m,-c['y']*m,c['rot']; X,Y,A=POS.get(r,(x,y,a)); d=math.radians(A-a); ca,sa=round(math.cos(d),9),round(math.sin(d),9)
        f=lambda u,v:(X+(u-x)*ca+(v-y)*sa,Y-(u-x)*sa+(v-y)*ca)      # 화면 y 가 아래라 부호가 반대
        pads=[]
        for p in c['pads']:
            u,v=f(p['x']*m,-p['y']*m); w,h=p['pad'][1]*m,p['pad'][2]*m if len(p['pad'])>2 else p['pad'][1]*m; t=round((p['r'] or 0)+A-a)%180
            if p['pad'][0]=='ELLIPSE' and p['pad'][1]<5: w=h
            if t==90: w,h=h,w
            pads.append(dict(n=p['n'],net=p['net'],x=u,y=v,w=w,h=h,layer=p['layer'],round=p['pad'][0] in('ELLIPSE','OVAL')))
        b=c['bb']; q=[f(b[i]*m,-b[j]*m) for i in('minX','maxX') for j in('minY','maxY')]
        out.append(dict(ref=r,x=X,y=Y,rot=A,bb=[min(p[0] for p in q),min(p[1] for p in q),max(p[0] for p in q),max(p[1] for p in q)],pads=pads,moved=r in POS))
    return out
if __name__=='__main__':
    P=parts(); bad=0
    for i,a in enumerate(P):
        A=a['bb']
        if not(-.05<=A[0] and A[2]<=70.1 and -.1<=A[1] and A[3]<=50) and a['moved']: bad+=1; print('외곽',a['ref'],A)
        for b in P[i+1:]:
            C=b['bb']; ox=min(A[2],C[2])-max(A[0],C[0]); oy=min(A[3],C[3])-max(A[1],C[1])
            if ox>.02 and oy>.02 and (a['moved'] or b['moved']): bad+=1; print('겹침',a['ref'],b['ref'],round(ox,2),round(oy,2))
    json.dump(P,open(B+'place.json','w'))
    from PIL import Image,ImageDraw,ImageFont
    k=34; x0,y0,x1,y1=(0,0,70,50); im=Image.new('RGB',((x1-x0)*k,(y1-y0)*k),'black'); d=ImageDraw.Draw(im); F=ImageFont.load_default(16); t=lambda x,y:((x-x0)*k,(y-y0)*k)
    nets={}
    for c in P:
        d.rectangle([*t(*c['bb'][:2]),*t(*c['bb'][2:])],outline=(200,200,0) if c['moved'] else (90,90,90))
        for p in c['pads']:
            (d.ellipse if p['round'] else d.rectangle)([*t(p['x']-p['w']/2,p['y']-p['h']/2),*t(p['x']+p['w']/2,p['y']+p['h']/2)],fill=(200,40,40) if p['layer']==1 else (130,130,130))
            if p['net'] and p['net']!='GND': nets.setdefault(p['net'],[]).append((p['x'],p['y']))
    for n,q in nets.items():
        S=[q[0]]; T=q[1:]; col=(0,160,255) if n in('+3V3','VDD_SOC','VBUS','+3V3_OUT') else (0,220,120)
        while T:
            a,b=min(((a,b) for a in S for b in T),key=lambda z:math.dist(*z)); d.line([t(*a),t(*b)],fill=col); S.append(b); T.remove(b)
    for c in P: d.text(t(c['bb'][0]+.05,c['bb'][1]+.02),c['ref'],fill='white',font=F)
    im.save(B+'place.png'); im.crop((int(20*k),int(12*k),int(52*k),int(38*k))).resize((1600,1300)).save(B+'place_c.png'); print('문제',bad)
