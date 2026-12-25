"""배선 다듬기: 패드 옆 비아를 패드 중심선에 맞추고, 0/45/90도가 아닌 선을 없앤다. 연결 관계는 바꾸지 않는다.
python3 route/align.py <배선.json> <결과.json>    못 맞춘 곳은 build/align_left.json"""
import json,math,os,sys,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import rt
FIX=[(3.111,43.35)]                                    # 사용자가 옮긴 비아
SKIP=lambda net:net.startswith('USB_D')                # USB 쌍은 손대지 않는다
WIDE=.55                                               # 이보다 굵은 전원선은 손으로 정한 모양을 지킨다
OT=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/orig_tracks.json')); OV={(round(v['x']),round(v['y'])) for v in OT['vias']}; OS={(t['layer'],*sorted([(round(t['x1']),round(t['y1'])),(round(t['x2']),round(t['y2']))])) for t in OT['tracks']}
m=rt.m; T=.004; R=json.load(open(sys.argv[1])); PAD=[p for p in rt.pads(rt.board())]; CEN=[(p,rt.mid(p)) for p in PAD if p.k=='pad']
key=lambda p:(round(p[0]/.01),round(p[1]/.01))
def eq(a,b,t=T): return abs(a[0]-b[0])<t and abs(a[1]-b[1])<t
def octi(a,b):
    dx,dy=abs(a[0]-b[0]),abs(a[1]-b[1]); return min(dx,dy)<T or abs(dx-dy)<T
class G: pass
segs=[]; vs=[]
for i,t in enumerate(R['segs']): segs.append(dict(net=t['net'],l=t['layer'],a=(t['x1']*m,-t['y1']*m),b=(t['x2']*m,-t['y2']*m),w=t['w']*m,o=i,orig=(t['layer'],*sorted([(round(t['x1']),round(t['y1'])),(round(t['x2']),round(t['y2']))])) in OS))
for i,v in enumerate(R['vias']): vs.append(dict(net=v['net'],p=(v['x']*m,-v['y']*m),r=v['d']*m/2,h=v['h']*m,o=i,mv=False,orig=(round(v['x']),round(v['y'])) in OV))
# 끝점이 다른 선 중간이나 비아·패드 중심에 닿으면 그 자리에서 나눈다
def splitall():
    ch=True
    while ch:
        ch=False
        for s in list(segs):
            L=math.dist(s['a'],s['b'])
            if L<T: segs.remove(s); ch=True; continue
            cand=[q for t in segs if t is not s and t['net']==s['net'] and t['l']==s['l'] for q in(t['a'],t['b'])]+[v['p'] for v in vs if v['net']==s['net']]+[c for p,c in CEN if p.net==s['net'] and s['l'] in p.L]
            for q in cand:
                if eq(q,s['a']) or eq(q,s['b']): continue
                if rt.sd(q,q,s['a'],s['b'])<.002:
                    n=dict(s,a=q); s['b']=q; segs.append(n); ch=True; break
splitall()
def at(net,l,p): return [s for s in segs if s['net']==net and s['l']==l and (eq(s['a'],p) or eq(s['b'],p))]
def stop(net,l,p,w):
    if any(v['net']==net and eq(v['p'],p) for v in vs): return True
    if any(q.net==net and l in q.L and eq(c,p) for q,c in CEN): return True
    k=at(net,l,p); return len(k)!=2 or abs(k[0]['w']-k[1]['w'])>.001
def chain(s,p):
    """p 에서 s 를 따라 갈림·비아·패드 중심까지"""
    P=[p]; S=[]
    while True:
        S.append(s); q=s['b'] if eq(s['a'],P[-1]) else s['a']; P.append(q)
        if stop(s['net'],s['l'],q,s['w']): return P,S
        k=[t for t in at(s['net'],s['l'],q) if t is not s]
        if not k or k[0] in S: return P,S
        s=k[0]
