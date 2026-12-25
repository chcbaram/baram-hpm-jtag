// EasyEDA 가 추출한 넷리스트를 build/easyeda.net 으로 저장 (invoke codeFile 로 실행)
await new Promise(r=>setTimeout(r,4000));   // 다시 그린 직후에는 일부 연결이 빠진 채 나온다
const nl=await eda.sch_Netlist.getNetlist('Protel2');
await eda.sys_FileSystem.saveFileToFileSystem('/Users/hancheol/hdd/git/baram-hpm-jtag/tools/easyeda/build/easyeda.net',new Blob([nl]),undefined,true);
return nl.length;
