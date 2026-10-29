"""Independent positional graph and precision audit from saved synthetic packets."""
import collections
import hashlib
import json
from repeat_map_analysis_20261029 import ROOT,OUT,GEN,read,put,clock

def bfs_graph(lengths,hits):
    offsets=[];n=0
    for length in lengths:offsets.append(n);n+=length
    edges=set();adj=[set() for _ in range(n)]
    for h in hits:
        for t in range(h['length']):
            a=offsets[h['i']]+h['start']+t;b=offsets[h['j']]+h['other_start']+t
            if a==b:continue
            edges.add(tuple(sorted((a,b))));adj[a].add(b);adj[b].add(a)
    labels=[-1]*n;components=[]
    for a in range(n):
        if labels[a]!=-1:continue
        label=len(components);todo=[a];c=[];labels[a]=label
        while todo:
            x=todo.pop();c.append(x)
            for y in adj[x]:
                if labels[y]==-1:labels[y]=label;todo.append(y)
        components.append(c)
    nontrivial=[c for c in components if len(c)>1]
    summary=dict(positions_constrained=sum(map(len,nontrivial)),nontrivial_classes=len(nontrivial),singletons=n-sum(map(len,nontrivial)),class_size_histogram={str(k):v for k,v in collections.Counter(map(len,nontrivial)).items()},first_order_equalities=len(edges),all_implied_equalities=sum(len(c)*(len(c)-1)//2 for c in nontrivial),merged_positions=sum(len(c)-1 for c in nontrivial))
    return edges,nontrivial,labels,offsets,summary
def run():
    clock('independent_validation_start');pilot=read(OUT/'PILOT.json');packets=[json.loads(s) for s in (GEN/'PILOT_PACKETS.jsonl').read_text().splitlines()]
    by={(q['group'],q['t']):q for q in pilot['rows']};same=collections.defaultdict(lambda:[0,0]);classpure=collections.defaultdict(lambda:[0,0]);allchecks=0
    for q in packets:
        edges,classes,labels,offsets,summary=bfs_graph(list(map(len,q['S'])),q['H']);target=by[q['group'],q['t']]
        assert all(target[k]==v for k,v in summary.items());flat=sum(q['pt'],[])
        true1=sum(flat[a]==flat[b] for a,b in edges);trueall=0
        for c in classes:
            classpure[q['group']][1]+=1;classpure[q['group']][0]+=len({flat[a] for a in c})==1
            for i,a in enumerate(c):
                for b in c[i+1:]:
                    trueall+=flat[a]==flat[b]
                    ia=max(k for k,s in enumerate(offsets) if s<=a);ib=max(k for k,s in enumerate(offsets) if s<=b)
                    if ia==ib:same[q['group']][1]+=1;same[q['group']][0]+=flat[a]==flat[b]
        assert true1==target['first_order_true'] and trueall==target['closure_true']
        _,_,_,_,ns=bfs_graph(list(map(len,q['nullS'])),q['nullH']);assert all(target['null'][k]==v for k,v in ns.items())
        allchecks+=1
    maps=read(ROOT/'results/passage_map_group_structure_20261029/MAPS.json');eye=read(OUT/'EYE_REPEAT_MAP.json');_,_,labels,offsets,summary=bfs_graph(eye['lengths'],maps);assert all(eye['passage_only'][k]==v for k,v in summary.items())
    implied=[]
    for i,length in enumerate(eye['lengths']):
        for lag in range(1,length):
            start=None
            for t in range(length-lag+1):
                match=t<length-lag and labels[offsets[i]+t]==labels[offsets[i]+t+lag]
                if match and start is None:start=t
                if not match and start is not None:implied.append((i,lag,start,t));start=None
    assert implied==[(q['body'],q['lag'],q['start'],q['end']) for q in eye['passage_only']['same_body_repeats']]
    assert hashlib.sha256((OUT/'PROTOCOL.json').read_bytes()).hexdigest()==read(OUT/'PROTOCOL_SHA.json')['sha256']
    put('VALIDATION.json',dict(pass_rule=True,independent_BFS_synthetic_packets=allchecks,independent_null_graphs=allchecks,independent_eye_graph=True,independent_same_body_spans=True,same_body_precision_post_gate_diagnostic={g:dict(true=n[0],total=n[1],precision=n[0]/n[1] if n[1] else None) for g,n in same.items()},pure_classes_post_gate_diagnostic={g:dict(pure=n[0],total=n[1],fraction=n[0]/n[1]) for g,n in classpure.items()},qualification='Diagnostic labels do not retune gates or certify Eye components. Source known plaintext is synthetic only.'))
    clock('independent_validation_complete');print(json.dumps(read(OUT/'VALIDATION.json')))
if __name__=='__main__':run()
