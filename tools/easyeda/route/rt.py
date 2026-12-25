"""배선 공통: 보드 읽기, 형상, 거리, 그림. 좌표 mm, 왼쪽 위 원점, 아래 +y"""
import json,math,os,collections
B=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/build/'; m=.0254; W,H,RC=70,50,2
# 비도금 홀(부품 좌표 mm, 아래 +y, 회전 전, 반지름)
NPTH={'USB1':[(-2.89,-1.235,.35),(2.89,-1.235,.35)],'SW1':[(-1.5,.555,.45),(1.5,.555,.45)]}
def sd(a,b,c,d):
    def pt(p,a,b):
        dx,dy=b[0]-a[0],b[1]-a[1]; L=dx*dx+dy*dy; k=0 if L==0 else max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/L)); return math.hypot(p[0]-a[0]-k*dx,p[1]-a[1]-k*dy)
    o=lambda p,q,r:(q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])
    if o(a,b,c)*o(a,b,d)<0 and o(c,d,a)*o(c,d,b)<0: return 0
    return min(pt(a,c,d),pt(b,c,d),pt(c,a,b),pt(d,a,b))
def inside(p,P):
    r=False
    for i in range(len(P)):
        (x0,y0),(x1,y1)=P[i-1],P[i]
        if (y0>p[1])!=(y1>p[1]) and p[0]<(x1-x0)*(p[1]-y0)/(y1-y0)+x0: r=not r
    return r
class S:
    def __init__(s,kind,net,L,P,r,poly=False,name='',hole=0):
        s.k,s.net,s.L,s.P,s.r,s.poly,s.name,s.hole=kind,net,L,P,r,poly,name,hole; xs=[p[0] for p in P]; ys=[p[1] for p in P]; s.bb=(min(xs)-r,min(ys)-r,max(xs)+r,max(ys)+r)
def near(a,b,g): return a.bb[0]-b.bb[2]<g and b.bb[0]-a.bb[2]<g and a.bb[1]-b.bb[3]<g and b.bb[1]-a.bb[3]<g
def dist(a,b):
    if a.poly and inside(b.P[0],a.P) or b.poly and inside(a.P[0],b.P): return -1
    E=lambda s:[(s.P[i-1],s.P[i]) for i in range(len(s.P))] if s.poly else list(zip(s.P,s.P[1:])) or [(s.P[0],s.P[0])]
    return min(sd(*e,*f) for e in E(a) for f in E(b))-a.r-b.r
mid=lambda q:(sum(p[0] for p in q.P)/len(q.P),sum(p[1] for p in q.P)/len(q.P))
def board(f='route_board.json'): return json.load(open(B+f))
def pads(b):
    ref={c['id']:c for c in b['comps']}; out=[]
    for p in b['pads']:
        n=next((n for n in range(len(p['id'])-1,0,-1) if p['id'][:n] in ref),0); des=ref[p['id'][:n]]['des'] if n else 'MH'
        w,h=p['raw'][1],p['raw'][2] if len(p['raw'])>2 else p['raw'][1]; hd=0
        if p['layer']==12:
            if p['raw'][0] in('ELLIPSE','OVAL') and w<6: w/=m      # 첫 치수만 mm 로 읽힌다
            hd=max(v for v in p['holeRaw'][1:3] if v)*m
        a=math.radians(p['rot']); x,y=p['x']*m,-p['y']*m; w,h=w*m/2,h*m/2; f=lambda u,v:(x+u*math.cos(a)-v*math.sin(a),y-(u*math.sin(a)+v*math.cos(a))); L={1,2} if p['layer']==12 else {p['layer']}; nm=des+'.'+p['num']
        if p['raw'][0]=='RECT': q=S('pad',p['net'],L,[f(-w,-h),f(w,-h),f(w,h),f(-w,h)],0,True,nm,hd)
        else: r=min(w,h); q=S('pad',p['net'],L,[f(-(w-r),-(h-r)),f(w-r,h-r)] if abs(w-h)>1e-3 else [(x,y)],r,False,nm,hd)
        out.append(q)
    for c in b['comps']:
        for x,y,r in NPTH.get(c['des'],[]):
            a=math.radians(c['angle']); X,Y=c['x']*m,-c['y']*m; ca,sa=math.cos(a),math.sin(a); out.append(S('npth','',{1,2},[(X+x*ca+y*sa,Y-x*sa+y*ca)],r,False,c['des']+'.H',2*r))
    return out
def tracks(L): return [S('trk',t['net'],{t['layer']},[(t['x1']*m,-t['y1']*m),(t['x2']*m,-t['y2']*m)],t['w']*m/2,False,'t') for t in L]
def vias(L): return [S('via',v['net'],{1,2},[(v['x']*m,-v['y']*m)],v['d']*m/2,False,'v',v['h']*m) for v in L]
def seg(net,l,a,b,w): return dict(net=net,layer=l,x1=round(a[0]/m,3),y1=round(-a[1]/m,3),x2=round(b[0]/m,3),y2=round(-b[1]/m,3),w=round(w/m,3))
def via(net,x,y,d=.61,h=.305): return dict(net=net,x=round(x/m,3),y=round(-y/m,3),d=round(d/m,3),h=round(h/m,3))
def shapes(R,b=None): b=b or board(); return pads(b)+tracks(R['segs'])+vias(R['vias'])
def draw(R,out,bx=(0,0,W,H),k=30,names=True,b=None):
    from PIL import Image,ImageDraw,ImageChops,ImageFont
    Q=shapes(R,b); size=(int((bx[2]-bx[0])*k),int((bx[3]-bx[1])*k)); im=Image.new('RGB',size,(12,12,14)); f=lambda p:((p[0]-bx[0])*k,(p[1]-bx[1])*k)
    for l,col,tcol in((2,(0,40,110),(40,90,255)),(1,(150,30,20),(230,60,40))):
        o=Image.new('RGB',size,(0,0,0)); d=ImageDraw.Draw(o)
        for q in Q:
            if l not in q.L or q.k in('via','npth'): continue
            c=col if q.k=='pad' else tcol; P=[f(p) for p in q.P]; w=q.r*k
            if q.poly: d.polygon(P,fill=c)
            else:
                if len(P)>1: d.line(P,fill=c,width=max(1,int(w*2)))
                for x,y in P: d.ellipse((x-w,y-w,x+w,y+w),fill=c)
        im=ImageChops.add(im,o)
    d=ImageDraw.Draw(im); F=ImageFont.load_default(max(9,int(k*.32)))
    for q in Q:
        if q.k in('via','npth'): x,y=f(q.P[0]); w=q.r*k; d.ellipse((x-w,y-w,x+w,y+w),fill=(170,170,170) if q.k=='via' else (70,70,70)); w=q.hole/2*k; d.ellipse((x-w,y-w,x+w,y+w),fill=(0,0,0))
        if names and q.k=='pad': d.text(f(mid(q)),q.name,fill='white',font=F,anchor='mm')
    im.save(out)
if __name__=='__main__':
    import sys; a=sys.argv; R=json.load(open(a[1])); bx=[float(v) for v in a[3:7]] if len(a)>6 else (0,0,W,H); draw(R,a[2],bx,float(a[7]) if len(a)>7 else 30)
