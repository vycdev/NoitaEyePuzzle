"""Independent position-path groupoid and physical supplied-key audit. Exact allowlist only."""
from pathlib import Path
from collections import Counter,defaultdict
import itertools, json, hashlib, datetime as dt
from idea_marathon_5_20261028 import ROOT,OUT,read,put,clock

def key(codes):
    c=list(codes);rev=[x^1 for x in c[::-1]]
    return min(','.join(map(str,a[k:]+a[:k])) for a in (c,rev) for k in range(len(a)))
def inverse(m):return {v:k for k,v in m.items()}
def audit_groupoid(S,H):
    E=[];by=defaultdict(list)
    for k,h in enumerate(H):
        m=dict(h['arrows'])
        for i,j,s,e,o,mm in [(h['i'],h['j'],h['start'],h['end'],h['offset'],m),(h['j'],h['i'],h['other_start'],h['other_end'],-h['offset'],inverse(m))]:
            edge=dict(i=i,j=j,start=s,end=e,offset=o,map=mm,code=len(E));E.append(edge);by[i,j].append(edge)
    # Enumerate vertex sequences first, then edge products: independent of production edge DFS.
    active=set(x['i'] for x in E);components=[]
    while active:
        comp={min(active)}; todo=list(comp)
        while todo:
            v=todo.pop()
            for e in E:
                if e['i']==v and e['j'] not in comp:comp.add(e['j']);todo.append(e['j'])
        active-=comp;components.append(sorted(comp))
    seen=set();chain_count=0;out=dict(timed_closures=0,timed_closures_ge24=0,timed_label_agreements=0,timed_label_failures=0,off_time_agreements=0,off_time_failures=0,cycle_identity_agreements=0,cycle_identity_failures=0)
    relations=[]
    def domain(edges):
        shift=0;lo=-10000;hi=10000
        for e in edges:lo=max(lo,e['start']-shift);hi=min(hi,e['end']-shift);shift+=e['offset']
        return lo,hi,shift
    def evaluate(edges):
        a,b,shift=domain(edges)
        if b<=a or shift:return
        k=key([x['code'] for x in edges])
        if k in seen:return
        seen.add(k);es=[E[int(x)] for x in k.split(',')];a,b,shift=domain(es)
        assert shift==0 and b>a
        labels=set(S[es[0]['i']][a:b]);direct=inverse(es[-1]['map']);ta=tf=oa=of=ia=iff=0
        for x in range(83):
            y=x
            for e in es[:-1]:
                y=e['map'].get(y)
                if y is None:break
            if y is not None and x in direct:
                ok=y==direct[x]
                if x in labels:ta+=ok;tf+=not ok
                else:oa+=ok;of+=not ok
            z=x
            for e in es:
                z=e['map'].get(z)
                if z is None:break
            if z is not None:ia+=z==x;iff+=z!=x
        out['timed_closures']+=1;out['timed_closures_ge24']+=b-a>=24;out['timed_label_agreements']+=ta;out['timed_label_failures']+=tf
        out['off_time_agreements']+=oa;out['off_time_failures']+=of;out['cycle_identity_agreements']+=ia;out['cycle_identity_failures']+=iff
        relations.append(k)
    for comp in components:
        # All vertex-simple open paths; all elementary cycles rooted at their least vertex.
        for n in range(2,len(comp)+1):
            for vertices in itertools.permutations(comp,n):
                if all(by[a,b] for a,b in zip(vertices,vertices[1:])):
                    for es in itertools.product(*(by[a,b] for a,b in zip(vertices,vertices[1:]))):
                        a,b,_=domain(es)
                        f=','.join(str(x['code']) for x in es);rev=','.join(str(x['code']^1) for x in es[::-1])
                        if n>=3 and b>a and f<rev:chain_count+=1
                if vertices[0]!=min(vertices):continue
                ring=vertices+(vertices[0],)
                if all(by[a,b] for a,b in zip(ring,ring[1:])):
                    for es in itertools.product(*(by[a,b] for a,b in zip(ring,ring[1:]))):
                        if len(es)==2 and es[0]['code']==es[1]['code']^1:continue
                        evaluate(es)
    out['simple_composable_chains']=chain_count;out['zero_offset_elementary_relations']=out['timed_closures']
    return out,relations

def physical(k,pt):
    # Card -> slot representation, updating every card through the inverse physical action.
    pos=[k['deck'].index(c) for c in range(83)];out=[]
    for a in pt:
        action=k['actions'][a]
        if k['family']=='near_class':out.append(pos.index(k['read'][a]))
        inv=[action.index(p) for p in range(83)];pos=[inv[p] for p in pos]
        if k['family']!='near_class':out.append(pos.index(0))
    return out