def shp(): return PAD+[rt.S('trk',s['net'],{s['l']},[s['a'],s['b']],s['w']/2) for s in segs]+[rt.S('via',v['net'],{1,2},[v['p']],v['r'],hole=v['h']) for v in vs]
CL=lambda a,b:.2997 if 'npth' in(a.k,b.k) else .1025 if a.k==b.k=='trk' else .1525
def clear(q,L):
    if q.bb[0]<.31 or q.bb[1]<.31 or q.bb[2]>rt.W-.31 or q.bb[3]>rt.H-.31: return False
    for z in L:
        if z.net==q.net and z.net: 
            if q.k=='via' and z.hole and rt.near(q,z,.5) and .001<math.dist(rt.mid(q),rt.mid(z)) and math.dist(rt.mid(q),rt.mid(z))-q.hole/2-z.hole/2<.3: return False
            continue
        if q.k=='via' and z.hole and rt.near(q,z,.5) and math.dist(rt.mid(q),rt.mid(z))-q.hole/2-z.hole/2<.3: return False
        if q.L&z.L and rt.near(q,z,.32) and rt.dist(q,z)<CL(q,z): return False
    return True
def simp(P):
    P=[p for i,p in enumerate(P) if i==0 or not eq(p,P[i-1])]; i=1
    while i<len(P)-1:
        a,b,c=P[i-1:i+2]; cr=(b[0]-a[0])*(c[1]-b[1])-(b[1]-a[1])*(c[0]-b[0]); dt=(b[0]-a[0])*(c[0]-b[0])+(b[1]-a[1])*(c[1]-b[1])
        if abs(cr)<1e-4*max(1,math.dist(a,b)*math.dist(b,c)) and dt>0: P.pop(i)
        else: i+=1
    return P
def turns(P):
    """꺾임이 90도를 넘으면(예각) None"""
    n=0
    for a,b,c in zip(P,P[1:],P[2:]):
        d=((b[0]-a[0])*(c[0]-b[0])+(b[1]-a[1])*(c[1]-b[1]))/math.dist(a,b)/math.dist(b,c)
        if d<-.01: return None
        n+=1+(d<.5)*.5
    return n
AX=[(1,0),(0,1),(.70710678,.70710678),(.70710678,-.70710678)]
def cut(p,e,q,f):
    k=e[0]*f[1]-e[1]*f[0]
    if abs(k)<1e-6: return None
    t=((q[0]-p[0])*f[1]-(q[1]-p[1])*f[0])/k; return (p[0]+t*e[0],p[1]+t*e[1])
def dog(a,b):
    if octi(a,b): return [[a,b]]
    dx,dy=b[0]-a[0],b[1]-a[1]; k=min(abs(dx),abs(dy)); d=(math.copysign(k,dx),math.copysign(k,dy)); return [[a,(a[0]+d[0],a[1]+d[1]),b],[a,(b[0]-d[0],b[1]-d[1]),b]]
ODD=lambda P:sum(not octi(a,b) for a,b in zip(P,P[1:]))
def reterm(P,net,l,w,L,far=5,strict=False):
    """P[0] 이 바뀐 줄의 앞부분을 0/45/90도 선으로 다시 잇는다. (비용, 새 점들) 또는 None"""
    base=sum(map(math.dist,P,P[1:])); C=[]
    for j in range(1,min(len(P)-1,far)+1):
        for D in dog(P[0],P[j]): C.append(D+P[j+1:])
        if j<len(P)-1 and octi(P[j],P[j+1]):
            a,b=P[j],P[j+1]; n=math.dist(a,b); f=((b[0]-a[0])/n,(b[1]-a[1])/n)
            for e in AX:
                X=cut(P[0],e,a,f)
                if X:
                    s=(X[0]-a[0])*f[0]+(X[1]-a[1])*f[1]
                    if -.6<s<n-.02: C.append([P[0],X]+P[j+1:])
    best=None; old=[(P[i],P[i+1]) for i in range(1,len(P)-1)]
    for c in C:
        c=simp(c)
        if len(c)<2 or strict and ODD(c)>=ODD(P): continue
        t=turns(c)
        if t is None or not all(octi(a,b) for a,b in zip(c,c[1:]) if not any(eq(a,x) and eq(b,y) for x,y in old)): continue
        short=sum(.4 for a,b in list(zip(c,c[1:]))[1:-1] if math.dist(a,b)<.15); dev=max(min((rt.sd(q,q,a,b) for a,b in zip(P,P[1:]))) for q in c)
        cost=abs(sum(map(math.dist,c,c[1:]))-base)+.3*t+short+dev*1.5
        if best and cost>=best[0]: continue
        if all(clear(rt.S('trk',net,{l},[a,b],w/2),L) for a,b in zip(c,c[1:]) if not any(eq(a,x) and eq(b,y) for x,y in old)): best=(cost,c)
    return best
