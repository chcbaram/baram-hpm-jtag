"""원본 배선(route/orig_tracks.json) 가운데 그대로 쓸 수 있는 것만 고른다 -> build/keep.json
넷이 없어졌거나 다른 넷의 패드와 부딪히는 선을 버리고, 그래서 끝이 떠 버린 선을 차례로 지운다"""
import json,math,sys,os,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import rt
b=rt.board(); pads=rt.pads(b); b.update(json.load(open(os.path.dirname(os.path.abspath(__file__))+'/orig_tracks.json'))); nets={p.net for p in pads if p.net}; E=.03
T=[t for t in rt.tracks(b['tracks']) if t.net in nets]; V=[v for v in rt.vias(b['vias']) if v.net in nets]
hit=lambda q:any(q.L&p.L and q.net!=p.net and rt.near(q,p,.16) and rt.dist(q,p)<.1519 for p in pads)
T=[t for t in T if not hit(t)]; V=[v for v in V if not hit(v)]
while True:
    n=len(T)+len(V); keep=[]
    for i,t in enumerate(T):
        ok=0
        for e in(t.P[0],t.P[-1]):
            q=rt.S('x',t.net,t.L,[e],.001)
            ok+=any(rt.near(q,o,.1) and o.L&t.L and o.net==t.net and rt.dist(q,o)<=E for o in pads+V) or any(o is not t and o.L==t.L and o.net==t.net and rt.near(q,o,.1) and rt.dist(q,o)<=E for o in T)
        if ok==2: keep.append(t)
    T=keep
    def ends(v): return {next(iter(o.L)) for o in T if o.net==v.net and rt.near(v,o,.1) and rt.dist(rt.S('x',v.net,o.L,v.P,.001),o)<=E}
    def onpad(v): return any(p.net==v.net and rt.dist(v,p)<=0 for p in pads)
    V=[v for v in V if (len(ends(v))==2 or (v.net=='GND' and (ends(v) or onpad(v))) or ends(v) and onpad(v))]
    if len(T)+len(V)==n: break
R=dict(segs=[rt.seg(t.net,next(iter(t.L)),t.P[0],t.P[-1],t.r*2) for t in T],vias=[rt.via(v.net,*v.P[0],v.r*2,v.hole) for v in V])
json.dump(R,open(rt.B+'keep.json','w')); print('남김',len(T),len(V),'원본',len(b['tracks']),len(b['vias'])); print(collections.Counter(t.net for t in T))
