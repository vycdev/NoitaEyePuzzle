"""Frozen recipes, schema, conservative meters; no research input access."""
import itertools
import json
from collections import Counter

def canonical(x):
    return json.dumps(x, sort_keys=True, separators=(',', ':'), ensure_ascii=True)

CONTRACT = dict(interface='full-predecessor-static-bins-v1', decoder_feedback=False,
                voice_ranges_disjoint=False, per_voice_partition=True,
                general_copy_bijection=False, schedule_free=False,
                reset_and_length_supplied=True, natural_flatness=False,
                naming_is_null=False, extra_events=0, decode_delay_events=0)

class Meter:
    def __init__(self):
        self.c = Counter()
    def add(self, **kw):
        self.c.update(kw)
    def event(self, phase, n=1):
        self.add(source_occurrences=n, label_charges=24*n, **{phase+'_events': n})
    def setup(self, n):
        self.add(label_charges=8*n, partition_incidences=2*n)

def spec(n, a0, a1, p, word, names=None, feedback='global'):
    return dict(N=n, A=[a0,a1], p=p, word=[list(e) for e in word],
                names=list(range(n)) if names is None else list(names), feedback=feedback)

def row(rid, bodies, relation='none', kind='base'):
    return dict(id=rid, kind=kind, relation=relation, bodies=bodies)

def fixtures():
    s=lambda p,w,n=4,a=2,b=2,**kw: spec(n,a,b,p,w,**kw)
    w=[[0,0],[1,0],[0,0]]
    copy=[[0,0],[0,1],[0,0]]
    z=[[0,0],[1,1],[0,0]]
    named=[[0,0],[1,1],[0,1],[1,0]]
    return [
      row('f00-empty',[s(0,[]),s(0,[])],'same','fixture'),
      row('f01-nochange',[s(0,[[0,0]]),s(0,[[0,0]])],'same','fixture'),
      row('f02-feedback',[s(0,w),s(0,w,feedback='own')],'feedback_effect','fixture'),
      row('f03-feedback-empty',[s(0,[]),s(0,[],feedback='own')],'same','fixture'),
      row('f04-feedback-onevoice',[s(1,[[0,0]]*3,n=6),s(1,[[0,0]]*3,n=6,feedback='own')],'same','fixture'),
      row('f05-copy-fails',[s(0,copy),s(2,copy)],'copy_nonbijective','fixture'),
      row('f06-full-reset',[s(1,z,n=6),s(1,z,n=6)],'same','fixture'),
      row('f07-prefix',[s(1,z,n=6),s(1,z+[[1,0],[0,1]],n=6)],'prefix','fixture'),
      row('f08-three-bin',[s(1,[[0,0]]*4,n=6),s(1,[[0,0]]*4,n=6)],'three_bin','fixture'),
      row('f09-other-source',[s(0,w),s(0,[[0,0],[1,1],[0,0]])],'other_source','fixture'),
      row('f10-transport',[s(0,named,n=5),s(4,named,n=5,names=[4,3,2,1,0])],'transport','fixture'),
      row('f11-copy-empty',[s(0,[]),s(2,[])],'empty_copy','fixture')]

def catalogue():
    rows=[]
    for n,a0,a1 in [(4,2,2),(5,2,2),(6,3,3),(6,2,3)]:
        alphabet=[(i,a) for i,aa in enumerate([a0,a1]) for a in range(aa)]
        for p in range(n):
            for length in range(3):
                for k,w in enumerate(itertools.product(alphabet,repeat=length)):
                    rows.append(row(f't{n}-{a0}-{a1}-p{p}-l{length}-w{k}',[spec(n,a0,a1,p,w)]))
    for a0,a1 in [(27,27),(30,30),(27,30)]:
        words=[[],[(0,0)],[(j%2,0 if j//2==0 else [a0,a1][j%2]-1) for j in range(4)]]
        for i,aa in enumerate([a0,a1]):
            words.append([(i,a) for a in range(aa) for _ in range(len(range(a,83,aa))+1)])
        for k,w in enumerate(words):
            rows.append(row(f'n83-{a0}-{a1}-recipe{k}',[spec(83,a0,a1,0,w)]))
    rows.extend(fixtures())
    return rows

def mini():
    return [row('m-empty',[spec(4,2,2,0,[])]),
            row('m-multi',[spec(4,2,2,0,[[0,0],[1,0],[0,0]])]),
            row('m-unequal',[spec(6,2,3,0,[[1,2],[0,1],[1,0],[0,0]])]),
            fixtures()[0],fixtures()[5],fixtures()[10]]

def parameters(s):
    n=s['N']; aa=s['A']; names=s['names']
    return (n>=1 and len(aa)==2 and all(a>=1 and n>=2*a for a in aa)
            and sorted(names)==list(range(n)) and s['p'] in names
            and s['feedback'] in ('global','own')
            and all(i in (0,1) and 0<=a<aa[i] for i,a in s['word']))

def relation(r, bodies, meter):
    if r['relation']=='none': return True
    x,y=[b['out'] for b in bodies]
    meter.add(pair_checks=max(len(x),len(y)), label_charges=4*max(len(x),len(y)))
    k=r['relation']
    if k=='same': return x==y
    if k=='prefix': return y[:len(x)]==x
    if k=='feedback_effect': return x!=y and len(x)==len(y)==3 and x[-1]!=y[-1]
    if k=='copy_nonbijective':
        return len(set(x))==3 and len(set(y))==2 and y[0]==y[-1]
    if k=='three_bin': return x==y and set(x)=={0,2,4}
    if k=='other_source': return x[:1]==y[:1] and x[-1]!=y[-1]
    if k=='transport':
        names=bodies[1]['spec']['names']
        return y==[names[c] for c in x]
    if k=='empty_copy': return x==y==[]
    return False

def decision(rows, capped=False):
    bad=sum(not r['observation']['ok'] for r in rows)
    return dict(verdict='FAIL' if bad else ('INCOMPLETE' if capped else 'PASS'),
                rows=len(rows), bad_rows=bad,
                base_rows=sum(r['kind']=='base' for r in rows),
                empty_bodies=sum(not b['spec']['word'] for r in rows for b in r['bodies']))