def put(S,P):
    s=S[0]; z=snap(); c0=conn(s['net'])
    _put(S,P)
    if conn(s['net'])>c0: back(z); return False
    return True
def _put(S,P):
    s=S[0]
    for t in S: segs.remove(t)
    for a,b in zip(P,P[1:]): segs.append(dict(net=s['net'],l=s['l'],a=a,b=b,w=s['w'],o=-1,orig=all(t.get('orig') for t in S)))
def local(pts,g,ex=(),exv=None):
    x0,y0=min(p[0] for p in pts)-g,min(p[1] for p in pts)-g; x1,y1=max(p[0] for p in pts)+g,max(p[1] for p in pts)+g; hit=lambda q:q.bb[0]<x1 and q.bb[2]>x0 and q.bb[1]<y1 and q.bb[3]>y0
    z=[rt.S('trk',s['net'],{s['l']},[s['a'],s['b']],s['w']/2) for s in segs if not any(s is t for t in ex)]+[rt.S('via',v['net'],{1,2},[v['p']],v['r'],hole=v['h']) for v in vs if v is not exv]
    return [q for q in PAD+z if hit(q)]
def pad_at(net,l,p): return next((q for q,c in CEN if q.net==net and l in q.L and eq(c,p)),None)
def near_pads(v):
    """이 비아에서 짧은 줄로 이어진 패드들"""
    o=[]
    for l in(1,2):
        for s in at(v['net'],l,v['p']):
            P,S=chain(s,v['p']); q=pad_at(v['net'],l,P[-1])
            if q and not q.name.startswith('U1.') and math.dist(P[0],P[-1])<1.7: o.append((math.dist(P[0],P[-1]),q,P,S))
    return sorted(o,key=lambda z:z[0])
def offaxis(v,c):
    dx,dy=abs(v['p'][0]-c[0]),abs(v['p'][1]-c[1]); return min(dx,dy)>T and abs(dx-dy)>T
def stats():
    o=[s for s in segs if not octi(s['a'],s['b'])]; k=[]
    for v in vs:
        z=near_pads(v)
        if z and all(offaxis(v,q[2][-1]) for q in z): k.append((v,z[0][1].name))
    return o,k
o0,k0=stats(); left=[]
def conn(net):
    """구리가 닿는 것으로 본 연결 묶음 수(동박 제외)"""
    Q=[q for q in PAD if q.net==net]+[rt.S('via',net,{1,2},[v['p']],v['r']) for v in vs if v['net']==net]+[rt.S('trk',net,{t['l']},[t['a'],t['b']],t['w']/2) for t in segs if t['net']==net]; par=list(range(len(Q)))
    def fd(i):
        while par[i]!=i: par[i]=par[par[i]]; i=par[i]
        return i
    for i,a in enumerate(Q):
        for j in range(i):
            if a.L&Q[j].L and rt.near(a,Q[j],.01) and fd(i)!=fd(j) and rt.dist(a,Q[j])<=-.02: par[fd(i)]=fd(j)
    return len({fd(i) for i,q in enumerate(Q) if q.k!='trk'})
def snap(): return [dict(t) for t in segs],[dict(v) for v in vs]
def back(z): segs[:]=z[0]; [v.update(o) for v,o in zip(vs,z[1])]
def ends(net,l,q):
    return any(v['net']==net and eq(v['p'],q,.006) for v in vs) or any(p.net==net and l in p.L and rt.dist(rt.S('x','',{1},[q],0),p)<=.001 for p in PAD if p.k=='pad')
def tails():
    return [(t,q) for t in segs for q in(t['a'],t['b']) if not SKIP(t['net']) and len(at(t['net'],t['l'],q))==1 and not ends(t['net'],t['l'],q) and not any(u is not t and u['net']==t['net'] and u['l']==t['l'] and rt.sd(q,q,u['a'],u['b'])<.004 for u in segs)]
