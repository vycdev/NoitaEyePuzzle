"""Build the frozen selection-family packet; stdlib, Python >=3.10."""
import argparse
from collections import Counter
import hashlib
import itertools
import json
import math
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/selection_phase_v1'
GEN = OUT / 'generated'
NAMES = ['east1','west1','east2','west2','east3','west3','east4','west4','east5']
OPS = ['sum', 'difference', 'alternating', 'xor', 'absolute']


def digest(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def save(p, obj):
    with Path(p).open('x', encoding='utf-8', newline='\n') as f:
        json.dump(obj, f, indent=2); f.write('\n')


class Builder:
    def __init__(self, n):
        self.n = n; self.features = []; self.ids = {}; self.groups = []; self.recipes = []

    def feature(self, op, sequences=None, tree=None):
        # Tree is an explicit list of (parent label or -1, child label, depth).
        c = Counter(); edges = Counter()
        if tree is not None:
            for a,b,depth in tree:
                if op in ('sum','xor'): c[b] += 1
                elif op == 'alternating': c[b] += 1 if depth % 2 else -1
                elif op == 'difference':
                    c[b] += 1
                    if a >= 0: c[a] -= 1
                elif op == 'absolute': edges[tuple(sorted((a,b)))] += 1
        else:
            for s in sequences:
                if op in ('sum','xor'):
                    c.update(s)
                elif op == 'alternating':
                    for i,x in enumerate(s): c[x] += 1 if i % 2 == 0 else -1
                elif op == 'difference':
                    if s: c[s[-1]] += 1; c[s[0]] -= 1
                else:
                    for a,b in zip(s,s[1:]): edges[tuple(sorted((a,b)))] += 1
        kind = 1 if op == 'xor' else 2 if op == 'absolute' else 0
        if kind == 2:
            terms = tuple((a,b,v) for (a,b),v in sorted(edges.items()) if a != b and v)
        else:
            terms = tuple((a, v % 2 if kind == 1 else v) for a,v in sorted(c.items())
                          if (v % 2 if kind == 1 else v))
            if kind == 0 and terms and terms[0][1] < 0:
                terms = tuple((a,-v) for a,v in terms)
        key = (kind,terms)
        if key not in self.ids:
            self.ids[key] = len(self.features); self.features.append(key)
        return self.ids[key]

    def group(self, family, op, ids, pair, name):
        ids = sorted(set(ids))
        self.groups.append((family, int(op == 'xor'), ids, pair, name))


def trie(seqs):
    root = {}; edges = []
    for s in seqs:
        node = root; parent = -1
        for depth,v in enumerate(s,1):
            if v not in node:
                node[v] = {}; edges.append((parent,v,depth))
            node = node[v]; parent = v
    return edges


def frame(records, marker, first, reverse, offset=0):
    out=[]
    for r in records:
        v=[t for i,t in enumerate(r) if not ((i == 0 and not marker) or (i == 1 and not first))]
        if reverse: v=v[::-1]
        out.append(v[offset:])
    return out


def build(records, n):
    b=Builder(n)
    def vals(rs): return [[x[0] for x in row] for row in rs]
    full=vals(records); bodies=[s[1:] for s in full]
    pair=b.feature('sum',tree=trie(bodies))
    b.group(0,'sum',[b.feature('sum',[s]) for s in full],pair,'small/published')
    views=[]
    for marker,first,reverse in itertools.product((False,True),repeat=3):
        rs=frame(records,marker,first,reverse)
        views.append((rs,f'm{int(marker)}f{int(first)}r{int(reverse)}'))
    for rs,name in views:
        ss=vals(rs)
        for op in OPS:
            pair=b.feature(op,tree=trie(ss))
            mids=[b.feature(op,[s]) for s in ss]
            b.group(1,op,mids,pair,f'{name}/{op}/messages')
            allrows=[]
            for j,row in enumerate(rs):
                keys=list(dict.fromkeys(t[1] for t in row))
                rids=[b.feature(op,[[t[0] for t in row if t[1] == k]]) for k in keys]
                allrows.extend(rids)
                b.group(1,op,rids,pair,f'{name}/{op}/rows/{j}')
            b.group(1,op,allrows,pair,f'{name}/{op}/rows/all')
            for k in range(1,len(ss)+1):
                ids=[b.feature(op,[[x for j in sub for x in ss[j]]])
                     for sub in itertools.combinations(range(len(ss)),k)]
                b.group(1,op,ids,pair,f'{name}/{op}/subsets/{k}')
            if op != 'absolute':
                ids=[]
                for i,j in itertools.combinations(range(len(ss)),2):
                    if op == 'xor': ids.append(b.feature('xor',[ss[i],ss[j]])); continue
                    def linear(s):
                        c=Counter()
                        if op == 'sum': c.update(s)
                        elif op == 'alternating':
                            for t,x in enumerate(s): c[x] += 1 if t%2 == 0 else -1
                        elif s: c[s[-1]] += 1; c[s[0]] -= 1
                        return c
                    c=linear(ss[i]); d=linear(ss[j])
                    for x,v in d.items(): c[x]-=v
                    terms=tuple((x,v) for x,v in sorted(c.items()) if v)
                    if terms and terms[0][1]<0: terms=tuple((x,-v) for x,v in terms)
                    key=(0,terms)
                    if key not in b.ids: b.ids[key]=len(b.features); b.features.append(key)
                    ids.append(b.ids[key])
                b.group(1,op,ids,pair,f'{name}/{op}/pair-differences')
    for marker,reverse in itertools.product((False,True),repeat=2):
        rs=frame(records,marker,True,reverse); ss=vals(rs)
        name=f'large/m{int(marker)}r{int(reverse)}'
        for op in OPS:
            pair=b.feature(op,tree=trie(ss))
            for k in range(1,len(ss)+1):
                ids=[b.feature(op,tree=trie([ss[j] for j in sub]))
                     for sub in itertools.combinations(range(len(ss)),k)]
                b.group(2,op,ids,pair,f'{name}/{op}/subset-tries/{k}')
            allrows=[]
            for j,row in enumerate(rs):
                keys=list(dict.fromkeys((t[1],t[2]) for t in row))
                ids=[b.feature(op,[[t[0] for t in row if (t[1],t[2]) == k]]) for k in keys]
                allrows.extend(ids); b.group(2,op,ids,pair,f'{name}/{op}/split-rows/{j}')
            b.group(2,op,allrows,pair,f'{name}/{op}/split-rows/all')
    for reverse,offset in itertools.product((False,True),range(7)):
        ss=vals(frame(records,True,True,reverse,offset))
        for op in OPS:
            pair=b.feature(op,tree=trie(ss))
            b.group(2,op,[b.feature(op,[s]) for s in ss],pair,f'large/offset{offset}/r{int(reverse)}/{op}')
    return b


def constant(feature, n, fixed):
    kind,terms=feature; moving=[i for i in range(n) if i not in fixed]
    if len(moving)<2: return True
    if kind<2:
        c=dict(terms); return len({c.get(i,0) for i in moving})==1
    e={(a,c):v for a,c,v in terms}
    # Sufficient symbolic certificate, including the empty expression.
    inside={e.get(tuple(sorted((a,c))),0) for a,c in itertools.combinations(moving,2)}
    return len(inside)<=1 and all(len({e.get(tuple(sorted((a,c))),0) for a in moving})<=1
                                for c in list(fixed)+[-1])


def write_packet(b, markers, path):
    with path.open('x',encoding='ascii',newline='\n') as f:
        f.write(f'{b.n} {len(b.features)} {len(b.groups)}\n')
        for kind,terms in b.features:
            f.write(f'{kind} {len(terms)} '+' '.join(' '.join(map(str,t)) for t in terms)+'\n')
        for fixed in (set(),set(markers)):
            f.write(' '.join(str(int(constant(x,b.n,fixed))) for x in b.features)+'\n')
        f.write(str(len(set(markers)))+' '+' '.join(map(str,sorted(set(markers))))+'\n')
        for family,xor,ids,pair,name in b.groups:
            f.write(f'{family} {xor} {pair} {len(ids)} '+' '.join(map(str,ids))+'\n')


def info(n,k,q):
    if not k: return 0.0
    return -math.log(sum(math.comb(n,j)*q**j*(1-q)**(n-j) for j in range(k,n+1)))


def evaluate(b, labels, policy, markers):
    fixed=set(markers) if policy else set(); vv=[]
    for kind,terms in b.features:
        if kind==0: v=sum(labels[x]*c for x,c in terms)
        elif kind==1:
            v=0
            for x,c in terms: v ^= labels[x]
        else: v=sum(c*abs((0 if a<0 else labels[a])-labels[z]) for a,z,c in terms)
        vv.append(v)
    out=[0.0]*9
    for family,xor,ids,pair,_ in b.groups:
        ids=[i for i in ids if not constant(b.features[i],b.n,fixed)]
        if not ids: continue
        paired=pair not in ids and not constant(b.features[pair],b.n,fixed)
        for m in range(2,258):
            k=sum(vv[i]%m==0 for i in ids)
            if not k: continue
            q=((127//m)+1)/128 if xor else 1/m
            score=info(len(ids),k,q)+( -math.log(q) if paired and vv[pair]%m==0 else 0)
            prime=all(m%d for d in range(2,math.isqrt(m)+1))
            for f in range(family,3):
                out[f*3]=max(out[f*3],score)
                if prime: out[f*3+1]=max(out[f*3+1],score)
                if m==101: out[f*3+2]=max(out[f*3+2],score)
    return out


def controls(exe):
    # Independent literal checks of each operation and trie formulation.
    assert trie([[0,1],[0,2]]) == [(-1,0,1),(0,1,2),(0,2,2)]
    records=[[(0,0,'up'),(1,0,'down'),(2,1,'up'),(1,1,'down')],
             [(0,0,'up'),(1,0,'down'),(3,1,'up'),(2,1,'down')]]
    b=build(records,4); markers=[0]
    assert [sum(g[0]==i for g in b.groups) for i in range(3)] == [1,272,170]
    assert [t[0] for t in frame(records,False,False,True)[0]] == [1,2]
    p=GEN/'control_packet.txt'; write_packet(b,markers,p)
    dest=GEN/'control_output.txt'
    with dest.open('x') as f: subprocess.run([str(exe),str(p),'enumerate'],stdout=f,check=True,timeout=60)
    rows=[list(map(float,line.split())) for line in dest.read_text().splitlines()]
    expected=[]
    for policy in (0,1):
        for perm in itertools.permutations(range(4)):
            if policy and perm[0]!=0: continue
            expected.append(evaluate(b,perm,policy,markers))
    assert len(rows)==len(expected)
    worst=max(abs(x-y) for a,c in zip(rows,expected) for x,y in zip(a,c))
    assert worst<1e-9,worst
    # Literal operation values, independent of coefficient and edge construction.
    count=0
    for perm in itertools.permutations(range(4)):
        a,c,d=perm[0],perm[1],perm[2]
        want_tree=[a+c+d,c+d-a,a-c-d,a^c^d,a+abs(c-a)+abs(d-a)]
        for op,want in zip(OPS,want_tree):
            tmp=Builder(4); idx=tmp.feature(op,tree=trie([[0,1],[0,2]])); kind,ts=tmp.features[idx]
            if kind==0: assert abs(sum(perm[x]*v for x,v in ts))==abs(want)
            elif kind==1:
                got=0
                for x,v in ts: got^=perm[x]
                assert got==want
            else: assert sum(v*abs((0 if x<0 else perm[x])-perm[y]) for x,y,v in ts)==want
            count+=1
        for s in ([0,1,2,1],[3],[1,1],[],[0,3,2,0]):
            v=[perm[i] for i in s]
            xor=0
            for x in v: xor^=x
            answers=[sum(v),sum(y-x for x,y in zip(v,v[1:])),
                     sum(x if i%2==0 else -x for i,x in enumerate(v)),xor,
                     sum(abs(y-x) for x,y in zip(v,v[1:]))]
            for op,want in zip(OPS,answers):
                tmp=Builder(4); idx=tmp.feature(op,[s]); kind,ts=tmp.features[idx]
                if kind==0: got=sum(perm[x]*c for x,c in ts); assert abs(got)==abs(want)
                elif kind==1:
                    got=0
                    for x,c in ts: got^=perm[x]
                    assert got==want
                else:
                    got=sum(c*abs((0 if a<0 else perm[a])-perm[z]) for a,z,c in ts)
                    assert got==want
                count+=1
    save(OUT/'CONTROLS.json',{'status':'PASS','enumerated_null_maxima':len(rows),
         'maximum_score_error':worst,'literal_transform_checks':count,
         'limits':'Visible synthetic implementation checks; no recovery claim.'})


def prepare():
    frozen=json.loads((OUT/'FROZEN.json').read_text())
    for row in frozen['files']: assert digest(ROOT/row['path'])==row['sha256'],row['path']
    assert json.loads((OUT/'CONTROLS.json').read_text())['status']=='PASS'
    path=ROOT/'data/derived/messages.json'
    messages=json.loads(path.read_text())['messages']
    records=[]
    for name in NAMES:
        msg=messages[name]
        assert msg['values']==[t['value'] for t in msg['trigrams']]
        records.append([(t['value'],t['row_pair'],t['type']) for t in msg['trigrams']])
    b=build(records,83); ss=[[t[0] for t in r] for r in records]
    sums=[sum(s) for s in ss]; tree=sum(t[1] for t in trie([s[1:] for s in ss]))
    assert [i for i,s in enumerate(sums) if s%101==0]==[0,4,8]
    assert tree%101==0
    packet=GEN/'packet.txt'; write_packet(b,[s[0] for s in ss],packet)
    save(OUT/'PACKET.json',{'input':str(path.relative_to(ROOT)),'input_sha256':digest(path),
         'features':len(b.features),'groups_by_level':[sum(g[0]==i for g in b.groups) for i in range(3)],
         'message_lengths':list(map(len,ss)),'markers':sorted({s[0] for s in ss}),
         'published_event':{'sums':sums,'trie_sum':tree,'target_score':info(9,3,1/101)+math.log(101)},
         'packet':{'path':str(packet.relative_to(ROOT)),'sha256':digest(packet),'size':packet.stat().st_size},
         'group_names':[g[4] for g in b.groups]})


def main():
    p=argparse.ArgumentParser(); p.add_argument('mode',choices=['freeze','controls','prepare']); a=p.parse_args()
    GEN.mkdir(parents=True,exist_ok=True)
    exe=GEN/'selection_phase.exe'
    if a.mode=='freeze':
        paths=['notes/SELECTION_PHASE.md','scripts/selection_phase.py','scripts/selection_phase.cpp']
        save(OUT/'FROZEN.json',{'status':'BEFORE_CONTROLS_AND_INPUT','files':[
             {'path':x,'sha256':digest(ROOT/x)} for x in paths],
             'trials_per_policy':20000,'seeds':[20261009101,20261009102],
             'compute_cap_seconds':1800,'input_allowlist':['data/derived/messages.json']})
    elif a.mode=='controls': controls(exe)
    else: prepare()


if __name__=='__main__': main()
