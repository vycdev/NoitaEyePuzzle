from draws import *
import subprocess
from collections import Counter

cases=generate(sources()[0],'development',False)
lines=[]
for i,c in enumerate(cases):
    for a,b in running.PAIRS:
        lines.append(f'{i} {a} {b}')
        for row in c['plain']:
            lines.append(' '.join(map(str,[len(row)-1,*row[1:]])))
raw=subprocess.check_output([BULK/'forest'],text=True,input='\n'.join(lines)+'\n').splitlines()
cpu=float(raw.pop())
it=iter(raw)
data=read(OUT/'damage.json')
names='legal errors one late13 late26 late52 more less equal'.split()
groups={}
for r in data['detail']:
    i,a,b,ch=r[:4]
    if not ch:continue
    for m in range(15):
        stats=Counter(dict(zip(names,map(int,next(it).split()))))
        if not m:
            original=dict(zip(data['fields'],r))
            assert all(original[v]==stats[v] for v in names[:6])
            assert stats['more']+stats['less']+stats['equal']==stats['legal']
        for k in ('all',f'b{b}',f'case{i}'):
            groups.setdefault(f'{k}_{m}',Counter()).update(stats)
assert next(it,None) is None
for i in range(15):print(i,groups[f'all_{i}'])
write(OUT/'forest.json',dict(cpu=cpu,groups=groups))