def inEP(p): return any(q.name=='U1.49' and q.bb[0]<p[0]<q.bb[2] and q.bb[1]<p[1]<q.bb[3] for q in PAD)
joined=trimmed=0
def contacts():
    """비아·작은 패드가 선 옆구리에 걸친 곳: 중심까지 선을 잇는다"""
    global joined
    T_=[(v['net'],{1,2},v['p'],v['r'],.45) for v in vs if not inEP(v['p']) and not v['orig']]+[(p.net,p.L,c,min(p.bb[2]-p.bb[0],p.bb[3]-p.bb[1])/2,.3) for p,c in CEN if p.net and not p.name.startswith('U1.') and max(p.bb[2]-p.bb[0],p.bb[3]-p.bb[1])<1.2]
    for net,Ls,c,r,mx in T_:
        if SKIP(net): continue
        for l in(1,2):
            if l not in Ls or at(net,l,c): continue
            z=sorted(((rt.sd(c,c,t['a'],t['b']),i) for i,t in enumerate(segs) if t['net']==net and t['l']==l),key=lambda q:q[0])
            if not z or z[0][0]>r+segs[z[0][1]]['w']/2-.02: continue
            t=segs[z[0][1]]; a,b=t['a'],t['b']; n=math.dist(a,b)
            if n<T or z[0][0]>mx: continue
            f=((b[0]-a[0])/n,(b[1]-a[1])/n); k=(c[0]-a[0])*f[0]+(c[1]-a[1])*f[1]; h=z[0][0]; L=local([a,b,c],1); O=[]
            if h<.06:                                   # 거의 중심: 선의 그 점을 중심으로 옮긴다
                q=a if k<.12 else b if k>n-.12 else None
                if q: 
                    for u in at(net,l,q): u['a' if eq(u['a'],q) else 'b']=c
                else: segs.append(dict(t,a=c,o=-1)); t['b']=c; t['o']=-1
                joined+=1; continue
            for g in(k-h,k+h,k):
                if -.001<=g<=n+.001: O.append((a[0]+f[0]*g,a[1]+f[1]*g))
            O+=[q for q in(a,b) if octi(q,c)]
            O=[q for q in O if clear(rt.S('trk',net,{l},[q,c],t['w']/2),L)]
            if not O: O=[min((a,b),key=lambda q:math.dist(q,c))] if k<0 or k>n else [(a[0]+f[0]*k,a[1]+f[1]*k)]
            q=O[0]; segs.append(dict(t,a=q,b=c,o=-1)); joined+=1
            if not eq(q,a) and not eq(q,b): segs.append(dict(t,a=q,o=-1)); t['b']=q; t['o']=-1
    splitall()
    for p,c in CEN:                                     # 패드 가장자리에서 끝난 선은 중심까지
        if not p.net or SKIP(p.net) or p.name.startswith('U1.'): continue
        for l in p.L:
            for t in [t for t in segs if t['net']==p.net and t['l']==l]:
                for q in(t['a'],t['b']):
                    if at(p.net,l,c) and any(math.dist(q,u[e])<T for u in at(p.net,l,c) for e in 'ab'): continue
                    if t['w']>WIDE or t.get('orig') or eq(q,c) or len(at(p.net,l,q))!=1 or any(v['net']==p.net and eq(v['p'],q) for v in vs) or rt.dist(rt.S('x','',{1},[q],0),p)>.001: continue
                    segs.append(dict(net=p.net,l=l,a=q,b=c,w=min(t['w'],p.bb[2]-p.bb[0],p.bb[3]-p.bb[1]),o=-1)); joined+=1
    splitall()
