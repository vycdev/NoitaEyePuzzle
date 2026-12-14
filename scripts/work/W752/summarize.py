"""Reconcile disjoint W752 cover sets independently of the driver."""
from pathlib import Path
import csv, hashlib, json
from collections import Counter
import sys
from rebuild import G,O

def record(name,d):
    (O/(name+'.json')).write_text(json.dumps(d,indent=2)+'\n')

def data(name):
    return json.loads((O/(name+'.json')).read_text())

def fields(line):
    a=line.split()
    assert len(a)%2==0
    return {k:(float(v) if k=='cpu' else int(v)) for k,v in zip(a[::2],a[1::2])}

def experiments():
    tests={}
    for i,tag in [('', 'cycle'),('4','time'),('5','deep'),('6','reader'),('7','physical')]:
        t=fields((G/f'tiny{i}.log').read_text())
        lines=(G/f'controls{i}.log').read_text().splitlines()
        assert len(lines)==18 and t['feasible']==43392
        rows=[]
        for i,s in enumerate(lines[2:]):
            parts=s.split()
            r=dict(zip(lines[1].split(),[*map(int,parts[:-1]),float(parts[-1])]))
            assert r['packet']==i and r['events']==1044 and r['wraps']==9 and r['zero'] and r['full']
            r['language']='EN' if i<8 else 'FI'
            if r['short_splits']<0:r['short_splits']=None
            rows.append(r)
        tests[tag]=dict(tiny=t,rectangle=fields(lines[0]),plants=rows)
    tests['arithmetic']=fields((G/'math.log').read_text())
    tests['development']=['unrestricted time search halted on prefix 0 without status',
                          'depth eight before restart halted on prefix 10 at 20000 splits']
    record('controls',tests)
    d={}
    for name in ['core','cycles','minimal']:
        lines=(G/f'{name}.log').read_text().splitlines()
        d[name]=[fields(line) if name!='cycles' or i==len(lines)-1 else
                 dict(scope=line.split()[0],**fields(line.split(' ',1)[1])) for i,line in enumerate(lines)]
    d['root_tests']={s.split()[0]:fields(s.split(' ',1)[1]) for s in (G/'roots.log').read_text().splitlines()}
    record('obstruction',d)

