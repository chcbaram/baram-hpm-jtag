"""사용법: python3 run.py   (항상 전체를 읽어 검사한다. -q: 넷 목록 생략)
pages/*.py 를 읽어 좌표로 넷리스트를 계산·검사하고 build/<PAGE>.js 를 만든다.
build/<PAGE>.js 를 EasyEDA-Pro MCP 의 invoke(codeFile) 로 실행하면 바뀐 부분만 고쳐진다. build/<PAGE>.dry.js 는 무엇이 바뀔지만 알려 준다."""
import sys,importlib,os,glob
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/pages']
from sch import *
ORDER=['mcu','connector']
mods=[m for m in ORDER if os.path.exists(H+f'/pages/{m}.py')]
os.makedirs(OUT,exist_ok=True)
for m in mods: importlib.import_module(m)
n,e=netlist()
for x in e: print('ERR',x)
if '-q' not in sys.argv:
    for k,v in sorted(n.items(),key=lambda t:str(t[0])): print(k if isinstance(k,str) else '$'+str(k[1]),' '.join(f'{a}.{b}' for a,b in v))
json.dump({(k if isinstance(k,str) else '$'+str(k[1])):sorted(f'{a}.{b}' for a,b in v) for k,v in n.items()},open(OUT+'/netlist.json','w'),indent=0)
refs=[c.ref for p in Page.all for c in p.c]; dup={r for r in refs if refs.count(r)>1}
if dup: print('ERR duplicate refs',dup)
t=open(B+'/draw.tpl.js').read()
for p in Page.all:
    dump(p,OUT+f'/{p.name}.json')
    d=open(OUT+f'/{p.name}.json').read()
    for sfx,x in(('',d),('.dry',d.rstrip()[:-1]+',"dry":true}')): open(OUT+f'/{p.name}{sfx}.js','w').write(t.replace('/*DATA*/',x).replace('/*OUT*/',OUT))
print('pages',[p.name for p in Page.all],'parts',len(refs),'errors',len(e)+bool(dup))
