// 실제로 채워진 동박을 build/poured.json 으로 저장 (읽기만)
const PD=(await eda.pcb_PrimitivePoured.getAll()).map(p=>({pour:p.getState_PourPrimitiveId(),fills:p.getState_PourFills().map(x=>({id:x.id,fill:x.fill,lw:x.lineWidth,path:x.path?.getSource?.()??x.path}))}));
const pp=(await eda.pcb_PrimitivePour.getAll()).map(p=>[p.getState_PrimitiveId(),p.getState_PourName(),p.getState_Layer(),p.getState_Net(),p.getState_LineWidth(),p.getState_PourPriority()]);
await eda.sys_FileSystem.saveFileToFileSystem('/Users/hancheol/hdd/git/baram-hpm-jtag/tools/easyeda/build/poured.json',new Blob([JSON.stringify({pp,out:PD})]));
return {pp,fills:PD.map(x=>x.fills.length)};
