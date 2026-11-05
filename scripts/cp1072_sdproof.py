"""Extra SD_TRIPLE proof with exact Eye no-double geometry, not a gate."""
from cp1072_audit import *
def main():
    clock('stage1_SD_TRIPLE_nodouble_before')
    maps=read(R/'MAPS1072.json')['detected_passages'];par=list(range(1027))
    def root(x):
        while par[x]!=x:par[x]=par[par[x]];x=par[x]
        return x
    def union(x,y):par[root(x)]=root(y)
    for i,j,n in TREE:
        for t in range(n):union(OFF[i]+t,OFF[j]+t)
    for m in maps:
        for d in range(m['n']):union(OFF[m['i']]+m['s']+d,OFF[m['j']]+m['u']+d)
    D=definitions(clone(2)/'scripts/m82_1061_models.py',{'permutation_unrank','wreath_element','wreath_generators','permutation_parity'})
    T=definitions(clone(2)/'scripts/rt1065_decode_v3.py',{'physical'},{'wreath_element':D['wreath_element'],'wreath_generators':D['wreath_generators']})
    bank=list(range(25))+[81,82];gs=[p+[81,82]for p in D['wreath_generators'](3,27)]
    forbidden={a:bank.index(gs[a%4].index(bank[a]))for a in range(27)if gs[a%4].index(bank[a])in bank}
    # Equality of adjacent outputs cancels the entire deck bijection: the only
    # forbidden successor is b with g_a(reader[b]) == reader[a]. This is exact.
    edges=set((root(o+t),root(o+t+1),'step')for o,n in zip(OFF,L)for t in range(n-1))
    for i,j,n in TREE:edges.add((root(OFF[i]+n),root(OFF[j]+n),'neq'))
    m=maps[0];edges.add((root(OFF[m['i']]+m['t']),root(OFF[m['j']]+m['v']),'neq'))
    adj=collections.defaultdict(list)
    for x,y,kind in edges:adj[x].append((x,y,kind));adj[y].append((x,y,kind))
    def ok(edge,vals):
        x,y,kind=edge
        if x not in vals or y not in vals:return True
        return vals[x]!=vals[y]if kind=='neq'else forbidden.get(vals[x])!=vals[y]
    rng=random.Random(1072040000);values={}
    # A sparse binary-constraint graph: greedy assignment, then exact check.
    for x in sorted({root(i)for i in range(1027)},key=lambda x:-len(adj[x])):
        candidates=list(range(27));rng.shuffle(candidates)
        for a in candidates:
            values[x]=a
            if all(ok(e,values)for e in adj[x]):break
        else:raise RuntimeError('FAILED_CONTROL_GREEDY_SOURCE_DOMAIN_EMPTY')
    assert all(ok(e,values)for e in edges)
    pt=[[values[root(o+t)]for t in range(n)]for o,n in zip(OFF,L)];framing(pt);assert all(equal(pt,m)for m in maps)
    key=random.Random(1072040001).randrange(2**24);proof=[]
    var=variants(pt,maps)
    # Replace only the first left passage, preserving17others and all forks.
    bad=copy.deepcopy(pt);h=maps[0]
    for t in range(h['s'],h['t']):
        candidates=[a for a in range(27)if a!=pt[0][t]and forbidden.get(bad[0][t-1])!=a]
        if t+1==h['t']:candidates=[a for a in candidates if forbidden.get(a)!=bad[0][t+1]]
        bad[0][t]=rng.choice(candidates)
    var[-1]=('noncopy',bad,maps)
    for label,text,metadata in var:
        ct=T['physical'](key,text);framing(ct)
        assert all(a!=b for row in ct for a,b in zip(row,row[1:])),label
        assert set(sum(ct,[]))==set(range(83)),label
        out,call=native(G/'triple',[27,27,2**24,0,key],ct,f'SD_TRIPLE_nodouble_{label}')
        assert out['legal_keys']==1 and out['text']==text
        proof.append(dict(kind=label,true_key_kept=True,exact_reencryption=1027,call=call,false_passages=sum(not equal(text,m)for m in metadata),no_doubles=True,all83labels=True))
    write(R/'SD_TRIPLE_NODOUBLE_PROOF1072.json',dict(status='PASS',classification='COPY_FREE',seed=1072040000,key=key,proof=proof,forbidden_successor=forbidden,source_law='Finite functional source construction on all18 actual passage equality classes,36exact forks,all83labels,zero adjacent doubles. Deterministic no-double adjacency constraints; no language or recovery-gate credit.',true_key_tests=5,prior_unconditioned_control_retained=True))
    clock('stage1_SD_TRIPLE_nodouble_checkpoint',true_key_tests=5)
if __name__=='__main__':main()
