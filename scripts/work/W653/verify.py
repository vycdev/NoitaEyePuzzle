"""Read the compact certificates and replay their positive claims, independently
of the search code. Optionally compare to a fresh W653_REPLAY=1 run."""
from collections import Counter, defaultdict, deque
import csv
from fractions import Fraction
import itertools
import json
from pathlib import Path
import sys
import time

base=Path('results/work/W653')
reproduced=Path('generated/work_W653/reproduction')
names='E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()
counts=Counter()

def read(name,where=base):
    return json.loads((where/(name+'.json')).read_text())

def inputs():
    # Build ranks directly from CSV, and split holes using an explicit
    # per-clock eligibility array. Search code uses the JSON values.
    with open('data/derived/trigrams.csv') as f:
        rows=[r for r in csv.DictReader(f) if int(r['index'])>0]
    values=sorted({int(r['digits_base5'],5) for r in rows})
    assert len(values)==83
    body=[[] for _ in names]
    for r in rows:
        key=r['message'][0].upper()+r['message'][-1]
        tape=body[names.index(key)]
        assert len(tape)+1==int(r['index'])
        tape.append(values.index(int(r['value'])))
    assert all(tape[0]==66 for tape in body)
    eligible=[[j>=24 for j in range(len(x))] for x in body]
    atlas=json.load(open('results/eye_passage_context_atlas_20261029/ATLAS.json'))
    for pair in atlas['rows']:
        for name,(i,j) in zip(pair['bodies'],pair['coordinates']):
            eligible[names.index(name)][i:j]=[False]*(j-i)
    runs=[]
    for p,x in enumerate(body):
        a=0
        while a<len(x):
            if not eligible[p][a]:
                a+=1
                continue
            b=a+1
            while b<len(x) and eligible[p][b]:b+=1
            runs.append((p,a,x[a:b]))
            a=b
    return dict(body=[(p,0,x) for p,x in enumerate(body)],
                payload=[(p,1,x[1:]) for p,x in enumerate(body)],M=runs)

def arcs(x):
    loc=defaultdict(list)
    for i,v in enumerate(x):loc[v].append(i)
    return sorted((i,j,v) for v,ps in loc.items() for i,j in zip(ps,ps[1:]))

def replay(runs,s,route,mode='ordinary',exception=None):
    """Push actual (panel,open,close,sign) tickets. Recover the device at
    the later clock from that ticket, never from a fresh sign lookup."""
    assignment={int(k):v for k,v in route.items()}
    ticket=100
    peak=Counter()
    for p,a,x in runs:
        pop={}
        push={}
        lanes=defaultdict(deque)
        for u,(i,j,v) in enumerate(arcs(x)):
            tag=v
            if mode=='arc':tag=u
            if mode=='switch' and v==exception:
                tag=ticket
                ticket+=1
            if mode=='head' and i==0:tag=exception[p]
            if mode=='omit' and tag not in assignment:continue
            d=assignment[tag]
            t=(p,a+i,a+j,v)
            pop[j]=(d,t)
            push[i]=(d,t)
        for i in range(len(x)):
            if i in pop:
                d,t=pop[i]
                popped=lanes[d].pop() if d<s else lanes[d].popleft()
                assert popped==t
                counts['pops']+=1
            if i in push:
                d,t=push[i]
                lanes[d].append(t)
                peak[d]=max(peak[d],len(lanes[d]))
        assert not any(lanes.values())
    counts['routes']+=1
    return [peak[i] for i in range(max(assignment.values(),default=-1)+1)]

def positive(z,runs,s,q,mode='ordinary',exception=None):
    assert z.get('status','SAT') in ('SAT',1)
    assert all(0<=v<s+q for v in z['route'].values())
    n=counts['pops']
    peak=replay(runs,s,z['route'],mode,exception)
    if 'events' in z:
        assert z['events']==dict(peak=peak,pops=counts['pops']-n)
    return peak

def pairs(runs):
    seen=[Counter(),Counter()]
    for p,a,x in runs:
        for (i,j,v),(k,l,w) in itertools.combinations(arcs(x),2):
            if len({i,j,k,l})<4 or j<=k:continue
            key=frozenset((v,w))
            assert len(key)==2
            # Closing the newest ticket first is a queue violation.
            seen[l<j][key]+=1
    return seen

def clique(path,edges):
    assert all(frozenset(pair) in edges for pair in itertools.combinations(path,2))
    counts['cliques']+=1

