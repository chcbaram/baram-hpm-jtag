import json,os
d=json.load(open(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/build/drc.json'))
for g in d:
    print(g['name'],g['count'])
    if g['name']=='Connection Error': continue     # 배선 전에는 정상
    for s in g['list']:
        print(' ',s['name'],s['count'])
        for e in s['list']:
            x=e['explanation']['errData']; print('   ',e['obj1'].get('suffix','')[2:],e['obj2'].get('suffix','')[2:],e['obj1'].get('typeName'),e['obj2'].get('typeName'),round((x.get('minDistance') or 0)*.254,3),'<',round((x.get('clearance') or 0)*.254,3),e.get('layer'))