def trim():
    global trimmed
    bad=set()
    while True:
        z=[(t,q) for t,q in tails() if (t['net'],t['l'],key(q)) not in bad]
        if not z: break
        t,q=z[0]; c0=conn(t['net']); i=next(i for i,u in enumerate(segs) if u is t); segs.pop(i)
        if conn(t['net'])==c0: trimmed+=1; continue
        segs.insert(i,t)                                # 구리로만 닿던 끝: 닿은 선의 중심까지 늘인다
        o=[(rt.sd(q,q,u['a'],u['b']),u) for u in segs if u is not t and u['net']==t['net'] and u['l']==t['l'] and not eq(u['a'],q) and not eq(u['b'],q) and not (eq(u['a'],t['a']) or eq(u['a'],t['b']) or eq(u['b'],t['a']) or eq(u['b'],t['b']))]
        o=[x for x in o if x[0]<(x[1]['w']+t['w'])/2]
        if o:
            _,u=min(o,key=lambda x:x[0]); a,b=u['a'],u['b']; n=math.dist(a,b); f=((b[0]-a[0])/n,(b[1]-a[1])/n); k=max(0,min(n,(q[0]-a[0])*f[0]+(q[1]-a[1])*f[1])); c=(a[0]+f[0]*k,a[1]+f[1]*k)
            t['a' if eq(t['a'],q) else 'b']=c; t['o']=-1; splitall()
        bad.add((t['net'],t['l'],key(q)))
C0={n:conn(n) for n in {t['net'] for t in segs}}
print('꼬리',len(tails())); contacts(); trim()
print('중심으로 이은 곳',joined,'잘라낸 꼬리',trimmed,'남은 꼬리',[(t['net'],t['l'],[round(x,2) for x in q]) for t,q in tails()],'연결 변화',{n:(C0[n],conn(n)) for n in C0 if conn(n)!=C0[n]})
print('시작: 비스듬한 선',len(o0),'| 중심선에서 벗어난 패드 옆 비아',len(k0))
def all_chains(v):
    out=[]
    for l in(1,2):
        for s in at(v['net'],l,v['p']):
            P,S=chain(s,v['p']); out.append((l,P,S))
    return out
moved=0
for v in sorted(vs,key=lambda v:v['net']!='GND'):
    if SKIP(v['net']) or v['orig'] or any(eq(v['p'],f,.01) for f in FIX) or any(t['w']>WIDE for l in(1,2) for t in at(v['net'],l,v['p'])): continue
    z=near_pads(v)
    if not z: continue
    _,pad,P0,S0=z[0]; c=P0[-1]
    straight=len(P0)==2 and octi(*P0)
    if not all(offaxis(v,q[2][-1]) for q in z) and straight: continue
    CH=all_chains(v); L=local([v['p']]+[p for ch in CH for p in ch[1]],2.5,[s for ch in CH for s in ch[2]],v); hx,hy=(pad.bb[2]-pad.bb[0])/2,(pad.bb[3]-pad.bb[1])/2; best=None; vx,vy=v['p']; dx,dy=vx-c[0],vy-c[1]
    pos=[]
    for t in[0]+[k*.05*g for k in range(1,17) for g in(1,-1)]:
        for ax in(0,1):
            d=(dx,dy)[ax]; h=(hx,hy)[ax]; u=abs(d)+t; mn=min(abs(d),h+v['r']+.05) if abs(d)>h else h+v['r']+.05
            if u<mn-1e-6: continue
            for sg in((1 if d>=0 else -1),)+((-1 if d>=0 else 1,) if v['net']=='GND' and len(CH)==1 else ()):
                q=(c[0]+sg*u,c[1]) if ax==0 else (c[0],c[1]+sg*u); pos.append((math.dist(q,v['p']),q))
    for d,q in sorted(pos):
        if d>1.3 or best and d*2>=best[0]: break
        if not clear(rt.S('via',v['net'],{1,2},[q],v['r'],hole=v['h']),L): continue
        cost=d*2; new=[]; extra=[]
        for l,P,S in CH:
            if S[0] is S0[0]: N=[q,c]; ok=clear(rt.S('trk',v['net'],{l},N,S[0]['w']/2),L); r=(0,N) if ok else None
            elif len(P)==2 and eq(P[1],c): r=(0,[q,c])
            else: r=reterm([q]+P[1:],v['net'],l,S[0]['w'],L)
            if not r: new=None; break
            cost+=r[0]*.5; new.append((S,r[1]))
        if new is None or best and cost>=best[0]: continue
        # 새 선끼리, 새 선과 새 비아는 같은 넷이라 간격을 볼 필요가 없다
        best=(cost,q,new)
    if best:
        z0=snap(); c0=conn(v['net']); v['p']=best[1]; v['mv']=True; moved+=1
        for S,N in best[2]: _put(S,N)
        if conn(v['net'])>c0: back(z0); moved-=1; left.append(('비아',v['net'],pad.name,'연결 유지 안 됨'))
    else: left.append(('비아',v['net'],pad.name,[round(t,2) for t in v['p']],round(min(abs(dx),abs(dy)),3)))
