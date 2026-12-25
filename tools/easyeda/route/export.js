const S0=ms=>new Promise(r=>setTimeout(r,ms));{let t;for(let i=0;i<20&&!t;i++){try{t=await eda.dmt_EditorControl.openDocument('326da06ae8052838')}catch(e){}if(!t)await S0(500)}await eda.dmt_EditorControl.activateDocument(t);await eda.dmt_EditorControl.waitForDocumentReady(t,30000);await S0(1500)}      // 3D 보기 등 다른 탭이 앞에 있을 수 있다
if((await eda.dmt_SelectControl.getCurrentDocumentInfo()).uuid!=='326da06ae8052838')return {abort:1};
// PCB → 배선 엔진 입력(보드 모델). 읽기만 한다. 결과는 build/route_board.json
const P=[],r4=v=>+v.toFixed(4);
for(const p of await eda.pcb_PrimitivePad.getAll()){
  const s=p.getState_Pad(),h=p.getState_Hole(),o={comp:p.getState_ComponentDesignator?.()??'',num:String(p.getState_PadNumber()??''),id:p.getState_PrimitiveId(),
    x:p.getState_X(),y:p.getState_Y(),rot:p.getState_Rotation()??0,layer:p.getState_Layer(),shape:s?.[0],w:s?.[1],h:s?.[2],raw:s,net:p.getState_Net()||'',
    holeRaw:h||null};
  P.push(o)}
const G=async(k,f)=>{try{return (await eda[k].getAll()).map(f)}catch(e){return 'ERR '+e.message}};
const poly=o=>{try{return o.getState_ComplexPolygon().getSourceStrictComplex?.()??o.getState_ComplexPolygon().getSource()}catch(e){return e.message}};
const out={pads:P,comps:(await eda.pcb_PrimitiveComponent.getAll()).map(c=>({des:c.getState_Designator(),x:c.getState_X(),y:c.getState_Y(),angle:c.getState_Rotation(),layer:c.getState_Layer(),id:c.getState_PrimitiveId()})),
 tracks:(await eda.pcb_PrimitiveLine.getAll()).filter(l=>[1,2].includes(l.getState_Layer())).map(l=>({id:l.getState_PrimitiveId(),net:l.getState_Net()||'',layer:l.getState_Layer(),x1:l.getState_StartX(),y1:l.getState_StartY(),x2:l.getState_EndX(),y2:l.getState_EndY(),w:l.getState_LineWidth()})),
 vias:(await eda.pcb_PrimitiveVia.getAll()).map(v=>({id:v.getState_PrimitiveId(),net:v.getState_Net()||'',x:v.getState_X(),y:v.getState_Y(),h:v.getState_HoleDiameter(),d:v.getState_Diameter()})),
 fills:await G('pcb_PrimitiveFill',f=>({net:f.getState_Net()||'',layer:f.getState_Layer(),src:poly(f)})),
 pours:await G('pcb_PrimitivePour',f=>({id:f.getState_PrimitiveId(),name:f.getState_PourName(),net:f.getState_Net()||'',layer:f.getState_Layer(),src:poly(f)})),
 regions:await G('pcb_PrimitiveRegion',f=>({layer:f.getState_Layer(),rule:f.getState_RuleType(),src:poly(f)})),
 strings:(await eda.pcb_PrimitiveString.getAll()).map(t=>({t:t.getState_Text(),x:t.getState_X(),y:t.getState_Y(),layer:t.getState_Layer(),rot:t.getState_Rotation(),fs:t.getState_FontSize()})),
 outline:(await eda.pcb_PrimitivePolyline.getAll()).filter(l=>l.getState_Layer()===11).map(l=>l.getState_Polygon().getSource()),
 diff:(await eda.pcb_Drc.getAllDifferentialPairs())};
await eda.sys_FileSystem.saveFileToFileSystem('/Users/hancheol/hdd/git/baram-hpm-jtag/tools/easyeda/build/route_board.json',new Blob([JSON.stringify(out)]));
return {pads:P.length,tracks:out.tracks.length,vias:out.vias.length,pours:out.pours.length};