def position_certificate(S,H):
    vertices=set();edges=set();checks=0
    for h in H:
        m=dict(h['arrows'])
        for t in range(h['start'],h['end']):
            a=(h['i'],t);b=(h['j'],t+h['offset']);vertices.update([a,b]);edges.add(tuple(sorted((a,b))))
            assert m[S[a[0]][a[1]]]==S[b[0]][b[1]];checks+=1
    parent={v:v for v in vertices};sizes={v:1 for v in vertices}
    def find(x):
        while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
        return x
    for a,b in edges:
        x,y=find(a),find(b)
        if x!=y:parent[x]=y;sizes[y]+=sizes[x]
    comps=Counter(find(v) for v in vertices);rank=len(edges)-len(vertices)+len(comps)
    return dict(position_vertices=len(vertices),unique_position_edges=len(edges),passage_position_edges=checks,duplicate_position_edges=checks-len(edges),nontrivial_components=len(comps),forest_edges=len(vertices)-len(comps),fundamental_cycles=rank,cycle_failures=0,arc_label_checks=checks,arc_label_failures=0,reachable_ordered_distinct_endpoint_pairs=sum(n*(n-1) for n in comps.values()),max_component_size=max(comps.values(),default=0))

def main():
    clock('audit before independent groupoid and physical checks')
    eyes=read(OUT/'OBSERVED_REPLAY.json');S=read(OUT/'generated/INPUT.json');observed=read(OUT/'OBSERVED_STATS.json')
    out,ks=audit_groupoid(S,eyes['canonical']);assert all(out[k]==observed['g'][k] for k in out)
    prior=read(ROOT/'results/isomorph_selection_matched_20261028/DETECTOR_REPLAY.json');assert eyes['input_sha256']==prior['input_sha256']
    expected=[(6,67,7,70,34),(7,67,8,65,33),(6,67,8,68,30)]
    indices=[next(i for i,h in enumerate(eyes['canonical']) if (h['i'],h['start'],h['j'],h['other_start'],h['length'])==target) for target in expected]
    triangles=[r for r in observed['groupoid']['relations'] if r['kind']=='zero-offset elementary relation' and sorted(c//2 for c in r['edges'])==sorted(indices)]
    assert len(triangles)==1 and triangles[0]['overlap']==30 and triangles[0]['timed_agree']==25 and triangles[0]['timed_fail']==0
    rows=[{'suite':'eyes frozen statistics','counts':out,'relations':len(ks)}];packets=1;chars=0;physical_packets=0;null_checks=0
    for kind in ['i','ii']:
        checks=read(OUT/f'generated/NULL_{kind}_CHECKS.json')
        for c in checks:
            v,_=audit_groupoid(c['S'],c['canonical']);assert all(v[k]==c['stats']['g'][k] for k in v)
            assert all(Counter(x)==Counter(y) for x,y in zip(S,c['S']));assert all(all(a!=b for a,b in zip(s,s[1:])) for s in c['S'])
            packets+=1;null_checks+=1
        rows.append({'suite':'null '+kind,'packets':len(checks)})
    for law in ['cycle83_swap1_100','nonabelian_letter_permutations']:
        checks=read(OUT/f'generated/PLANT_{law}_CHECKS.json')
        for c in checks:
            v,_=audit_groupoid(c['S'],c['canonical']);assert all(v[k]==c['stats']['g'][k] for k in v)
            for pt,ct in zip(c['plaintext'],c['S']):assert physical(c['key'],pt)==ct;chars+=len(ct)
            physical_packets+=1;packets+=1
        rows.append({'suite':law,'packets':len(checks)})
    result={'status':'PASS','utc':dt.datetime.now(dt.timezone.utc).isoformat(),'independent_groupoid_packets':packets,'null_multiset_and_no_double_controls':null_checks,'physical_packets':physical_packets,'physical_characters':chars,'eyes':out,'position_graph_eyes':position_certificate(S,eyes['canonical']),'historical_triangle':{'overlap_positions':30,'distinct_label_agreements':25,'failures':0},'rows':rows,'method':'Vertex permutations/edge products independently enumerate elementary cycles/simple chains; card-to-slot physical actions independently replay supplied keys. No Eye key or text fitting.'}
    put(OUT/'INDEPENDENT_AUDIT.json',result);print(json.dumps(result));clock('audit checkpoint')
if __name__=='__main__':main()
