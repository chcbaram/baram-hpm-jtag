// PCB DRC 실행 결과를 build/drc.json 으로 저장 (pcb/drc.py 가 요약)
const S0=ms=>new Promise(r=>setTimeout(r,ms));{let t;for(let i=0;i<20&&!t;i++){try{t=await eda.dmt_EditorControl.openDocument('326da06ae8052838')}catch(e){}if(!t)await S0(500)}await eda.dmt_EditorControl.activateDocument(t);await eda.dmt_EditorControl.waitForDocumentReady(t,30000);await S0(1500)}      // 3D 보기 등 다른 탭이 앞에 있을 수 있다
if((await eda.dmt_SelectControl.getCurrentDocumentInfo()).uuid!=='326da06ae8052838')return {abort:1};
const r=await eda.pcb_Drc.check(true,false,true);
await eda.sys_FileSystem.saveFileToFileSystem('/Users/hancheol/hdd/git/baram-hpm-jtag/tools/easyeda/build/drc.json',new Blob([JSON.stringify(r)]),undefined,true);
return r.map(g=>[g.name,g.count]);
