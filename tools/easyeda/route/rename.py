"""회로도를 다시 그리면 이름 없는 넷($1N…)의 번호가 바뀐다. 부품 핀으로 짝을 찾아 저장해 둔 배선의 넷 이름을 고친다.
python3 route/rename.py <이전 route_board.json>"""
import json,os,sys,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import rt
H=os.path.dirname(os.path.abspath(__file__))+'/'
o={p.name:p.net for p in rt.pads(json.load(open(sys.argv[1]))) if p.k=='pad'}; n={p.name:p.net for p in rt.pads(rt.board()) if p.k=='pad'}
M={}
for k,v in o.items():
    if v and n.get(k) and n[k]!=v:
        if v.startswith('$'): assert M.get(v,n[k])==n[k],(k,v); M[v]=n[k]
        else: print('이름 있는 넷이 바뀜',k,v,n[k])
print('바뀐 이름',M)
f=H+'orig_tracks.json'; d=json.load(open(f))
for t in d['tracks']+d['vias']: t['net']=M.get(t['net'],t['net'])
json.dump(d,open(f,'w'))
f=rt.B+'route_applied.json'; d=json.load(open(f))
for t in d['segs']+d['vias']: t[0]=M.get(t[0],t[0])
json.dump(d,open(f,'w'))
b=rt.board(); c=collections.Counter(t['net'] for t in b['tracks']); print('보드의 $ 넷',{k:v for k,v in c.items() if k.startswith('$')}); print('저장본의 $ 넷',{k:v for k,v in collections.Counter(t[0] for t in d['segs']).items() if k.startswith('$')})
