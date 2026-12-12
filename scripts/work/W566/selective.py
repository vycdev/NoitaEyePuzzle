"""Rejection sampling conditional on original cuts and exact catalogue."""
from itertools import product, permutations
from collections import Counter
import sys
from main import Panel, FREE, eyes, save, OUT, json, time, rng, legal, replay
from atlas import EXPECTED, cuts, detect, slow, Fixed, packet

def components(nodes,edges):
    unseen=set(nodes)
    groups=[]
    while unseen:
        group={min(unseen)}
        while True:
            new=group.union(*(e for e in edges if group.intersection(e)))
            if new==group: break
            group=new
        unseen-=group
        groups.append(sorted(group))
    return groups

def choices(nodes,rules,domains):
    groups=components(nodes,[scope for scope,allowed in rules])
    tables=[]
    for group in groups:
        projected=[(tuple(group.index(k) for k in scope),allowed)
                   for scope,allowed in rules if scope[0] in group]
        rows=[row for row in product(*(domains[x] for x in group))
              if all(tuple(row[k] for k in ix) in allowed for ix,allowed in projected)]
        assert rows
        tables.append((group,rows))
    return tables

def toy():
    # Two distinct components each connect the panels. The panels share
    # occurrence indices across components, and labels can have multiplicity.
    ws=['aabc','abbc']
    nodes=[(i,x) for i in range(2) for x in (0,2)]
    domains={k:range(4) for k in nodes}
    rules=[([(0,t),(1,t)],{(a,b) for a,b in product(range(4),repeat=2)
                           if (ws[0][a]==ws[1][b])==(t==0)}) for t in (0,2)]
    table=choices(nodes,rules,domains)
    def observe(a,b):
        strings=tuple(''.join(w[x] for x in row) for w,row in zip(ws,(a,b)))
        if all(all(x!=y for x,y in zip(s,s[1:])) for s in strings): return strings
    fast=Counter()
    for rows in product(*(t[1] for t in table)):
        d={k:x for (group,_),row in zip(table,rows) for k,x in zip(group,row)}
        if any(d[i,0]==d[i,2] for i in range(2)): continue
        def extend(i):
            x,y=d[i,0],d[i,2]
            for u,v in permutations(sorted(set(range(4))-{x,y})):
                yield x,u,y,v
        for a,b in product(extend(0),extend(1)):
            key=observe(a,b)
            if key: fast[key]+=1
    brute=Counter()
    for a,b in product(permutations(range(4)),repeat=2):
        key=observe(a,b)
        if key and key[0][0]==key[1][0] and key[0][2]!=key[1][2]:
            brute[key]+=1
    assert fast and fast==brute and len(set(fast.values()))==1
    return dict(packets=len(fast),indexed=sum(fast.values()))

class Select:
    def __init__(self,ws,low):
        self.ws=ws
        self.cut=cuts(ws)
        self.pan=[Panel(w,f,low) for w,f in zip(ws,FREE)]
        slots=[p.move for p in self.pan]
        rules=[]
        domains={}
        for i,j,u,v,n in EXPECTED:
            pairs=set(zip(ws[i][u:u+n],ws[j][v:v+n]))
            left,right=map(set,zip(*pairs))
            for x,y in [(u-1,v-1),(u+n,v+n)]:
                scope=[(b,t) for b,t in [(i,x),(j,y)] if t in slots[b]]
                for key in scope: domains[key]=slots[key[0]]
                valid=set()
                for row in product(*(domains[key] for key in scope)):
                    d=dict(zip(scope,row))
                    a,b=ws[i][d.get((i,x),x)],ws[j][d.get((j,y),y)]
                    if (a in left or b in right) and (a,b) not in pairs: valid.add(row)
                assert valid
                if scope: rules.append((scope,valid))
        self.tables=choices(domains,rules,domains)
        groups=components(range(9),[{i for i,t in group} for group,_ in self.tables])
        self.groups=[(g,[t for t in self.tables if t[0][0][0] in g]) for g in groups]
        self.rest=[[t for t in positions if (i,t) not in domains] for i,positions in enumerate(slots)]
        self.stats=Counter()

    def draw(self,r):
        ws=self.ws
        for _ in range(100000):
            self.stats['packets']+=1
            x=[bytearray(w) for w in ws]
            for g,tables in self.groups:
                if not tables:
                    j=g[0]
                    before=self.pan[j].tries
                    x[j]=self.pan[j].draw(r)
                    self.stats['simple']+=self.pan[j].tries-before
                    continue
                tag=str(g[0])
                for _ in range(100000):
                    self.stats['proposals'+tag]+=1
                    used={i:set() for i in g}
                    repeat=False
                    for group,rows in tables:
                        row=r.choice(rows)
                        for (i,t),a in zip(group,row):
                            if a in used[i]:
                                repeat=True
                                break
                            used[i].add(a)
                            x[i][t]=ws[i][a]
                        if repeat: break
                    if repeat:
                        self.stats['duplicate'+tag]+=1
                        continue
                    for i in g:
                        v=[ws[i][k] for k in self.pan[i].move if k not in used[i]]
                        r.shuffle(v)
                        for k,b in zip(self.rest[i],v): x[i][k]=b
                        if not legal(x[i]): break
                    else: break
                else: raise RuntimeError('group cap')
            packet0=list(map(bytes,x))
            if cuts(packet0)!=self.cut:
                self.stats['cut']+=1
                continue
            if detect(packet0)==EXPECTED: return packet0
            self.stats['catalogue']+=1
        raise RuntimeError('packet cap')