fixed=0
for rnd in range(3):
    for s in [s for s in segs if not octi(s['a'],s['b'])]:
        if not any(s is t for t in segs) or SKIP(s['net']): continue
        best=None
        # 줄 전체를 양쪽 끝에서 본다. 비스듬한 선이 줄 앞쪽에 오도록 양방향으로 시도한다
        A,SA=chain(s,s['a']); B_,SB=chain(s,s['b']); F=B_[::-1][:-1]+A[1:] if len(B_)>2 else [s['a']]+A[1:]      # 전체 줄: B 쪽 끝 ... s ... A 쪽 끝
        F=B_[::-1]+A[2:]; SS=[t for t in SB[::-1]]+[t for t in SA if t is not s]
        L=local(F,2.5,SS)
        for Q in(F,F[::-1]):
            i=next(i for i in range(len(Q)-1) if not octi(Q[i],Q[i+1]))
            for st in range(i,-1,-1):
                if i-st>2: break
                r=reterm(Q[st:],s['net'],s['l'],s['w'],L,strict=True)
                if r and turns(simp(Q[:st]+r[1])) is not None and (not best or r[0]<best[0]): best=(r[0],simp(Q[:st]+r[1]))
        if not best and os.environ.get("DBG"): print("실패",s["net"],[(round(p[0],3),round(p[1],3)) for p in F],s["w"])
        if best: fixed+=put(SS,best[1])
# 불필요한 꺾임 펴기: 줄마다 두 점 사이를 곧은 선이나 한 번 꺾인 선으로 바꿔 짧고 단순해지면 바꾼다
def cost(a,b):                                         # 1 mm 를 넘는 대각선은 가로+세로로 가는 것보다 조금 비싸게 본다
    d=math.dist(a,b)
    return d if min(abs(a[0]-b[0]),abs(a[1]-b[1]))<T else d*1.05 if d<=1.05 else 1.1+(d-1.05)*1.8
def val(P):
    n=0
    for a,b,c in zip(P,P[1:],P[2:]):
        d=((b[0]-a[0])*(c[0]-b[0])+(b[1]-a[1])*(c[1]-b[1]))/math.dist(a,b)/math.dist(b,c)
        if d<-.01: return None
        n+=.3 if d>.5 else 1.1
    return sum(cost(a,b) for a,b in zip(P,P[1:]))+n+sum(.35 for a,b in list(zip(P,P[1:]))[1:-1] if math.dist(a,b)<.35)
def ell(a,b):
    """a 와 b 를 잇는 모양들: 한 번 꺾은 선, 모서리를 깎은 ㄱ자, 가운데서 비키는 Z"""
    o=dog(a,b); dx,dy=b[0]-a[0],b[1]-a[1]; X,Y=abs(dx),abs(dy)
    if min(X,Y)<.2: return o
    sx,sy=math.copysign(1,dx),math.copysign(1,dy)
    for c in(.4,.7):
        if c<min(X,Y): o+=[[a,(b[0]-sx*c,a[1]),(b[0],a[1]+sy*c),b],[a,(a[0],b[1]-sy*c),(a[0]+sx*c,b[1]),b]]
    k=min(X,Y)
    for t in(.25,.5,.75):
        if X>Y: u=(X-k)*t; o.append([a,(a[0]+sx*u,a[1]),(a[0]+sx*(u+k),b[1]),b])
        else: u=(Y-k)*t; o.append([a,(a[0],a[1]+sy*u),(b[0],a[1]+sy*(u+k)),b])
    return o
def wide(q,L):
    """펴면서 새로 놓는 선은 규칙보다 넉넉히 띄운다"""
    return clear(q,L) and all(z.net==q.net or not q.L&z.L or not rt.near(q,z,.32) or rt.dist(q,z)>=(.3 if 'npth'==z.k else .149 if z.k=='trk' else .158) for z in L)
