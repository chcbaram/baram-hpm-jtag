"""실제로 채워진 동박(build/poured.json)을 읽는다. python3 route/poured.py <out.png> <층> x0 y0 x1 y1 배율 → 그림과 조각 목록"""
import json,math,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
U=.254; B=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/build/'
def flat(s):
    """[x,y,'L',x,y,…,'ARC',각도,x,y,…] → mm 점 목록"""
    P=[(s[0],s[1])]; i=2; mode='L'
    while i<len(s):
        if isinstance(s[i],str): mode=s[i]; i+=1; continue
        if mode=='L': P.append((s[i],s[i+1])); i+=2
        elif mode in('ARC','CARC'):
            a,x,y=s[i],s[i+1],s[i+2]; i+=3; x0,y0=P[-1]; t=math.radians(a); d=math.dist((x0,y0),(x,y))
            if d<1e-9 or abs(t)<1e-6: P.append((x,y)); continue
            h=d/2/math.tan(t/2); mx,my=(x0+x)/2,(y0+y)/2; ux,uy=(x-x0)/d,(y-y0)/d; cx,cy=mx-uy*h,my+ux*h; r0=math.atan2(y0-cy,x0-cx); R=math.dist((x0,y0),(cx,cy)); n=max(2,int(abs(a)/12))
            P+=[(cx+R*math.cos(r0+t*k/n),cy+R*math.sin(r0+t*k/n)) for k in range(1,n)]+[(x,y)]
        else: raise ValueError(mode)
    return [(x*U,-y*U) for x,y in P]
def load():
    d=json.load(open(B+'poured.json')); out=[]
    for pid,name,layer,net,lw,pr in d['pp']:
        for x in d['out']:
            if x['pour']==pid: out+=[dict(name=name,layer=layer,net=net,paths=[flat(p) for p in (f['path'] if isinstance(f['path'][0],list) else [f['path']])],fill=f['fill']) for f in x['fills']]
    return out
def ins(p,P):
    r=False; j=len(P)-1
    for i in range(len(P)):
        if (P[i][1]>p[1])!=(P[j][1]>p[1]) and p[0]<(P[j][0]-P[i][0])*(p[1]-P[i][1])/(P[j][1]-P[i][1])+P[i][0]: r=not r
        j=i
    return r
def area(P): return abs(sum(P[i-1][0]*P[i][1]-P[i][0]*P[i-1][1] for i in range(len(P))))/2
if __name__=='__main__':
    from PIL import Image,ImageDraw
    out,ly=sys.argv[1],int(sys.argv[2]); x0,y0,x1,y1,k=map(float,sys.argv[3:8]); F=[f for f in load() if f['layer']==ly]
    im=Image.new('RGB',(int((x1-x0)*k),int((y1-y0)*k)),(12,12,14)); d=ImageDraw.Draw(im); C={'GND':[(40,110,60),(120,200,80),(200,220,60)],'+3V3':[(150,60,50),(230,120,60),(250,190,90)],'+5V':[(120,100,30)]*3,'VDD_SOC':[(60,90,200),(120,170,250),(200,120,250)]}
    f=lambda p:((p[0]-x0)*k,(p[1]-y0)*k); cnt={}
    V=[v for v in json.load(open(B+'route_applied.json'))['vias']]
    for q in sorted(F,key=lambda q:-area(q['paths'][0])):
        i=cnt.get(q['net'],0); cnt[q['net']]=i+1
        d.polygon([f(p) for p in q['paths'][0]],fill=C[q['net']][min(i,2)])
        for h in q['paths'][1:]: d.polygon([f(p) for p in h],fill=(12,12,14))
        P=q['paths'][0]; vv=[(round(v[1]*.0254,2),round(-v[2]*.0254,2)) for v in V if v[0]==q['net']]; n=[v for v in vv if ins(v,P)]
        if i or q['net']!='GND': print(q['name'],i,'넓이 %.1f'%area(P),'범위',[round(g(p[a] for p in P),1) for g,a in((min,0),(min,1),(max,0),(max,1))],'비아',len(n),n[:4] if len(n)<9 else '')
    for v in V: x,y=f((v[1]*.0254,-v[2]*.0254)); d.ellipse((x-.1*k,y-.1*k,x+.1*k,y+.1*k),fill=(255,255,255) if v[0] in cnt else (130,130,130))
    im.save(out)