def run(arm):
    start=time.perf_counter()
    ws=eyes()
    ref=json.loads((OUT/'atlas.json').read_text())
    sampler=Select(ws,arm=='low')
    data=dict(toy=toy(),tables=[(nodes,len(rows)) for nodes,rows in sampler.tables],
              groups=[g for g,ts in sampler.groups],records=[])
    print(arm,data,flush=True)
    for i in range(25):
        if i<24:
            r=rng('atlas-plant',i)
            fixed=[Fixed(w,j,True) for j,w in enumerate(ws)]
            cases=[(tag,packet(fixed,r,tag=='pos')[0],199,i) for tag in ('pos','neg')]
        else: cases=[('eye',ws,999,0)]
        result={}
        for tag,wires,n,k in cases:
            r=rng('selective-'+tag+'-'+arm,k)
            obs=[p.check(w) for p,w in zip(sampler.pan,wires)]
            assert cuts(wires)==sampler.cut and detect(wires)==EXPECTED
            assert obs==(ref['eye'] if tag=='eye' else ref['trials'][i][tag])['obs']
            sampler.stats.clear()
            totals=Counter()
            sums=[0]*9
            for z in range(n):
                b=sampler.draw(r)
                vals=[p.score(w) for p,w in zip(sampler.pan,b)]
                assert vals==[replay(w,j) for j,w in enumerate(b)]
                if z==0:
                    assert vals==[p.check(w) for p,w in zip(sampler.pan,b)]
                    if i%6==0: assert slow(b)==EXPECTED
                totals[sum(vals)]+=1
                sums=[a+c for a,c in zip(sums,vals)]
            result[tag]=dict(score=sum(obs),breadth=sum(v*n>t for v,t in zip(obs,sums)),
                             mean=sum(sums)/n,p=(1+sum(v for t,v in totals.items() if t>=sum(obs)))/(n+1),
                             proposals=dict(sampler.stats))
            if tag=='eye': result[tag].update(sums=sums,hist=dict(sorted(totals.items())))
        data['records'].append(result)
        print(arm,i,time.perf_counter()-start,flush=True)
    data['seconds']=time.perf_counter()-start
    save('selective_'+arm,data)

def summary():
    a,b=[json.loads((OUT/('selective_'+x+'.json')).read_text())['records'] for x in ['N','low']]
    def passes(i,tag):
        lo,hi=sorted([a[i][tag]['p'],b[i][tag]['p']])
        return lo<=.025 and hi<=.05 and a[i][tag]['breadth']>=5
    print([sum(passes(i,k) for i in range(24)) for k in ['pos','neg']])
    print(a[-1],b[-1],passes(-1,'eye'))

if __name__=='__main__':
    if sys.argv[1]=='summary': summary()
    else: run(sys.argv[1])
