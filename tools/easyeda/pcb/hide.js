// 부품 번호 등 부품 속성 글자를 실크에서 숨긴다. 따로 그린 글자(기능 이름, 핀 이름)는 건드리지 않는다
const S0=ms=>new Promise(r=>setTimeout(r,ms));{let t;for(let i=0;i<20&&!t;i++){try{t=await eda.dmt_EditorControl.openDocument('326da06ae8052838')}catch(e){}if(!t)await S0(500)}await eda.dmt_EditorControl.activateDocument(t);await eda.dmt_EditorControl.waitForDocumentReady(t,30000);await S0(1500)}      // 3D 보기 등 다른 탭이 앞에 있을 수 있다
if((await eda.dmt_SelectControl.getCurrentDocumentInfo()).uuid!=='326da06ae8052838')return {abort:1};
const vis=async()=>(await eda.pcb_PrimitiveAttribute.getAll()).filter(a=>a.getState_ValueVisible()||a.getState_KeyVisible());
const a=await vis(),o={before:a.map(x=>x.getState_Key()+' '+x.getState_Value()),err:[]};
for(const x of a)try{await eda.pcb_PrimitiveAttribute.modify(x.getState_PrimitiveId(),{keyVisible:false,valueVisible:false})}catch(e){o.err.push(String(e.message).slice(0,80))}
o.after=(await vis()).length;o.save=await eda.pcb_Document.save();return o;