def cover(passes):
    full=set()
    settings=[]
    for b,line in enumerate((G/'phases').read_text().splitlines()[1:]):
        dr,step,lo,setting,n,*phases=map(int,line.split())
        assert len(phases)==n
        settings.append((dr,step,lo,1+2*(setting//2),setting%2))
        full.update((b,t) for t in phases)
    assert len(full)==95382
    seen={}
    for line in (G/'pair.log').read_text().splitlines()[:-1]:
        b,l,h,tags,*_=line.split()
        assert len(tags)==int(h)-int(l)+1
        for t,tag in enumerate(tags,int(l)):
            k=(int(b),t)
            assert k in full and k not in seen
            seen[k]=tag
    assert set(seen)==full and Counter(seen.values())==Counter({'G':51036,'S':391,'?':43955})
    unresolved={k for k in full if seen[k]=='?'}
    groups={}
    for s in (G/'priority').read_text().splitlines():
        b,l,h=map(int,s.split())
        assert (b,l-1) not in unresolved and (b,h+1) not in unresolved
        group={(b,t) for t in range(l,h+1)}
        assert group<=unresolved
        groups[b,l,h]=group
    assert len(groups)==1062 and sum(map(len,groups.values()))==43955
    assert set.union(*groups.values())==unresolved
    intervals=list(groups)
    assert intervals[0]==(24,338790,338790)
    assert intervals[1:]==sorted(intervals[1:],key=lambda x:(x[2]-x[1],x[0],x[1]))
    spent=Counter()
    summary=[]
    for p in range(passes):
        rows=list(csv.DictReader((O/f'pass{p}.csv').open()))
        cfg=data(f'pass{p}')
        assert len(rows)==cfg['intervals'] and not cfg['verified']
        order=[x for x in groups if spent[x]<200000]
        total=Counter()
        for i,r in enumerate(rows):
            key=tuple(map(int,[r['block'],r['lo'],r['hi']]))
            assert order[i]==key
            spent[key]+=int(r['splits'])
            assert spent[key]<=200000 and int(r['splits'])<=cfg['limit']
            if r['status']=='no':
                assert int(r['leaves'])==int(r['splits'])-int(r.get('abandoned',0))+1
                assert int(r['leaves'])==int(r['trie_empty'])+int(r['graph_empty'])
                assert int(r['audits'])>=83 and int(r['audits'])%83==0
                total['intervals']+=1
                total['excluded']+=len(groups[key])
                total['max_checked_splits']=max(total['max_checked_splits'],int(r['splits']))
                for name in ['leaves','audits','graph_empty','matrix_empty']:
                    total[name]+=int(r[name])
                unresolved-=groups.pop(key)
            else:
                assert r['status'] in ['cap','time']
        assert cfg['new_no']==total['excluded'] and len(unresolved)==cfg['unknown']
        assert sum(spent.values())==cfg['total_splits']
        summary.append(dict(total,source=f'pass{p}',cpu=cfg['cpu'],audit_cpu=cfg['audit_cpu'],
                            attempts=len(rows),splits=cfg['splits'],unknown=len(unresolved)))
    with (O/'unresolved.csv').open('w') as f:
        print('block,lo,hi,starts,all_splits,direction,step,bank_lo,frame,preload',file=f)
        for k,r in groups.items():print(*k,len(r),spent[k],*settings[k[0]],sep=',',file=f)
    def cell(b):
        dr,step,lo,frame,preload=settings[b]
        return dr,frame,preload
    shared=Counter(cell(b) for b,t in full)
    initial=Counter(cell(b) for (b,t),tag in seen.items() if tag=='?')
    left=Counter(cell(b) for b,t in unresolved)
    assert len(shared)==8
    with (O/'cells.csv').open('w') as f:
        print('direction,frame,preload,shared,prior_exclusions,additive_exclusions,unknown',file=f)
        for k in sorted(shared):
            print(*k,shared[k],shared[k]-initial[k],initial[k]-left[k],left[k],sep=',',file=f)
    totals={k:sum(r[k] for r in summary if k in r) for k in
            ['intervals','excluded','leaves','audits','cpu','audit_cpu','splits']}
    totals.update(initially_excluded=51427,all_excluded=len(full)-len(unresolved),
                  unknown=len(unresolved),unknown_intervals=len(groups),
                  largest_cumulative_splits=max(spent.values()))
    assert totals['all_excluded']==51427+totals['excluded']
    assert totals['intervals']+len(groups)==1062
    extra=fields((G/'minimal.log').read_text())['all_splits']
    assert spent[intervals[0]]+extra<=200000
    totals['first_start_diagnostic_splits']=extra
    totals['max_including_diagnostic']=max(spent[intervals[0]]+extra,max(spent.values()))
    print(totals)
    record('coverage',dict(passes=summary,totals=totals))

def manifest():
    names=['roots.log','order','phases','priority','pair.log','paircheck.log','math.log','minimal.log','cycles.log','core.log']
    for i in ['', '4','5','6','7']:names.extend(['tiny'+i+'.log','controls'+i+'.log'])
    for file in ('controls2.log','controls3.log','tiny2.log'):
        if (G/file).exists():names.append(file)
    with (O/'generated.tsv').open('w') as f:
        print('file','bytes','sha256',sep='\t',file=f)
        for name in names:
            d=(G/name).read_bytes()
            print(name,len(d),hashlib.sha256(d).hexdigest(),sep='\t',file=f)
    sizes=[p.stat().st_size for p in O.iterdir() if p.is_file()]
    assert max(sizes)<2**20 and sum(sizes)<5*2**20
    print('result bytes',sum(sizes),'max',max(sizes))

if __name__=='__main__':
    experiments()
    cover(int(sys.argv[1]))
    manifest()
