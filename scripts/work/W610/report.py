import csv,json,hashlib,statistics
from pathlib import Path
O=Path('results/work/W610')
D=Path('generated/work_W610')
def read(name,n):
    with (O/(name+'.tsv')).open() as f:
        lines=csv.reader(f,delimiter='\t')
        next(lines)
        result={tuple(map(int,row[:n])):list(map(int,row[n:])) for row in lines}
    return result
dist=read('distance',3)
drift=read('drift',3)
cap=read('capacity',2)
cal=read('calibrate',4)
assert (len(dist),len(cap),len(cal))==(162,18,199*14)
print('trials',sum(a[0] for a in dist.values()),sum(a[0] for a in drift.values()))
for h in range(2):
    print('capacity totals',list(map(sum,zip(*(cap[h,p] for p in range(9))))))
    for p in range(9):
        n,v,k,*_=dist[h,8,p]
        assert cap[h,p][0]==(k if v==0 else 0)
        assert drift[h,p,0][:3]==dist[h,7,p][:3]
        assert min(row[-1] for (b,q,g),row in drift.items() if h==b and p==q)==2
        for d in range(7):
            assert cal[0,0,h,d][p]==dist[h,d,p][1]
    print('distances',[sum(dist[h,d,p][1] for p in range(9)) for d in range(9)])
def score(l,n):
    gains=[];absolute=[]
    for h in range(2):
        for d in range(1,7):
            u=cal[l,n,h,d][-1]
            gains.append(cal[l,n,h,0][-1]-u)
            absolute.append(u)
    return max(gains),min(absolute)
obs=score(0,0)
stats={'observed':obs}
for arm in ['N','line']:
    vals=[score(0,i) if arm=='N' else score(i,0) for i in range(1,100)]
    def describe(z,j):
        return dict(low=min(z),median=statistics.median(z),high=max(z),
                    inclusive=sum((x>=obs[j]) if j==0 else (x<=obs[j]) for x in z))
    stats[arm]=[describe(z,j) for j,z in enumerate(zip(*vals))]
print(stats)
(O/'reference.json').write_text(json.dumps(stats,indent=2)+'\n')
def sha(p):
    return [p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest()]
manifest={k:sha(D/k) for k in ('packets','books','alt','plants','transforms','hits','miss','line','tokens','bounds','head')}
(O/'bulk.json').write_text(json.dumps(manifest,indent=2)+'\n')
# Cross-check independent screens and verify the word/line erasure witnesses
# against backward-indexed text in Python.
from prepare610 import books,transform,prior
order=read('path',3)
units=read('units',3)
boundary=read('boundary',6)
stress=read('stress',2)
assert (len(order),len(units),len(boundary),len(stress))==(144,36,288,14)
assert sum(v[0] for v in stress.values())==1386
chart,targets=prior.eyes()
for h,(_,runs) in enumerate(books()):
    for p,y in enumerate(targets):
        assert boundary[0,h,0,0,0,p]==dist[h,7,p]
        assert order[h,7,p][0]<=min(order[h,d,p][0] for d in range(7))
        for unit in (0,1):
            best,r,a,lost=units[h,unit,p]
            assert bin(lost).count('1')==best
            run=runs[r-1]
            x,_,_=transform(run,1,0)
            z,_,_=transform(run,2,0)
            ids=[];t=0
            for i,line in enumerate(run):
                for w in line:
                    ids.extend([i if unit else t]*len(w));t+=1
            keep={}
            for j,label in enumerate(y,a):
                if (lost>>(ids[j]-ids[a]))&1:continue
                allowed={x[j],z[j]}
                keep[label]=keep.get(label,allowed)&allowed
            assert all(keep.values())
print('boundary windows',sum(v[0] for v in boundary.values()))
assert all(v[0]>0 for v in order.values())
print('alignment statuses: 0 exhausted, 1 compatible, 2 node cap, 3 elapsed cap')
for method in ('align','conditional'):
    rows=read(method,4)
    for k in (5,6):
        vals=[row for key,row in rows.items() if key[0]==k]
        if vals:print(method,k,'nodes',sum(v[2] for v in vals),'statuses',[sum(v[1]==s for v in vals) for s in range(4)])
# Count completed directions without combining partial intervals across caps.
assert min(min(row[:9]) for row in cal.values())==20
first=read('align',4)
second=read('conditional',4)
independent=read('memo',3)
extra={name:read(name,3) for name in ('tail','resume','replay')}
for name,rows in extra.items():
    print(name,len(rows),'directions',sum(r[2] for r in rows.values()),'visits')
complete_six=[]
def state(row):
    if row is None:return '-'
    done,status=row[:2]
    if status==0:assert done==50
    return ['excluded','compatible','node cap','time cap'][status]
with (O/'coverage.tsv').open('w') as f:
    w=csv.writer(f,delimiter='\t',lineterminator='\n')
    w.writerow(['language','panel','direction','five','five_conditional','six_conditional','six_memo',*extra])
    for h in range(2):
        for p in range(9):
            observed=set();directions=0
            for r in range(2):
                key=h,p,r
                small=state(first.get((5,*key))),state(second.get((5,*key)))
                assert 'excluded' in small and 'compatible' not in small
                large=state(second.get((6,*key))),state(independent.get(key))
                large+=tuple(state(e.get(key)) for e in extra.values())
                observed.update(large)
                directions+=int('excluded' in large)
                w.writerow([('EN','FI')[h],prior.names[p],('forward','reverse')[r],*small,*large])
            assert not {'excluded','compatible'}<=observed
            if directions==2:complete_six.append((h,prior.names[p]))
print('six-edit exclusions with both directions',complete_six)
assert sum(f.stat().st_size for f in O.iterdir() if f.is_file())<5*1024**2
assert all(f.stat().st_size<1024**2 for f in O.iterdir() if f.is_file())
