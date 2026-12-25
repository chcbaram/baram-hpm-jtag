// 배선 적용. NEW(새 배선)와 OLD(원본 또는 지난번에 넣은 것)를 비교해 바뀐 선·비아만 바꾼다. OLD 에 없는 것(사용자가 그린 것)은 그대로 둔다
const NEW=/*NEW*/,OLD=/*OLD*/,DRY=/*DRY*/false,PCB='326da06ae8052838';
const S0=ms=>new Promise(r=>setTimeout(r,ms));{let t;for(let i=0;i<20&&!t;i++){try{t=await eda.dmt_EditorControl.openDocument('326da06ae8052838')}catch(e){}if(!t)await S0(500)}await eda.dmt_EditorControl.activateDocument(t);await eda.dmt_EditorControl.waitForDocumentReady(t,30000);await S0(1500)}      // 3D 보기 등 다른 탭이 앞에 있을 수 있다
if((await eda.dmt_SelectControl.getCurrentDocumentInfo()).uuid!==PCB)return {abort:1};
const E=.15,q=(a,b)=>Math.abs(a-b)<=E,G=a=>{const m=new Map();for(const x of a){const k=x[0]+'|'+(x.length>6?x[1]:'v');if(!m.has(k))m.set(k,[]);m.get(k).push(x)}return m};
const sl=(a,b)=>q(a[6],b[6])&&(q(a[2],b[2])&&q(a[3],b[3])&&q(a[4],b[4])&&q(a[5],b[5])||q(a[2],b[4])&&q(a[3],b[5])&&q(a[4],b[2])&&q(a[5],b[3])),sv=(a,b)=>q(a[1],b[1])&&q(a[2],b[2]);
const hL=(m,x)=>(m.get(x[0]+'|'+x[1])||[]).some(y=>sl(x,y)),hV=(m,x)=>(m.get(x[0]+'|v')||[]).some(y=>sv(x,y));
const rL=async()=>(await eda.pcb_PrimitiveLine.getAll()).filter(l=>[1,2].includes(l.getState_Layer())).map(l=>[l.getState_Net()||'',l.getState_Layer(),l.getState_StartX(),l.getState_StartY(),l.getState_EndX(),l.getState_EndY(),l.getState_LineWidth(),l.getState_PrimitiveId()]);
const rV=async()=>(await eda.pcb_PrimitiveVia.getAll()).map(v=>[v.getState_Net()||'',v.getState_X(),v.getState_Y(),v.getState_HoleDiameter(),v.getState_Diameter(),v.getState_PrimitiveId()]);
const L=await rL(),V=await rV(),nl=G(NEW.segs),nv=G(NEW.vias),ol=G(OLD.segs),ov=G(OLD.vias),cl=G(L),cv=G(V);
const dL=L.filter(x=>hL(ol,x)&&!hL(nl,x)),dV=V.filter(x=>hV(ov,x)&&!hV(nv,x)),uL=L.filter(x=>!hL(ol,x)&&!hL(nl,x)),uV=V.filter(x=>!hV(ov,x)&&!hV(nv,x)),aL=NEW.segs.filter(x=>!hL(cl,x)),aV=NEW.vias.filter(x=>!hV(cv,x));
const res={have:[L.length,V.length],del:[dL.length,dV.length],add:[aL.length,aV.length],userOwn:[uL.length,uV.length],user:uL.slice(0,5).map(x=>x.slice(0,7)),gone:[OLD.segs.filter(x=>!hL(cl,x)).length,OLD.vias.filter(x=>!hV(cv,x)).length],err:[]};
if(DRY)return res;
try{await eda.pcb_Document.stopCalculatingRatline()}catch(e){}
if(dL.length)await eda.pcb_PrimitiveLine.delete(dL.map(x=>x[7]));if(dV.length)await eda.pcb_PrimitiveVia.delete(dV.map(x=>x[5]));
for(const v of aV)try{await eda.pcb_PrimitiveVia.create(v[0],v[1],v[2],v[3],v[4])}catch(e){res.err.push(String(e.message).slice(0,80))}
for(const s of aL)try{await eda.pcb_PrimitiveLine.create(s[0],s[1],s[2],s[3],s[4],s[5],s[6],false)}catch(e){res.err.push(String(e.message).slice(0,80))}
try{await eda.pcb_Document.startCalculatingRatline()}catch(e){}
res.pour=(await eda.pcb_PrimitivePour.rebuildAllCopperRegions()).length;
const kl=new Set(uL.map(x=>x[7])),kv=new Set(uV.map(x=>x[5])),L2=await rL(),V2=await rV();
await eda.sys_FileSystem.saveFileToFileSystem('/Users/hancheol/hdd/git/baram-hpm-jtag/tools/easyeda/build/route_applied.json',new Blob([JSON.stringify({segs:L2.filter(x=>!kl.has(x[7])).map(x=>x.slice(0,7)),vias:V2.filter(x=>!kv.has(x[5])).map(x=>x.slice(0,5))})]));
res.now=[L2.length,V2.length];res.save=await eda.pcb_Document.save();res.err=res.err.slice(0,5);return res;