pulled=0
for rnd in range(4):
    done=set(); ch=0
    for s in list(segs):
        if not any(s is t for t in segs) or SKIP(s['net']) or id(s) in done: continue
        A,SA=chain(s,s['a']); B_,SB=chain(s,s['b']); F=B_[::-1]+A[2:]; SS=SB[::-1]+[t for t in SA if t is not s]
        for t in SS: done.add(id(t))
        if s['w']>WIDE or all(t.get('orig') for t in SS): continue
        if len(F)<3 or len({id(t) for t in SS})!=len(SS): continue
        L=local(F,1.5,SS); v0=val(simp(F)) or 99; P=simp(F); imp=True
        while imp:
            imp=False; bst=(v0-.05,None)
            for i in range(len(P)-1):
                for j in range(i+1,min(len(P),i+7)):
                    for D in ell(P[i],P[j]):
                        c=simp(P[:i]+D+P[j+1:]); v=val(c)
                        if v is None or v>=bst[0]: continue
                        if all(wide(rt.S('trk',s['net'],{s['l']},[a,b],s['w']/2),L) for a,b in zip(D,D[1:])): bst=(v,c)
                for j in range(i+1,min(len(P)-1,i+6)):          # 뒤쪽 선을 그대로 늘여 만나는 점
                    a,b=P[j],P[j+1]; n=math.dist(a,b); f_=((b[0]-a[0])/n,(b[1]-a[1])/n)
                    for e in AX:
                        X=cut(P[i],e,a,f_)
                        if not X or not -1.5<(X[0]-a[0])*f_[0]+(X[1]-a[1])*f_[1]<n-.05: continue
                        c=simp(P[:i+1]+[X]+P[j+1:]); v=val(c)
                        if v is None or v>=bst[0] or ODD(c): continue
                        if wide(rt.S('trk',s['net'],{s['l']},[P[i],X],s['w']/2),L) and wide(rt.S('trk',s['net'],{s['l']},[X,b],s['w']/2),L): bst=(v,c)
            if bst[1]: v0,P=bst; imp=True; hit=True
        if len(P)!=len(simp(F)) or any(not eq(a,b) for a,b in zip(P,simp(F))): ok=put(SS,P); pulled+=ok; ch+=ok
    if not ch: break
trim(); print('마지막 꼬리',[(t['net'],t['l'],[round(x,2) for x in q]) for t,q in tails()],'연결 변화',{n:(C0[n],conn(n)) for n in C0 if conn(n)!=C0[n]})
o1,k1=stats()
for s in o1: left.append(('선',s['net'],s['l'],[round(t,2) for t in s['a']+s['b']]))
D_=sum(math.dist(t['a'],t['b']) for t in segs if t['l'] and min(abs(t['a'][0]-t['b'][0]),abs(t['a'][1]-t['b'][1]))>T and math.dist(t['a'],t['b'])>1.5)
print('요약 선',len(segs),'비아',len(vs),'길이 %.0f'%sum(math.dist(t['a'],t['b']) for t in segs),'긴 대각선 %.0f mm'%D_,'아래층 %.0f mm'%sum(math.dist(t['a'],t['b']) for t in segs if t['l']==2))
print('비아 옮김',moved,'줄 고침',fixed,'편 줄',pulled,'| 끝: 비스듬한 선',len(o1),'벗어난 비아',len(k1))
for q in left: print('  남음',q)
# 나눴던 선 가운데 그대로인 것은 원래 선으로 되돌린다
cnt=collections.Counter(); 
for s in segs:
    if s['o']>=0: cnt[s['o']]+=math.dist(s['a'],s['b'])
S=[]; whole=set()
for i,t in enumerate(R['segs']):
    if abs(cnt[i]-math.hypot(t['x1']-t['x2'],t['y1']-t['y2'])*m)<.002: S.append(t); whole.add(i)
S+=[rt.seg(s['net'],s['l'],s['a'],s['b'],s['w']) for s in segs if s['o'] not in whole]
V=[rt.via(v['net'],*v['p'],v['r']*2,v['h']) if v['mv'] else R['vias'][v['o']] for v in vs]
json.dump(dict(segs=S,vias=V),open(sys.argv[2],'w')); json.dump(left,open(rt.B+'align_left.json','w'),ensure_ascii=False)
