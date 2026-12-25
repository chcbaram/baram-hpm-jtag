"""GND 스티칭 비아: 위층의 떠 있는 동박 조각을 아래 GND 면에 잇고, 넓은 곳에 고르게 더한다. python3 route/stitch.py <in.json> <out.json>"""
import json,math,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import rt,check
import numpy as np; from scipy import ndimage as nd
R=json.load(open(sys.argv[1])); Q,par,fd,bad=check.run(R); check.pour(Q,par,fd); K=check.K; lt,gt=check.pour.pics[1]; lb,gb=check.pour.pics[2]
main=int(np.bincount(lb.ravel())[1:].argmax())+1; D=nd.distance_transform_edt(lb==main)/K; T=nd.distance_transform_edt(lt>0)/K; out=[]
holes=[(rt.mid(q),q.hole) for q in Q if q.hole]; smd=[q for q in Q if q.k=='pad']
def ok(x,y,gap):
    if not(.8<x<rt.W-.8 and .8<y<rt.H-.8): return False
    v=rt.S('via','GND',{1,2},[(x,y)],.305)
    if any(rt.near(v,q,.16) and rt.dist(v,q)<.15 for q in smd): return False
    if any(math.dist((x,y),p)<.1525+h/2+.35 for p,h in holes): return False
    return all(math.dist((x,y),p)>gap for p in out)
def best(mask,gap,near=None):
    s=np.minimum(D,T)*mask; ys,xs=np.where(s>=.31)
    if near: o=sorted(zip(ys,xs),key=lambda p:math.dist((p[1]/K,p[0]/K),near)); o=o[::7][:400]
    else: i=np.argsort(-s[ys,xs])[::5][:600]; o=[(ys[j],xs[j]) for j in i]
    for y,x in o:
        if ok(x/K,y/K,gap): return round(x/K,2),round(y/K,2)
n=np.bincount(lt.ravel())/K/K
for t in range(1,len(n)):                                 # 떠 있는 조각: 25 mm² 마다 하나
    if t in gt or n[t]<1: continue
    for _ in range(1+int(n[t]//25)):
        p=best(lt==t,3); 
        if p: out.append(p)
isl=len(out); G=[rt.mid(q) for q in Q if q.k=='via' and q.net=='GND']
for j in range(7):                                        # 넓은 곳: 8 mm 격자, 가까이에 GND 비아가 없을 때만
    for i in range(9):
        c=(3+i*8,2+j*7.6)
        if any(math.dist(c,g)<4 for g in G+out): continue
        p=best((lt>0),3,c)
        if p and math.dist(p,c)<3: out.append(p)
R['vias']+=[rt.via('GND',x,y) for x,y in out]; json.dump(R,open(sys.argv[2],'w')); print('섬',isl,'격자',len(out)-isl)
