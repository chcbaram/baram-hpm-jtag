"""배선.json -> build/route_apply.js, build/route_dry.js. 처음에는 원본 배선(route_board.json)이, 그다음부터는 지난번 적용 결과(route_applied.json)가 기준이다"""
import json,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from rt import B
f=lambda r:dict(segs=[[s['net'],s['layer'],s['x1'],s['y1'],s['x2'],s['y2'],s['w']] for s in r['segs']],vias=[[v['net'],v['x'],v['y'],v['h'],v['d']] for v in r['vias']])
new=f(json.load(open(sys.argv[1]))); b=json.load(open(B+'route_board.json')); old=json.load(open(B+'route_applied.json')) if os.path.exists(B+'route_applied.json') else f(dict(segs=b['tracks'],vias=b['vias']))
t=open(os.path.dirname(os.path.abspath(__file__))+'/apply.tpl.js').read()
for n,d in(('route_apply.js','false'),('route_dry.js','true')): open(B+n,'w').write(t.replace('/*NEW*/',json.dumps(new,ensure_ascii=False)).replace('/*OLD*/',json.dumps(old,ensure_ascii=False)).replace('/*DRY*/false',d))
print('새 배선',len(new['segs']),len(new['vias']),'기준',len(old['segs']),len(old['vias']))
