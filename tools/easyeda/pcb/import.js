// 회로도 -> PCB 부품/넷 가져오기. 결과(부품, 패드 좌표)를 build/pcb_parts.json 으로 저장
const S=ms=>new Promise(r=>setTimeout(r,ms));const PCB='326da06ae8052838';
let tab;for(let i=0;i<20&&!tab;i++){try{tab=await eda.dmt_EditorControl.openDocument(PCB)}catch(e){}if(!tab)await S(1000)}
await eda.dmt_EditorControl.activateDocument(tab);const rdy=await eda.dmt_EditorControl.waitForDocumentReady(tab,30000);await S(1500);
const cur=await eda.dmt_SelectControl.getCurrentDocumentInfo();if(!rdy||cur.uuid!==PCB)return {abort:cur};
const before=(await eda.pcb_PrimitiveComponent.getAllPrimitiveId()).length;
const ok=await eda.pcb_Document.importChanges(undefined,true);await S(3000);
// 화면 단위가 mm 이면 관통 원형/타원 패드의 첫 치수만 mm 로 잘못 읽힌다(저장된 패드는 정상). mil 로 되돌린다
const fix=(a,l)=>a&&l===12&&['ELLIPSE','OVAL'].includes(a[0])&&a[1]<5?[a[0],a[1]/.0254,...a.slice(2)]:a;
const cs=await eda.pcb_PrimitiveComponent.getAll();const out=[];
for(const c of cs){const pads=(await c.getAllPins()).map(p=>({n:p.getState_PadNumber(),x:p.getState_X(),y:p.getState_Y(),net:p.getState_Net(),r:p.getState_Rotation?.(),pad:fix(p.getState_Pad?.(),p.getState_Layer?.()),layer:p.getState_Layer?.()}));
 let bb=null;try{bb=await eda.pcb_Primitive.getPrimitivesBBox([c.getState_PrimitiveId()])}catch(e){}
 out.push({ref:c.getState_Designator(),id:c.getState_PrimitiveId(),x:c.getState_X(),y:c.getState_Y(),rot:c.getState_Rotation(),layer:c.getState_Layer(),lock:c.getState_PrimitiveLock(),fp:(c.getState_Footprint()||{}).name,bb,pads})}
await eda.pcb_Document.save();
await eda.sys_FileSystem.saveFileToFileSystem('/Users/hancheol/hdd/git/baram-hpm-jtag/tools/easyeda/build/pcb_parts.json',new Blob([JSON.stringify(out)]),undefined,true);
return {ok,before,after:cs.length,noNet:out.filter(o=>!o.pads.some(p=>p.net)).map(o=>o.ref),sample:out[0]&&{...out[0],pads:out[0].pads.slice(0,2)}};
