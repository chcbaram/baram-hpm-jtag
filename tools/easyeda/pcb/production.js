// 생산 파일 원본을 build/prod/ 에 저장한다(읽기만 한다). 그다음 python3 pcb/production.py build/prod
const S0=ms=>new Promise(r=>setTimeout(r,ms));{let t;for(let i=0;i<20&&!t;i++){try{t=await eda.dmt_EditorControl.openDocument('326da06ae8052838')}catch(e){}if(!t)await S0(500)}await eda.dmt_EditorControl.activateDocument(t);await eda.dmt_EditorControl.waitForDocumentReady(t,30000);await S0(1500)}      // 3D 보기 등 다른 탭이 앞에 있을 수 있다
const cur=await eda.dmt_SelectControl.getCurrentDocumentInfo();if(cur.uuid!=='326da06ae8052838')return {abort:cur};
const D='/Users/hancheol/hdd/git/baram-hpm-jtag/tools/easyeda/build/prod/',M=eda.pcb_ManufactureData,o={};
const W=async(n,x)=>{if(!x)throw new Error(n+' 없음');o[n]=[x.size,await eda.sys_FileSystem.saveFileToFileSystem(D+n,x)]};
const F={integerNumber:4,decimalNumber:5},DR={metallicDrillingInformation:true,nonMetallicDrillingInformation:true,drillTable:true,flyingProbeTestingFile:false};
await W('gerber.zip',await M.getGerberFile('Gerber',false,'mm',F,DR));
await W('pads.zip',await M.getGerberFile('pads',false,'mm',F,DR,undefined,['Pad','BoardOutline']));   // 비아를 뺀 드릴(부품 구멍만)
await W('bom.csv',await M.getBomFile('BOM','csv'));await W('pos.csv',await M.getPickAndPlaceFile('POS','csv','mm'));
return o;