def part(proof,runs,mode='ordinary'):
    for key,z in proof.items():
        s,q=map(int,key.split(','))
        if z['status']=='SAT':positive(z,runs,s,q,mode)
        else:
            assert z['status']=='UNSAT'
            if 'audit' in z:assert z['audit']['status']=='UNSAT'

def primary(name,runs):
    ed=pairs(runs)
    d=read('primary')[name]
    assert d['spans']==[[p,a,a+len(x)] for p,a,x in runs]
    assert list(map(len,ed))==d['edges']
    assert [sum(c.values()) for c in ed]==d['pairs']
    assert len(ed[0].keys()&ed[1].keys())==d['both']
    for i,label in enumerate(['stack','queue']):
        p=d[label]
        clique(p['clique']['path'],ed[i])
        k=p['upper']
        assert p['below']['status']=='UNSAT'
        positive(p['search'][str(k)],runs,k*(1-i),k*i)
    assert all(z['status']=='UNSAT' for z in d['mixed'])
    b=read('typed')[name]
    clique(b['common'],ed[0].keys()&ed[1].keys())
    part(b['steps'],runs)
    for s,q in b['minimal']:assert b['steps'][f'{s},{q}']['status']=='SAT'
    for s,q in b['maximal']:
        assert b['steps'][f'{s},{q}']['status']==read('partition')[name][f'{s},{q}']['status']=='UNSAT'
    for s in range(d['stack']['upper']+1):
        for q in range(d['queue']['upper']+1):
            yes=any(u<=s and v<=q for u,v in b['minimal'])
            no=any(u>=s and v>=q for u,v in b['maximal'])
            assert yes!=no
            counts['splits']+=1
    loc=read('local')[name]
    for i,v in loc['panels'].items():
        part(v['proof'],[r for r in runs if r[0]==int(i)])
    for m in loc['maximal']:
        positive(loc['proofs'][str(m)],[r for r in runs if m>>r[0]&1],2,2)
    for mask in range(1,512):
        assert any(mask&m==mask for m in loc['maximal'])!=any(mask&m==m for m in loc['minimal'])
    if name=='M':
        for r,v in zip(runs,loc['spans']):part(v['proof'],[r])
        c=read('cores')
        for t,bank in enumerate(c['edges']):
            for v,w,p,i,j,k,l in bank:
                _,a,x=next(r for r in runs if r[0]==p and r[1]<=i<r[1]+len(r[2]))
                ids={x[i-a],x[j-a]}
                assert ids=={v,w} and i<j<min(k,l) and (k>l)==t
                for u,end in ((i,k),(j,l)):
                    assert x.index(x[u-a],u-a+1)+a==end
                counts['quadruples']+=1
    for r,p in zip(runs,read('arcs')[name]):part(p['proof'],[r],'arc')
    for fn in ('omit','cover'):
        z=read(fn)[name]
        assert z['complete'] and len(z['route'])==z['size']
        positive(z,runs,2,2,'omit')
    assert read('omit')[name]['size']==read('cover')[name]['size']
    dep=read('depth')[name]
    clique(dep['clique'],ed[0].keys()|ed[1].keys())
    for key,z in dep['tests'].items():
        s,q,h=map(int,key.split(','))
        if z['status']=='SAT':
            assert max(positive(z,runs,s,q))<=h
        else:assert z['status']==z['audit']['status']=='UNSAT'
    ch=read('charge')[name]
    audit=read('charge_audit')[name]
    assert ch['best']==audit['best']
    assert sorted((z['s'],z['q']) for z in audit['tests'])==sorted(tuple(p) for p in b['minimal'] if sum(p)==min(map(sum,b['minimal'])))
    assert all(z['status']=='UNSAT' and z['below']==ch['best'] for z in audit['tests'])
    for z in ch['tests']:
        if z['status']=='SAT':assert sum(positive(z,runs,z['s'],z['q']))==z['cost']
    assert any(z.get('cost')==ch['best'] for z in ch['tests'])
    if name=='M':
        w=read('residual')['M'][-1]
        assert sum(positive(w,runs,w['s'],w['q']))==dep['peak']
    else:
        w=read('packing')['body']['proofs'][-1]
        assert sum(replay(runs,w['s'],w['route']))==30
        l=read('lanes')[name]
        w=l[-1]
        assert sum(positive(w,runs,w['s'],w['k']-w['s']))==30
        assert [x['k'] for x in l[:-1]]==[x['k'] for x in read('residual')[name]['proofs'] if not x['ok']]
        assert all(z['status']==0 for z in l[:-1])

