import json,os,re
B=os.path.dirname(os.path.abspath(__file__)); OUT=B+'/build'
GEO={k:[tuple(p) for p in v] for k,v in json.load(open(B+'/geo.json')).items()}   # 심볼 핀 좌표 (EasyEDA 에서 읽은 것)
R10K,R100K,R1K,R33='C25744 C25741 C11702 C25105'.split()
C100N,C4U7,C10U,C22U,C12P='C307331 C23733 C19702 C45783 C1547'.split()
def rot(x,y,r,m):
    x,y={0:(x,y),90:(-y,x),180:(-x,-y),270:(y,-x)}[r]
    return (-x if m else x),y
_n={}
def nref(k):
    _n[k]=_n.get(k,0)+1; return f'{k}{_n[k]}'
class Comp:
    def __init__(s,pg,lcsc,ref,x,y,r=0,m=False,pins=None):
        s.pg,s.lcsc,s.ref,s.x,s.y,s.r,s.m=pg,lcsc,(ref if ref[-1].isdigit() else nref(ref)),x,y,r,m
        s.pins={}
        for n,nm,px,py in (pins or GEO[lcsc]):
            a,b=rot(px,py,r,m); s.pins[n]=(x+a,y+b,nm)
    def __call__(s,n): 
        n=str(n)
        if n in s.pins: return s.pins[n][:2]
        c=[v[:2] for v in s.pins.values() if v[2]==n]; assert len(c)==1,(s.ref,n,c); return c[0]
class Page:
    all=[]
    def __init__(s,name,uuid): s.name,s.uuid=name,uuid; s.c=[];s.w=[];s.f=[];s.p=[];s.n=[];s.t=[];Page.all.append(s)
    def comp(s,*a,**k): c=Comp(s,*a,**k); s.c.append(c); return c
    def wire(s,*pts,net=''):
        P=[pts[0]]
        for q in pts[1:]:
            if q==P[-1]: continue
            assert q[0]==P[-1][0] or q[1]==P[-1][1],('diag',s.name,P[-1],q); P.append(q)
        if len(P)>1: s.w.append((P,net))
    def pwr(s,net,x,y,r=0): s.f.append(('Power',net,x,y,r))
    def gnd(s,x,y,r=0,net='GND'): s.f.append(('Ground',net,x,y,r))
    def port(s,net,x,y,side): s.p.append((net,x,y,side))
    def nc(s,c,*pins):
        for n in pins:
            q=c(n); s.n.append((c.ref,next(k for k,v in c.pins.items() if v[:2]==q),*q))
    def text(s,x,y,t,size=12): s.t.append((x,y,t,size))
    # helpers
    def stub(s,pt,net,side,l=40):
        d=-l if side=='L' else l; s.wire(pt,(pt[0]+d,pt[1])); s.port(net,pt[0]+d,pt[1],side)
    def vcap(s,lcsc,ref,x,ytop,gnd=True,drop=10):
        c=s.comp(lcsc,ref,x,ytop-GEO[lcsc][1][2],270)
        if gnd: yb=c('2')[1]; s.wire(c('2'),(x,yb-drop)); s.gnd(x,yb-drop)
        return c
    def rail(s,y,xs):
        xs=sorted(set(xs))
        for a,b in zip(xs,xs[1:]): s.wire((a,y),(b,y))
    def pu(s,lcsc,x,y,net,side='R',l=40,v='+3V3'):
        '''풀업: 위 전원, 아래 노드(y)에서 포트'''
        r=s.comp(lcsc,'R',x,y+40,270); s.pwr(v,x,y+80); s.wire((x,y+80),r('1')); s.wire(r('2'),(x,y)); s.stub((x,y),net,side,l); return r
    def pd(s,lcsc,x,y,net,side='R',l=40,k='R'):
        '''풀다운/커패시터: 위 노드(y)에서 포트, 아래 GND(y-70)'''
        d=GEO[lcsc][1][2]; r=s.comp(lcsc,k,x,y-35 if d==15 else y-30,270); s.wire((x,y),r('1')); s.wire(r('2'),(x,y-70)); s.gnd(x,y-70); s.stub((x,y),net,side,l); return r
    def dec(s,v,x,y,parts,step=50,gy=None):
        '''전원 레일 + 커패시터 열. y=레일, gy=GND 높이'''
        gy=y-50 if gy is None else gy; xs=[x+i*step for i in range(len(parts))]
        s.pwr(v,xs[0],y+20); s.wire((xs[0],y+20),(xs[0],y)); s.rail(y,xs)
        for q,c in zip(xs,parts): s.vcap(c,'C',q,y,drop=y-40-gy)
    def keep(s,name,inside,skip=(),rename={}):
        '''원본(orig_dump.json)의 부품·선·포트 중 inside(x,y) 인 것을 그대로 가져온다'''
        q=json.load(open(B+'/orig_dump.json'))['sch'][name]; rn=lambda n: rename.get(n,n)
        for c in q['comps']:
            if c['ty']=='sheet' or not inside(c['x'],c['y']) or c.get('ref') in skip: continue
            if c['ty']=='part':
                k=Comp.__new__(Comp); k.pg,k.lcsc,k.ref,k.x,k.y,k.r,k.m=s,c.get('lcsc'),c['ref'],round(c['x']),round(c['y']),round(c['rot'])%360,bool(c['mir'])
                k.pins={p[0]:(round(p[2]),round(p[3]),p[1]) for p in c['pins']}; s.c.append(k)
                for p in c['pins']:
                    if p[4]: s.n.append((c['ref'],p[0],round(p[2]),round(p[3])))
            elif c['ty']=='netflag': s.f.append(('Ground' if c['net']=='GND' else 'Power',c['net'],round(c['x']),round(c['y']),round(c['rot'])%360))
            elif c['ty']=='netport': s.p.append((rn(c['net']),round(c['x']),round(c['y']),'R' if round(c['rot'])%360==180 else 'L'))
        for i,net,l in q['wires']:
            l=[round(z) for v in l for z in (v if isinstance(v,list) else [v])]
            for j in range(0,len(l)-3,4):
                a,b=(l[j],l[j+1]),(l[j+2],l[j+3])
                if a!=b and inside(*a) and inside(*b): s.w.append(([a,b],''))
