"""간격·연결·외곽 검사와 GND 동박 채움 계산(양면). python3 route/check.py <배선.json> [그림.png]"""
import json,math,sys,os,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import rt
CL=lambda a,b:.2995 if 'npth' in(a.k,b.k) else .1019 if a.k==b.k=='trk' else .1519
K=20                                                  # 동박 계산 격자: 1 mm 당 칸
def run(R,b=None):
    Q=rt.shapes(R,b); G=collections.defaultdict(list); bad=[]; par=list(range(len(Q)))
    for i,q in enumerate(Q):
        for gx in range(int(q.bb[0]//2),int(q.bb[2]//2)+1):
            for gy in range(int(q.bb[1]//2),int(q.bb[3]//2)+1): G[gx,gy].append(i)
    def fd(i):
        while par[i]!=i: par[i]=par[par[i]]; i=par[i]
        return i
    seen=set()
    for c in G.values():
        for ii,i in enumerate(c):
            for j in c[ii+1:]:
                if (i,j) in seen: continue
                seen.add((i,j)); a,q=Q[i],Q[j]
                if a.hole and q.hole and (a.k,q.k)!=('pad','pad') and rt.near(a,q,.5):
                    h=math.dist(rt.mid(a),rt.mid(q))-a.hole/2-q.hole/2
                    if h<.299 and h>-.29: bad.append(('구멍간격',round(h,3),a,q))
                if not a.L&q.L or not rt.near(a,q,.32): continue
                d=rt.dist(a,q)
                if a.net and a.net==q.net:
                    if d<=.001: par[fd(i)]=fd(j)
                elif not(a.k in('pad','npth') and q.k in('pad','npth')) and d<CL(a,q): bad.append(('간격',round(d,3),a,q))
    for q in Q:
        if q.k in('trk','via') and (q.bb[0]<.29 or q.bb[1]<.29 or q.bb[2]>rt.W-.29 or q.bb[3]>rt.H-.29): bad.append(('외곽',0,q,q))
    return Q,par,fd,bad
def pour(Q,par,fd,net='GND',clr=.254,lw=.127,png=None):
    """양면 GND 동박을 채워 연결을 합친다. 돌려주는 값: 층마다 조각 넓이"""
    import numpy as np; from scipy import ndimage as nd; from PIL import Image,ImageDraw
    w,h=int(rt.W*K),int(rt.H*K); info={}; pics={}
    for l in(1,2):
        ob=Image.new('1',(w,h),0); o=ImageDraw.Draw(ob)
        for q in Q:
            if l not in q.L or q.net==net and q.k!='pad': continue          # GND 패드도 둘레를 띄우고 십자 살로 잇는다
            r=(q.r+(.3 if q.k=='npth' else clr))*K; P=[(x*K,y*K) for x,y in q.P]
            if q.poly: o.polygon(P,fill=1)
            if len(P)>1: o.line(P+(P[:2] if q.poly else []),fill=1,width=max(1,int(2*r)))
            for x,y in P: o.ellipse((x-r,y-r,x+r,y+r),fill=1)
        a=~np.array(ob); e=int(.3*K); a[:e]=a[-e:]=False; a[:,:e]=a[:,-e:]=False
        a=nd.distance_transform_edt(a)/K>.13      # EasyEDA 는 0.2 mm 보다 좁은 목을 채우지 않는다. 조금 더 엄격하게 본다
        lab,n=nd.label(a); F=collections.defaultdict(list)
        for i,q in enumerate(Q):
            if q.net!=net or l not in q.L or q.k=='trk': continue
            if q.k=='pad':
                (x,y),hx,hy=rt.mid(q),(q.bb[2]-q.bb[0])/2,(q.bb[3]-q.bb[1])/2; z=set()
                for ux,uy in((1,0),(-1,0),(0,1),(0,-1)):
                    for g in(clr+.15,clr+.2):
                        i_,j_=int((x+ux*(hx+g))*K),int((y+uy*(hy+g))*K)
                        if 0<=j_<h and 0<=i_<w and lab[j_,i_]: z.add(int(lab[j_,i_]))
                for t in z: F[t].append(i)
                continue
            x0,y0,x1,y1=[int(t*K) for t in(q.bb[0]-.1,q.bb[1]-.1,q.bb[2]+.1,q.bb[3]+.1)]; z=lab[max(0,y0):y1+1,max(0,x0):x1+1]; z=z[z>0]
            for t in set(z.tolist()): F[t].append(i)
        for v in F.values():
            for i in v[1:]: par[fd(v[0])]=fd(i)
        size=np.bincount(lab.ravel())/K/K; info[l]=sorted(((round(float(size[t]),1),len(F.get(t,[]))) for t in range(1,n+1)),reverse=True); pics[l]=(lab,{t for t in F})
    pour.pics=pics
    if png:
        im=np.zeros((h,w*2,3),np.uint8)
        for n_,l in enumerate((1,2)):
            lab,ok=pics[l]; big=int(np.bincount(lab.ravel())[1:].argmax())+1; z=im[:,n_*w:(n_+1)*w]; z[lab>0]=(150,120,40); z[np.isin(lab,list(ok))]=(60,140,200); z[lab==big]=(40,110,60)
            for q in Q:
                if q.k in('via',) : x,y=[int(t*K) for t in q.P[0]]; z[y-3:y+4,x-3:x+4]=(255,255,255) if q.net==net else (150,150,150)
        Image.fromarray(im).save(png)
    return info
def groups(Q,fd):
    comp=collections.defaultdict(lambda:collections.defaultdict(list))
    for i,q in enumerate(Q):
        if q.net and q.k=='pad': comp[q.net][fd(i)].append(q.name)
    return {n:list(g.values()) for n,g in comp.items() if len(g)>1}
def report(R,png=None,openok=False,quiet=False):
    Q,par,fd,bad=run(R); info=pour(Q,par,fd,png=png); op=groups(Q,fd); root={fd(i) for i,q in enumerate(Q) if q.k=='pad'}; loose=[q for i,q in enumerate(Q) if q.k in('trk','via') and fd(i) not in root]
    if not quiet:
        for k,d,a,b in bad[:30]: print(k,d,a.net or '-',a.k,a.name,tuple(round(v,2) for v in a.P[0]),'|',b.net or '-',b.k,b.name,tuple(round(v,2) for v in b.P[0]))
        if not openok:
            for n,v in op.items(): print('열림',n,[g[:4] for g in sorted(v,key=len)[:-1]][:8],'/ 본체에서 떨어짐')
        print('선',len(R['segs']),'비아',len(R['vias']),'위반',len(bad),'열린 넷',len(op),'떠 있는 조각',len(loose),[(q.net,q.k,tuple(round(v,2) for v in q.P[0])) for q in loose[:5]]); print('동박 조각(넓이, 닿은 GND 수)',{l:v[:6] for l,v in info.items()})
    return bad,op,loose,info
if __name__=='__main__': report(json.load(open(sys.argv[1])),sys.argv[2] if len(sys.argv)>2 else None)
