// 배치와 실크 적용. MOVE: [번호,x,y,rot] (mil, 아래가 음수). 잠긴 부품은 옮기지 않는다. 실크는 내용과 좌표로 찾아 바뀐 것만 고친다
const MOVE=/*MOVE*/,DEL=/*DEL*/,ADD=/*ADD*/,DRY=/*DRY*/false;const PCB='326da06ae8052838',S=ms=>new Promise(r=>setTimeout(r,ms));
const tab=await eda.dmt_EditorControl.openDocument(PCB);await eda.dmt_EditorControl.activateDocument(tab);await eda.dmt_EditorControl.waitForDocumentReady(tab,30000);await S(1000);
if((await eda.dmt_SelectControl.getCurrentDocumentInfo()).uuid!==PCB)return {abort:1};
const res={moved:[],locked:[],del:[],add:[],err:[]};
const C=new Map((await eda.pcb_PrimitiveComponent.getAll()).map(c=>[c.getState_Designator(),c]));
for(const [r,x,y,a] of MOVE){const c=C.get(r);if(!c){res.err.push('없음 '+r);continue}
  if(Math.abs(c.getState_X()-x)<.05&&Math.abs(c.getState_Y()-y)<.05&&((c.getState_Rotation()-a)%360+360)%360<.01)continue;
  if(c.getState_PrimitiveLock()){res.locked.push(r);continue}
  res.moved.push(r);if(!DRY)try{await eda.pcb_PrimitiveComponent.modify(c.getState_PrimitiveId(),{x,y,rotation:a})}catch(e){res.err.push(r+' '+(e.message||e))}}
const T=await eda.pcb_PrimitiveString.getAll(),at=(t,s)=>t.getState_Text()===s[0]&&Math.hypot(t.getState_X()-s[1],t.getState_Y()-s[2])<3;
for(const s of DEL){const t=T.find(t=>at(t,s));if(!t)continue;res.del.push(s[0]);if(!DRY)await eda.pcb_PrimitiveString.delete([t.getState_PrimitiveId()])}
// ADD: [글자,x,y,층,글꼴 크기,선폭,정렬,회전]
for(const s of ADD){if(T.some(t=>at(t,s)))continue;res.add.push(s[0]);if(!DRY)try{await eda.pcb_PrimitiveString.create(s[3],s[1],s[2],s[0],'default2',s[4],s[5],s[6],s[7],false,0,false,false)}catch(e){res.err.push(s[0]+' '+(e.message||e))}}
if(!DRY){await S(500);res.save=await eda.pcb_Document.save()}
return res;
