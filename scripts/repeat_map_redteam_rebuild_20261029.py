#!/usr/bin/env python3
"""Independent spec-first Python repeat-map and self-window rebuild. No historical imports."""
import collections
import datetime as dt
import hashlib
import json
import pathlib
import time

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/repeat_map_redteam_20261029'

def checkpoint(stage):
    b = json.loads((OUT/'CLOCK_BASE.json').read_text())
    seconds = b['initial_seconds'] + time.monotonic() - b['monotonic']
    record = {'stage': stage, 'utc': dt.datetime.now(dt.timezone.utc).isoformat(), 'awake_seconds': seconds}
    with (OUT/'CLOCK.jsonl').open('a') as f:
        f.write(json.dumps(record)+'\n')
    if seconds >= 10800:
        raise RuntimeError('hard awake cap reached')
    return record

def cuts_for(bodies):
    cuts = []
    for i, body in enumerate(bodies):
        longest = 0
        for earlier in bodies[:i]:
            k = 0
            while k < min(len(body),len(earlier)) and body[k] == earlier[k]:
                k += 1
            longest = max(longest,k)
        cuts.append(longest)
    return cuts

def pair_windows(a,b,cut_a,cut_b,self_pair=False):
    """Brute-force every start. Keep right-maximum bijections only if left-maximal."""
    found = []
    for x in range(cut_a,len(a)-23):
        for y in range(max(cut_b,x+1) if self_pair else cut_b,len(b)-23):
            forward, reverse = {}, {}
            n, literal = 0, 0
            while x+n < len(a) and y+n < len(b):
                u,v = a[x+n],b[y+n]
                if (u in forward and forward[u] != v) or (v in reverse and reverse[v] != u):
                    break
                forward[u] = v
                reverse[v] = u
                literal += u == v
                n += 1
            if n < 24 or n-len(forward) < 3 or 4*literal > n:
                continue
            if x > cut_a and y > cut_b:
                u,v = a[x-1],b[y-1]
                if (u not in forward or forward[u] == v) and (v not in reverse or reverse[v] == u):
                    continue
            found.append({'start':x,'end':x+n,'other_start':y,'other_end':y+n,
                          'offset':y-x,'length':n,'strength':n-len(forward),'distinct':len(forward),
                          'literal_equalities':literal,'arrows':sorted([u,v] for u,v in forward.items())})
    return found

class UnionFind:
    def __init__(self,n):
        self.parent = list(range(n))
        self.size = [1]*n
    def find(self,x):
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x
    def join(self,x,y):
        x,y = self.find(x),self.find(y)
        if x == y:
            return
        if self.size[x] < self.size[y]:
            x,y = y,x
        self.parent[y] = x
        self.size[x] += self.size[y]

def graph(bodies, passages):
    sites = [(i,p) for i,b in enumerate(bodies) for p in range(len(b))]
    ids = {x:k for k,x in enumerate(sites)}
    uf = UnionFind(len(sites))
    edges = set()
    adj = collections.defaultdict(set)
    for w in passages:
        for k in range(w['length']):
            a,b = ids[w['i'],w['start']+k],ids[w['j'],w['other_start']+k]
            edge = tuple(sorted((a,b)))
            edges.add(edge)
            uf.join(a,b)
            adj[a].add(b)
            adj[b].add(a)
    classes = collections.defaultdict(list)
    for k in range(len(sites)):
        classes[uf.find(k)].append(k)
    nontrivial = sorted((sorted(v) for v in classes.values() if len(v)>1))
    # Separate BFS component computation, no union-find calls.
    visited, bfs = set(), []
    for k in sorted(adj):
        if k in visited:
            continue
        todo, component = [k], []
        visited.add(k)
        while todo:
            v = todo.pop()
            component.append(v)
            for u in adj[v]:
                if u not in visited:
                    visited.add(u)
                    todo.append(u)
        bfs.append(sorted(component))
    assert sorted(bfs) == nontrivial
    same = collections.defaultdict(list)
    total_pairs = 0
    for comp in nontrivial:
        for x,a in enumerate(comp):
            for b in comp[x+1:]:
                total_pairs += 1
                i,p = sites[a]
                j,q = sites[b]
                if i == j:
                    same[i,q-p].append(p)
    runs = []
    for (i,lag), positions in sorted(same.items()):
        positions = sorted(set(positions))
        start = prev = positions[0]
        for p in positions[1:]+[None]:
            if p != prev+1:
                runs.append({'i':i,'lag':lag,'start':start,'end':prev+1,
                             'other_start':start+lag,'other_end':prev+1+lag,'length':prev+1-start})
                start = p
            prev = p
    stats = {'positions':sum(map(len,nontrivial)),'classes':len(nontrivial),
             'merges':sum(len(c)-1 for c in nontrivial),'histogram':dict(sorted(collections.Counter(map(len,nontrivial)).items())),
             'direct_edges':len(edges),'transitive_edges':total_pairs,'singletons':len(sites)-sum(map(len,nontrivial))}
    return uf,ids,stats,runs,[[sites[k] for k in c] for c in nontrivial]