# ---- connectivity from coordinates
def netlist(pages=None):
    pages=pages or Page.all; par={}
    def f(a):
        par.setdefault(a,a)
        while par[a]!=a: par[a]=par[par[a]];a=par[a]
        return a
    def u(a,b): par[f(a)]=f(b)
    names={}; pins=[]; err=[]
    for pg in pages:
        segs=[]; verts=set()
        for P,net in pg.w:
            for a,b in zip(P,P[1:]): segs.append((a,b)); u((pg.name,)+a,(pg.name,)+b)
            verts|={P[0],P[-1]}
            if net: names.setdefault((pg.name,)+P[0],set()).add(net)
        pts={}
        for c in pg.c:
            for n,(x,y,nm) in c.pins.items(): pts.setdefault((x,y),[]).append((c.ref,n)); pins.append((c.ref,n,(pg.name,x,y)))
        for t,net,x,y,r in pg.f: names.setdefault((pg.name,x,y),set()).add(net); pts.setdefault((x,y),[]).append(net)
        for net,x,y,sd in pg.p: names.setdefault((pg.name,x,y),set()).add(net); pts.setdefault((x,y),[]).append(net)
        ends=set(pts)|verts
        for (a,b) in segs:
            for q in ends:
                if q in(a,b): continue
                on=(a[0]==b[0]==q[0] and min(a[1],b[1])<q[1]<max(a[1],b[1])) or (a[1]==b[1]==q[1] and min(a[0],b[0])<q[0]<max(a[0],b[0]))
                if on: err.append((pg.name,'point on mid-segment',q,pts.get(q),a,b)); u((pg.name,)+q,(pg.name,)+a)
        allp=set(p for s_ in segs for p in s_)
        for q,v in pts.items():
            if q not in allp and len(v)==1 and not any((x,y)==q for _,_,x,y in pg.n): err.append((pg.name,'floating',q,v))
        deg={}
        for a,b in segs: 
            for q in(a,b): deg[q]=deg.get(q,0)+1
        for q,d in deg.items():
            if d==1 and q not in pts: err.append((pg.name,'dangling wire',q))
        for ref,n,x,y in pg.n:
            if (x,y) in allp: err.append((pg.name,'nc but wired',ref,n))
        # bbox overlap
        G=[(x,y) for t,net,x,y,r in pg.f if t=='Ground' and not r]
        for i,(x,y) in enumerate(G):
            for x2,y2 in G[i+1:]:
                if abs(x-x2)<=160 and 0<abs(y-y2)<45: err.append((pg.name,'GND height',(x,y),(x2,y2)))
        for t,net,x,y,r in pg.f:
            if not(10<x<1645 and 10<y<1150) or (x>930 and y<200): err.append((pg.name,'outside',net,x,y))
        for net,x,y,sd in pg.p:
            e=x-30-6*len(net) if sd=='L' else x+30+6*len(net)
            if not 14<e<1641: err.append((pg.name,'port text outside',net,x,y,e))
    root={}
    for k,v in names.items(): root.setdefault(f(k),set()).update(v)
    out={}; 
    for r,v in root.items():
        if len(v)>1: err.append(('SHORT',v,r))
    alias={}
    nets={};anon=0
    for ref,n,k in pins:
        r=f(k); nm=sorted(root[r])[0] if r in root else None
        nets.setdefault(nm if nm else ('$',r),[]).append((ref,n))
    return nets,err
def dump(pg,path):
    json.dump(dict(name=pg.name,uuid=pg.uuid,comps=[dict(lcsc=c.lcsc,ref=c.ref,x=c.x,y=c.y,r=c.r,m=c.m,nobom=getattr(c,'nobom',False),pins={k:v[:2] for k,v in c.pins.items()}) for c in pg.c ],
      wires=[dict(p=[z for q in P for z in q],net=n) for P,n in pg.w],flags=pg.f,ports=pg.p,nc=pg.n,texts=pg.t),open(path,'w'),ensure_ascii=False)
