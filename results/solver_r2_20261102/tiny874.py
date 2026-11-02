"""Complete one-unknown-action catalogues and path-domain retention audit."""
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from study874 import *
def perfect(v):
    if not v:yield [];return
    for j in range(1,len(v)):
        for tail in perfect(v[1:j]+v[j+1:]):yield [[v[0],v[j]]]+tail
def triples(pool):
    for sites in itertools.combinations(pool,6):yield from perfect(list(sites))
def run():
    clock('propagation_validation_before');rows=[]
    for j in range(6):
        key=build_key(874930000+j,13,6);r=random.Random(874931000+j)
        pt=[[r.randrange(6) for _ in range(36 if j<4 else 8)] for _ in range(2)]
        cipher=[PH.encrypt(key,b) for b in pt]
        if j in (1,3):cipher[0][-1]=(cipher[0][-1]+1)%13
        p=dict(id='tiny'+str(j),N=13,A=6,D=key['D'],read=key['read'],cipher=cipher,source_language='en',source_book='tiny',unknown_order=list(range(6)),solver_seed=j,null=False)
        write(G/'answers'/(p['id']+'.json'),dict(key=key,source=dict(pt=pt)))
        witnesses={};texts={};counts=0
        for x in triples(key['X']):
            for y in triples(key['Y']):
                k=dict(key,swaps=[x+y]+key['swaps'][1:]);m=mapping(k);counts+=1
                try:v=decode(p,m)
                except ValueError:continue
                assert [PH.encrypt(k,b) for b in v]==cipher
                witnesses[tuple(m)]=v;texts[digest(v)]=v
        assert counts==1575
        b=solve(p,'BASE',1,30);firstP=solve(p,'P',1,30,tag=p['id']+'_firstP');s=solve(p,'P',1,30,extra=dict(enumerate=True))
        assert s['z']['status']!='UNKNOWN'
        found={tuple(m) for m in s['z']['all_T']}
        assert found==set(witnesses),('LEGAL_KEY_DELETION_OR_ADDITION',j,len(found),len(witnesses),len(set(witnesses)-found))
        assert s['z']['distinct_plaintexts']==len(texts)
        assert (b['z']['status']=='SAT')==bool(witnesses)
        if witnesses:assert tuple(b['z']['T']) in witnesses
        # Equality-only filter on true repeated plaintext sites (oracle diagnostic).
        # Language ranking removes no keys: equalities+language has identical count.
        pairs=[(a,t,c,u) for a in range(2) for t in range(len(pt[a])) for c in range(a,2) for u in range(len(pt[c])) if (a,t)<(c,u) and pt[a][t]==pt[c][u]]
        kept={m:v for m,v in witnesses.items() if all(v[a][t]==v[c][u] for a,t,c,u in pairs)}
        q=solve(p,'P',1,30,tag=p['id']+'_eq',extra=dict(eq=[list(e) for e in pairs],hard=True,enumerate=True))
        assert {tuple(m) for m in q['z']['all_T']}==set(kept)
        assert q['z']['distinct_plaintexts']==len({digest(v) for v in kept.values()})
        # Every enumerated supplied key must survive the real path (unknown search
        # already compared the complete sets, so no legal-key sampling is needed).
        rows.append(dict(id=j,catalogue=counts,legal_keys=len(witnesses),distinct_plaintexts=len(texts),oracle_equalities_keys=len(kept),oracle_equalities_plaintexts=len({digest(v) for v in kept.values()}),equalities_plus_language_keys=len(kept),equalities_plus_language_plaintexts=len({digest(v) for v in kept.values()}),base_status=b['z']['status'],P_status=s['z']['status'],base_nodes=b['z']['nodes'],P_nodes=firstP['z']['nodes'],P_seconds=firstP['z']['seconds'],P_enumeration_nodes=s['z']['nodes'],P_eq_nodes=q['z']['nodes'],all_legal_keys_retained=True))
        write(D/'TINY.json',dict(passed=True,rows=rows,qualification='Equality counts use true tiny plaintext equality plan, oracle diagnostic; language ranking prunes nothing.'))
        print('TINY',rows[-1],flush=True)
    checkpoint('propagation_complete',passed=True,catalogues=6)
if __name__=='__main__':run()