def main():
    checkpoint('1_before_independent_rebuild')
    hashes = {}
    for rel in ['data/derived/messages.json','results/passage_map_group_structure_20261029/MAPS.json']:
        hashes[rel] = hashlib.sha256((ROOT/rel).read_bytes()).hexdigest()
    data = json.loads((ROOT/'data/derived/messages.json').read_text())['messages']
    names = sorted(data,key=lambda n:data[n]['engine_id'])
    bodies = [data[n]['values'][1:] for n in names]
    cuts = cuts_for(bodies)
    frozen = json.loads((ROOT/'results/passage_map_group_structure_20261029/MAPS.json').read_text())
    rebuilt = []
    for i,a in enumerate(bodies):
        for j in range(i+1,len(bodies)):
            rebuilt += [dict(w,i=i,j=j) for w in pair_windows(a,bodies[j],cuts[i],cuts[j])]
    fields = ['i','j','start','end','other_start','other_end','offset','length','strength','distinct','literal_equalities','arrows']
    canonical = lambda ws: sorted((json.dumps({k:w[k] for k in fields},sort_keys=True) for w in ws))
    uf,ids,stats,runs,classes = graph(bodies,frozen)
    selfs = []
    for i,a in enumerate(bodies):
        for w in pair_windows(a,a,cuts[i],cuts[i],True):
            linked = sum(uf.find(ids[i,w['start']+k]) == uf.find(ids[i,w['other_start']+k]) for k in range(w['length']))
            selfs.append(dict(w,i=i,name=names[i],linked_positions=linked,
                              not_fully_linked=linked<w['length'],wholly_unlinked=linked==0))
    expect_stats = {'positions':363,'classes':111,'merges':252,'histogram':{2:41,3:17,4:35,5:18},'direct_edges':365,'transitive_edges':482,'singletons':664}
    expected_self = [('east1',28,32,58,60,86,3,0),('west1',30,31,57,61,87,5,25),('west1',30,32,65,62,95,6,24),('east2',35,36,64,71,99,6,25),('east2',35,38,70,73,105,6,23)]
    observed_self = [(w['name'],w['offset'],w['start'],w['end'],w['other_start'],w['other_end'],w['strength'],w['linked_positions']) for w in selfs]
    expected_runs = [{'i':1,'lag':30,'start':31,'end':56,'other_start':61,'other_end':86,'length':25},
                     {'i':2,'lag':35,'start':36,'end':61,'other_start':71,'other_end':96,'length':25}]
    comparisons = {'graph':stats==expect_stats,'cross_detector':canonical(frozen)==canonical(rebuilt),'same_body_spans':runs==expected_runs,'self_windows':observed_self==expected_self,'BFS':True}
    result = {'status':'MATCH' if all(comparisons.values()) else 'MISMATCH','comparisons':comparisons,'graph':stats,
              'passage_count':len(rebuilt),'cuts':cuts,'names':names,'same_body_spans':runs,'self_windows':selfs,
              'not_fully_linked':sum(w['not_fully_linked'] for w in selfs),'wholly_unlinked':sum(w['wholly_unlinked'] for w in selfs),
              'input_sha256':hashes,'implementation_sha256':hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(),
              'independence':'written from published notes before any step67/step58 code read or import; named JSON schemas inspected after protocol freeze; published expected results already known',
              'classes':classes,'finished':checkpoint('1_after_independent_rebuild')}
    (OUT/'REBUILD.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ['status','comparisons','graph','passage_count','cuts','not_fully_linked','wholly_unlinked','implementation_sha256']},indent=2))

if __name__ == '__main__':
    main()
