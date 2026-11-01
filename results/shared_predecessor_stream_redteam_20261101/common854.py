"""Shared non-scientific framing/meter and independently written observer."""
import json
from collections import Counter

def pack(x): return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=True)

def feasible(s):
    return s['N']>=1 and all(a>=1 and s['N']>=2*a for a in s['A'])

class Meter:
    def __init__(self): self.count=Counter(); self.override=None
    def with_phase(self,p):
        class View:
            def body(_,s,ignored): self.body(s,p)
        return View()
    def body(self,s,p):
        L=len(s['word']); N=s['N']
        self.count.update(occ=max(1,L),coordinates=16*max(1,L)+4*N,
                          transitions=L,bin_incidences=2*N,bodies=1)
        self.count[p+'_bodies']+=1
    def source(self,rows):
        for r in rows:
            for s in r['bodies']: self.body(s,'source')
    def pair(self,L): self.count.update(pairs=L,coordinates=4*L)

def relation(r,bodies,m):
    k=r['relation']
    if k=='none': return True
    x,y=[b['out'] for b in bodies]; m.pair(max(len(x),len(y)))
    if k in ('same','three_bin'): return x==y and (k!='three_bin' or set(x)=={0,2,4})
    if k=='prefix': return y[:len(x)]==x
    if k=='feedback_effect': return x!=y and len(x)==len(y)==3 and x[-1]!=y[-1]
    if k=='copy_nonbijective': return len(set(x))==3 and len(set(y))==2 and y[0]==y[-1]
    if k=='other_source': return x[:1]==y[:1] and x[-1]!=y[-1]
    if k=='transport': return y==[r['bodies'][1]['names'][c] for c in x]
    if k=='empty_copy': return x==y==[]
    return False

def observe(s,b,m):
    m.body(s,'observer')
    if not feasible(s):
        return dict(rule=0,source=0,doubles=0,state=0,replay=0,ok=b['status']=='INFEASIBLE')
    expected=[[],[]]; rule=source=double=state=0; p=s['p']; local=[p,p]
    for j,(v,x) in enumerate(s['word']):
        expected[v].append(x)
        c=b['out'][j]; predecessor=local[v] if s['feedback']=='own' else p
        allowed=[s['names'][r] for r in range(x,s['N'],s['A'][v])]
        wanted=allowed[0]
        if predecessor in allowed:
            wanted=allowed[(allowed.index(predecessor)+1)%len(allowed)]
        rule+=c!=wanted; double+=s['feedback']=='global' and c==p
        source+=c not in allowed
        p=c; local[v]=c; state+=b['path'][j]!=[p,*local]
    source+=sum(a!=b for a,b in zip(expected,b['inverse']))
    state+=b['final']!=[p,*local]
    replay=b['replay']['out']!=b['out'] or b['replay']['final']!=b['final'] or b['replay']['path']!=b['path']
    return dict(rule=rule,source=source,doubles=double,state=state,replay=int(replay),
                ok=not any((rule,source,double,state,replay)))

def decide(rows,capped=False):
    bad=sum(not r['observation']['ok'] for r in rows)
    return dict(verdict='FAIL' if bad else ('INCOMPLETE' if capped else 'PASS'),
      rows=len(rows),bad_rows=bad,base_rows=sum(r['kind']=='base' for r in rows),
      empty_bodies=sum(not b['spec']['word'] for r in rows for b in r['bodies']))

def render(rows,decision):
    return pack({'schema':'854-complete-v1','rows':rows,'decision':decision})+'\n'

def parse_entire(raw,m):
    """One complete document; reject extra keys/duplicate JSON keys/trailing text."""
    def unique(pairs):
        d={}
        for k,v in pairs:
            if k in d: raise ValueError('duplicate JSON key')
            d[k]=v
        return d
    m.count['parser_bytes']+=len(raw.encode())
    d=json.loads(raw,object_pairs_hook=unique)
    if set(d)!={'schema','rows','decision'} or d['schema']!='854-complete-v1': raise ValueError('report schema')
    for r in d['rows']:
        m.count['parser_rows']+=1
        if set(r)!={'id','kind','relation','bodies','observation'}: raise ValueError('row schema')
        for b in r['bodies']:
            if set(b)!={'spec','out','path','final','inverse','replay','observation','status'}: raise ValueError('body schema')
            m.body(b['spec'],'parser-reconstruction')
    return d
