"""부품 번호 위치: 숨겨 두더라도 켜면 읽히도록 부품 옆 빈 곳에 놓는다. python3 pcb/refs.py -> build/refs.json, build/refs.js, build/refs.png
build/place.json(부품·패드)과 build/silk_bb.json(기능 글자 영역)을 쓴다"""
import json,math,os,random,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from place import B,parts
FS,LW=.8,.127; k=1/.0254
P=parts(); T=[tuple(t[1:]) for t in json.load(open(B+'silk_bb.json'))]+[(16.2,17.0,20.3,34.2),(50.0,9.1,56.2,21.3),(50.1,23.5,56.5,43.4)]   # 로고, 핀 표
PAD=[(p['x']-p['w']/2-.1,p['y']-p['h']/2-.1,p['x']+p['w']/2+.1,p['y']+p['h']/2+.1) for c in P for p in c['pads']]
BB=[(b[0]+.12,b[1]+.12,b[2]-.12,b[3]-.12) for b in(c['bb'] for c in P)]
ov=lambda a,b:max(0,min(a[2],b[2])-max(a[0],b[0]))*max(0,min(a[3],b[3])-max(a[1],b[1]))
def cands(c):
    n=len(c['ref']); w,h=(n-.2)*FS,FS*1.12; x0,y0,x1,y1=c['bb']; mx,my=(x0+x1)/2,(y0+y1)/2; out=[]
    for r,(tw,th) in((0,(w,h)),(270,(h,w))):
        for g in(.05,.3,.6,1,1.5,2.1,2.8):
            for s in(0,-.5,.5,-1,1,-1.6,1.6):
                for q in((mx+s,y0-g-th/2),(mx+s,y1+g+th/2),(x0-g-tw/2,my+s),(x1+g+tw/2,my+s)):
                    b=(q[0]-tw/2,q[1]-th/2,q[0]+tw/2,q[1]+th/2); o=0
                    if b[0]<.35 or b[1]<.35 or b[2]>69.65 or b[3]>49.65: o+=5
                    o+=sum(ov(b,z) for z in PAD)*8+sum(ov(b,z) for z in BB)*4+sum(ov(b,z) for z in T)*6
                    out.append((o*10+g*2+abs(s)*.5+(.3 if r else 0),b,r))
        if x1-x0>5 and y1-y0>5:                      # 큰 부품은 안쪽도 본다
            b=(mx-tw/2,my-th/2,mx+tw/2,my+th/2); out.append((sum(ov(b,z) for z in PAD)*80+sum(ov(b,z) for z in T)*60+1,b,r))
    return sorted(out,key=lambda q:q[0])[:60]
C=[cands(c) for c in P]; big=lambda b:(b[0]-.08,b[1]-.08,b[2]+.08,b[3]+.08)
def one(t):
    random.seed(t+1); S=[None]*len(P); order=sorted(range(len(P)),key=lambda i:-C[i][0][0]+random.random()*3*(t>0))
    for r in range(12):
        ch=False
        for i in order:
            o=[big(S[j][1]) for j in range(len(P)) if j!=i and S[j]]; n=min(C[i],key=lambda q:q[0]+60*sum(ov(q[1],z) for z in o))
            if n is not S[i]: S[i]=n; ch=True
        if not ch: break
    return sum(q[0] for q in S)+60*sum(ov(S[i][1],big(S[j][1])) for i in range(len(P)) for j in range(i)),S
import multiprocessing as mp                       # 시드 24개를 나눠 돌린다
with mp.get_context('fork').Pool(6) as p: best=min(p.map(one,range(24),chunksize=1),key=lambda q:q[0])
S=best[1]; bad=[]
for i,c in enumerate(P):
    b=S[i][1]; h=[n for n,z in(('패드',PAD),('부품',BB),('글자',T)) if any(ov(b,q)>.003 for q in z)]+(['번호'] if any(ov(b,S[j][1])>.003 for j in range(len(P)) if j!=i) else [])
    if h: bad.append((c['ref'],h))
R={c['ref']:[round((q[1][0])*k,3),round(-(q[1][1] if q[2] else q[1][3]-.06)*k,3),q[2]] for c,q in zip(P,S)}
json.dump(R,open(B+'refs.json','w')); print('점수 %.1f'%best[0],'겹침',bad)
open(B+'refs.js','w').write('''// 부품 번호를 옆 빈 곳으로 옮긴다. 글자는 숨긴 상태를 유지한다
const S0=ms=>new Promise(r=>setTimeout(r,ms));{let t;for(let i=0;i<20&&!t;i++){try{t=await eda.dmt_EditorControl.openDocument('326da06ae8052838')}catch(e){}if(!t)await S0(500)}await eda.dmt_EditorControl.activateDocument(t);await eda.dmt_EditorControl.waitForDocumentReady(t,30000);await S0(1500)}      // 3D 보기 등 다른 탭이 앞에 있을 수 있다
if((await eda.dmt_SelectControl.getCurrentDocumentInfo()).uuid!=='326da06ae8052838')return {abort:1};
const R=%s,FS=%s,LW=%s,o={moved:0,err:[],bb:{}};const id=new Map((await eda.pcb_PrimitiveComponent.getAll()).map(c=>[c.getState_PrimitiveId(),c.getState_Designator()]));
const A=(await eda.pcb_PrimitiveAttribute.getAll()).filter(a=>a.getState_Key()==='Designator');
for(const a of A){const r=R[id.get(a.getState_ParentPrimitiveId())];if(!r){o.err.push('없음 '+a.getState_Value());continue}
  try{await eda.pcb_PrimitiveAttribute.modify(a.getState_PrimitiveId(),{x:r[0],y:r[1],rotation:r[2],fontSize:FS,lineWidth:LW,alignMode:3,keyVisible:false,valueVisible:true});o.moved++}catch(e){o.err.push(a.getState_Value()+' '+String(e.message).slice(0,60))}}
const f=v=>+(v*.0254).toFixed(3);for(const a of A){const b=await eda.pcb_Primitive.getPrimitivesBBox([a.getState_PrimitiveId()]);o.bb[id.get(a.getState_ParentPrimitiveId())]=[f(b.minX),-f(b.maxY),f(b.maxX),-f(b.minY)]}
await eda.sys_FileSystem.saveFileToFileSystem('/Users/hancheol/hdd/git/baram-hpm-jtag/tools/easyeda/build/refs_bb.json',new Blob([JSON.stringify(o.bb)]));delete o.bb;
for(const a of A)await eda.pcb_PrimitiveAttribute.modify(a.getState_PrimitiveId(),{keyVisible:false,valueVisible:false});
o.visible=(await eda.pcb_PrimitiveAttribute.getAll()).filter(a=>a.getState_ValueVisible()||a.getState_KeyVisible()).length;o.save=await eda.pcb_Document.save();return o;
'''%(json.dumps(R),round(FS*k,3),round(LW*k,3)))
