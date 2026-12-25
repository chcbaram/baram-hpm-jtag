"""EasyEDA 에서 뽑은 원본(gerber.zip, 비아를 뺀 pads.zip, bom.csv, pos.csv)으로 JLCPCB 발주 파일을 만든다.
python3 pcb/production.py <원본 폴더> → hardware/production/. 원본 뽑는 법은 README '생산 파일'"""
import collections,csv,io,os,re,sys,zipfile
S=sys.argv[1]; H=os.path.dirname(os.path.abspath(__file__)); O=os.path.join(H,'../../../hardware/production/'); N='BARAM-HPM-JTAG_R1.0'; os.makedirs(O,exist_ok=True)
def drl(t):
    T={a:float(x) for a,x in re.findall(r'^(T\d+)C([\d.]+)',t,re.M)}; k=None; P=[]
    for l in t.splitlines():
        if re.fullmatch(r'T\d+',l): k=T[l]
        elif l.startswith('X'): P.append((k,l))
    return P
# 이 버전의 EasyEDA 는 비아 구멍을 PTH_Through 와 PTH_Through_Via 에 두 번 넣는다. PTH_Through 를 부품 구멍만 있는 것으로 바꾼다
A,B=zipfile.ZipFile(f'{S}/gerber.zip'),zipfile.ZipFile(f'{S}/pads.zip'); f='Drill_PTH_Through.DRL'; al,pd,vi=[collections.Counter(drl(Z.read(n).decode())) for Z,n in((A,f),(B,f),(A,'Drill_PTH_Through_Via.DRL'))]
assert al==pd+vi and not set(pd)&set(vi),'구멍 합이 맞지 않음'
with zipfile.ZipFile(f'{O}Gerber_{N}.zip','w',zipfile.ZIP_DEFLATED) as Z:
    for n in A.namelist():
        if n.startswith('Gerber_') or n.endswith('.DRL'): Z.writestr(n,B.read(f) if n==f else A.read(n))
R=lambda f:list(csv.DictReader(io.StringIO(open(f'{S}/{f}',encoding='utf-16').read()),delimiter='\t'))
b,p=R('bom.csv'),R('pos.csv'); mm=lambda v:'%.4f'%float(v.replace('mm',''))
x=sorted(d for r in b for d in r['Designator'].split(',')); NO={'H1','H2','H3','H4','H6'}      # 홀과 MCU JTAG 패드는 부품이 없다
y={r['Designator'] for r in p}; print('좌표에만 있는 것',sorted(y-set(x))); p=[r for r in p if r['Designator'] not in NO]
assert not NO&set(x),'BOM 에 없어야 할 것이 있음'; assert x==sorted(r['Designator'] for r in p),(set(x)^{r['Designator'] for r in p}); assert all(re.fullmatch(r'C\d+',r['Supplier Part']) for r in b),[r['Designator'] for r in b if not re.fullmatch(r'C\d+',r['Supplier Part'])]
def out(n,head,rows):
    with open(O+n,'w',newline='',encoding='utf-8-sig') as h: w=csv.writer(h); w.writerow(head); w.writerows(rows)
out(f'BOM_{N}.csv',['Comment','Designator','Footprint','JLCPCB Part #','Manufacturer Part','Quantity'],[[r['Comment'],r['Designator'],r['Footprint'],r['Supplier Part'],r['Manufacturer Part'],r['Quantity']] for r in b])
out(f'CPL_{N}.csv',['Designator','Mid X','Mid Y','Layer','Rotation'],[[r['Designator'],mm(r['Mid X']),mm(r['Mid Y']),{'T':'Top','B':'Bottom'}[r['Layer']],r['Rotation']] for r in p])
print('부품 구멍',sum(pd.values()),'비아',sum(vi.values()),'| BOM',len(b),'종',len(x),'개 | 좌표',len(p))
