"""배선기 입력/결과.  python3 route/pf.py in <in.txt> | out <pf.json> <routes.json>"""
import json,math,sys,os,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import rt
K=[.1,.125,.15,.2,.25]                                   # 폭 등급의 절반(mm)
PRE=os.environ.get('PRE',rt.B+'route_pre.json'); R0=json.load(open(PRE)); Q=rt.shapes(R0); OX,OY=0,.05      # PRE: 이미 배선한 결과를 고정으로 두고 GND 조각만 잇는다
par=list(range(len(Q)))
def fd(i):
    while par[i]!=i: par[i]=par[par[i]]; i=par[i]
    return i
by=collections.defaultdict(list)
for i,q in enumerate(Q):
    if q.net: by[q.net].append(i)
for g in by.values():
    for a in range(len(g)):
        for b in g[a+1:]:
            if Q[g[a]].L&Q[b].L and rt.dist(Q[g[a]],Q[b])<=.001: par[fd(g[a])]=fd(b)
WD={'VBUS':.5,'VBUS_F':.4,'+3V3':.25,'+3V3_OUT':.4,'VDD_SOC':.25,'VDD_OTPCAP':.2,'VDD_PMCCAP':.2,'VREF_ADC':.2}; DEF=.2
ZONE=[[(0.3,0.3),(69.7,0.3),(69.7,49.7),(.3,49.7)]]
# 층마다 피할 곳: (층, x0,y0,x1,y1, 비용). 아래층은 GND 면이라 되도록 비운다
AREA=[(1,0,0,70,50,1.2),(1,31.5,22.2,36.5,27.3,2),(1,13,23.5,31,26.8,2),(0,26,16.2,30.5,20.4,2),(0,13,24,30.6,26.3,2)]
nets=sorted(by); nid={n:i for i,n in enumerate(nets)}
def klass(w): return max(k for k,h in enumerate(K) if h*2<=w+1e-6)
def repair():
    import check
    q,p,f,_=check.run(R0); check.pour(q,p,f); g=collections.defaultdict(list)
    for i,x in enumerate(q):
        if x.net=='GND': g[f(i)].append(i)
    g=sorted((v for v in g.values() if any(q[i].k=='pad' for i in v)),key=len); return [('GND',klass(.25),-1,[v,g[-1]]) for v in g[:-1]]
def units():
    if 'PRE' in os.environ: return repair()
    U=[]
    for n in nets:
        g=collections.defaultdict(list)
        for i in by[n]: g[fd(i)].append(i)
        g=[v for v in g.values() if any(Q[i].k=='pad' for i in v)]
        if n!='GND':
            if len(g)>1: g.sort(key=lambda v:-len(v)); U.append((n,klass(WD.get(n,DEF)),-1,g))
            continue
        for v in g:
            if any(Q[i].k=='via' or Q[i].hole for i in v): continue
            mn=min(min(q.bb[2]-q.bb[0],q.bb[3]-q.bb[1]) for q in(Q[i] for i in v) if q.k=='pad'); U.append((n,klass(min(.4,max(.2,mn*.8))),0,[v]))
    return U
def write(fn):
    U=units(); L=[]; A=L.append; r=lambda v:repr(round(v,5)); A(f'{rt.W} {rt.H} {OX} {OY} {len(K)} '+' '.join(map(str,K))); A(str(len(Q)))
    for q in Q:
        ly=(1 if 1 in q.L else 0)|(2 if 2 in q.L else 0); ct=cv=.153; fl=1; net=nid[q.net] if q.net else -3
        if q.k=='npth': ct,cv,fl=.303,.303,2
        elif q.k=='pad': ct=cv=.158; fl=2 if q.hole else 1
        elif q.k=='trk':
            fl=0
        elif q.k=='via': fl=2
        A(f"{net} {ly} {int(q.poly)} {fl} {r(q.r)} {ct} {cv} {len(q.P)} "+' '.join(f'{r(x)} {r(y)}' for x,y in q.P))
    A('1'); A(str(len(ZONE))); [A(f'{len(z)} '+' '.join(f'{x} {y}' for x,y in z)) for z in ZONE]
    A(str(len(AREA))); [A(' '.join(map(str,a))) for a in AREA]
    A(str(len(U)))
    for n,k,z,g in U: A(f'{nid[n]} {k} {z} {len(g)} '+' '.join(f'{len(v)} '+' '.join(map(str,v)) for v in g))
    open(fn,'w').write('\n'.join(L)+'\n'); return U
def merge(src,dst):
    d=json.load(open(src)); bad=[nets[u['net']] for u in d['units'] if u['bad'] or not u['ok']]; print('충돌',bad,[(nets[d['units'][c[0]]['net']],c[1],c[2],c[3]) for c in d.get('cf',[])][:6]) if bad else None
    segs=list(R0['segs']); vias=list(R0['vias']); C=collections.defaultdict(list)
    for q in Q:
        if q.k=='pad' and q.net: C[q.net].append(q)
    for u in d['units']:
        n=nets[u['net']]; w=K[u['k']]*2
        for s in u['seg']:
            l=[1,2][s[0]]; P=[tuple(p) for p in s[1:]]; out=[P[0]]
            for a,b,c in zip(P,P[1:],P[2:]):
                if abs((b[0]-a[0])*(c[1]-b[1])-(b[1]-a[1])*(c[0]-b[0]))>1e-6: out.append(b)
            out.append(P[-1])
            for e in(0,-1):
                for q in C[n]:
                    if l in q.L and (rt.inside(out[e],q.P) if q.poly else math.dist(out[e],q.P[0])<q.r):
                        c=rt.mid(q)
                        if .01<math.dist(c,out[e])<.6: out.insert(0,c) if e==0 else out.append(c)
                        break
            segs+=[rt.seg(n,l,a,b,w) for a,b in zip(out,out[1:])]
        vias+=[rt.via(n,x,y) for x,y in u['via']]
    json.dump(dict(segs=segs,vias=vias),open(dst,'w'))
if __name__=='__main__':
    if sys.argv[1]=='in': U=write(sys.argv[2]); print('유닛',len(U),'GND',sum(u[2]>=0 for u in U))
    else: merge(*sys.argv[2:4])