def exceptions(runs):
    d=read('heads')
    for m,z in d['tests'].items():
        if z['status']=='SAT':
            r=[(p,0,x) if int(m)>>p&1 else (p,1,x[1:]) for p,a,x in runs]
            positive(z,r,8,8)
    for m in range(512):
        assert any(m&u==m for u in d['maximal'])!=any(m&u==u for u in d['minimal'])
    assert d['common']['status']==d['common']['audit']['status']=='UNSAT'
    positive(d['independent'],runs,8,8,'head',list(range(83,92)))
    x=read('extra')['solution']
    positive(x['decision'],runs,8,8,'head',x['mode'])
    bank=read('necessary')['tests']
    trials=read('switch')['tests']
    assert set(trials)=={i for i,z in bank.items() if z['status']=='SAT'}
    for i,z in bank.items():
        if z['status']=='SAT':
            positive(z,runs,8,8,'omit')
            assert i not in z['route']
        else:assert z['status']==z['audit']['status']=='UNSAT'
    for i,options in trials.items():
        for z in options:
            if z['status']=='SAT':
                assert len({d for k,d in z['route'].items() if int(k)>=100})<=2
                positive(z,runs,8,8,'switch',int(i))
            else:assert z['status']==z['audit']['status']=='UNSAT'
        assert len(options)==3 or options[-1]['status']=='SAT'

def dual_check(name,runs):
    # Independent integer check. A bit position denotes a cut directly
    # after a body clock. All post-event cuts, not only maximal live sets.
    busy=defaultdict(int)
    index=0
    for p,a,x in runs:
        for i,j,v in arcs(x):
            busy[v]|=((1<<(j-i))-1)<<(index+i)
        index+=len(x)
    ed=pairs(runs)
    for job,scale,coefficient,expected in [
        ('prices',71 if name=='body' else 12,0,30),
        ('laneprices',13 if name=='body' else 3064,213 if name=='body' else 8793,
         26 if name=='body' else 21)]:
        raw=read(job)[name]
        w={int(i):round(Fraction(str(v))*scale) for i,v in raw['dual'].items()}
        assert min(w.values())>=0 and w.keys()==busy.keys()
        def visit(available,levels,total):
            while available:
                v=available.pop()
                # levels[j-1] comprises every cut with at least j members.
                carry=busy[v]
                new=levels.copy()
                for j,mask in enumerate(levels):
                    new[j]|=carry
                    carry&=mask
                if carry:new.append(carry)
                value=total+w[v]
                rhs=scale*len(new) if not coefficient else scale+coefficient*len(new)
                assert value<=rhs
                counts['individual class bounds']+=1
                visit([i for i in available if i not in neighbors[v]],new,value)
        for t in (0,1):
            neighbors=defaultdict(set)
            for pair in ed[t]:
                a,b=pair
                neighbors[a].add(b)
                neighbors[b].add(a)
            visit(sorted(i for i in w if w[i]),[],0)
        assert (sum(w.values())-30*coefficient+scale-1)//scale==expected

def compare():
    # Procedures with a CPU-dependent fallback can use another valid route.
    def strip(obj):
        if isinstance(obj,dict):return {k:strip(v) for k,v in obj.items() if k not in ('wall','cpu')}
        if isinstance(obj,list):return list(map(strip,obj))
        return obj
    ids='primary typed partition local cores arcs sensitivity depth instants omit cover heads extra necessary switch prices packing charge charge_audit laneprices lanes residual'.split()
    for fn in ids:
        a,b=read(fn),read(fn,reproduced)
        if fn=='arcs':
            for name in ('body','payload','M'):
                for left,right in zip(a[name],b[name]):
                    for key in ('curve','cuts','where','arcs'):assert left[key]==right[key]
                    assert {k:v['status'] for k,v in left['proof'].items()}=={k:v['status'] for k,v in right['proof'].items()}
        else:assert strip(a)==strip(b),fn
        counts['reproduced']+=1

if __name__=='__main__':
    start=time.process_time()
    frames=inputs()
    for name,r in frames.items():primary(name,r)
    exceptions(frames['body'])
    for key in ('body','payload'):dual_check(key,frames[key])
    if '--compare' in sys.argv:compare()
    print(counts,time.process_time()-start)
