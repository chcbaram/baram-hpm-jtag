"""배선 모양 검사(전기 검사가 아니다): 비스듬한 선, 튀어나온 꼬리, 중심에서 벗어난 접촉. python3 route/tidy_check.py <배선.json>"""
import json,math,sys,os,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import rt
m=rt.m
def find(R,b=None):
    P=[p for p in rt.pads(b or rt.board()) if p.k=='pad']; S=[(t['net'],t['layer'],(t['x1']*m,-t['y1']*m),(t['x2']*m,-t['y2']*m),t['w']*m) for t in R['segs']]; V=[(v['net'],(v['x']*m,-v['y']*m),v['d']*m/2) for v in R['vias']]
    d=math.dist; odd=[s for s in S if min(abs(s[2][0]-s[3][0]),abs(s[2][1]-s[3][1]))>.006 and abs(abs(s[2][0]-s[3][0])-abs(s[2][1]-s[3][1]))>.006]
    tail=[]; viaoff=[]; padoff=[]
    for i,s in enumerate(S):
        for q in(s[2],s[3]):
            on=any(v[0]==s[0] and d(v[1],q)<.01 for v in V) or any(p.net==s[0] and s[1] in p.L and rt.dist(rt.S('x','',{1},[q],0),p)<=.001 for p in P) or any(j!=i and t[0]==s[0] and t[1]==s[1] and rt.sd(q,q,t[2],t[3])<.01 for j,t in enumerate(S))
            if not on: tail.append((s[0],s[1],tuple(round(c,2) for c in q)))
    for v in V:
        for l in(1,2):
            T=[s for s in S if s[0]==v[0] and s[1]==l]; 
            if any(rt.sd(v[1],v[1],s[2],s[3])<.01 for s in T): continue
            z=[(rt.sd(v[1],v[1],s[2],s[3]),s) for s in T if rt.sd(v[1],v[1],s[2],s[3])<v[2]+s[4]/2]
            if z: o=min(z,key=lambda q:q[0]); viaoff.append((v[0],l,tuple(round(c,2) for c in v[1]),round(o[0],2)))
    for p in P:
        c=rt.mid(p); T=[s for s in S if s[0]==p.net and s[1] in p.L and rt.dist(rt.S('t','',{1},[s[2],s[3]],s[4]/2),p)<0]
        if T and not any(rt.sd(c,c,s[2],s[3])<.01 for s in T): padoff.append((p.net,p.name,round(min(rt.sd(c,c,s[2],s[3]) for s in T),2)))
    return odd,tail,viaoff,padoff
def dead(R,b=None):
    """한 층에서만 이어진 신호 비아(끝이 막힌 꼬리). GND 는 동박이 이으므로 보지 않는다"""
    Q=[p for p in rt.pads(b or rt.board()) if p.k=='pad']+rt.tracks(R['segs']); o=[]
    for v in rt.vias(R['vias']):
        if v.net=='GND': continue
        L=set().union(*[q.L for q in Q if q.net==v.net and rt.near(q,v,0) and rt.dist(q,v)<=0])
        if len(L)<2: o.append((v.net,tuple(round(c,2) for c in v.P[0])))
    return o
if __name__=='__main__':
    D=dead(json.load(open(sys.argv[1]))); print('끝이 막힌 비아',len(D),D)
    for n,L in zip(('0/45/90도가 아닌 선','튀어나온 꼬리','중심을 벗어나 붙은 비아','중심을 지나지 않는 패드'),find(json.load(open(sys.argv[1])))): print(n,len(L),L[:14] if n[0]!='0' else '')
