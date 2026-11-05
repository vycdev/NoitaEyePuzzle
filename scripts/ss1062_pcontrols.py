"""Independent tiny complete witnesses and supplied full puzzle truths before plants."""
from ss1062_prun import *
def main():
    clock('stage2_p1_controls_before')
    subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/ss1062_pengine.cpp'),'-o',str(G/'pengine')],check=True)
    tables=[write_table(2,7),write_table(27,83)];sets=[];faults=[];full=[]
    # Independent enumeration of legal initial namings and source words, with
    # five fixed naming entries so every reduced completion is enumerated.
    for i in range(4):
        rng=random.Random(1062200000+i);q=list(range(7));rng.shuffle(q);word=[i%2,(i//2)%2,0,0];plain=[[rng.randrange(2) for _ in range(4)],[rng.randrange(2) for _ in range(3)]]
        ct=generic_encrypt(word,q,plain,7,2);fixed=q[:];fixed[1]=fixed[4]=-1
        cr=[[-1,plain[0][1],-1,plain[0][3]],[-1,-1,plain[1][2]]]
        p=default(ct,cr,cap=20,N=7,A=2,q=fixed);p.update(limit=1000000,en=1)
        expected=[];free=sorted(set(range(7))-set(x for x in fixed if x>=0))
        for perm in itertools.permutations(free):
            cand=fixed[:];cand[1],cand[4]=perm
            for u,v in itertools.product(range(2),repeat=2):
                w=[u,v,0,0];text=decode(tuple(w),cand,ct,2,7)
                if text is not None and all(x<0 or text[b][t]==x for b,r in enumerate(cr) for t,x in enumerate(r)):
                    assert generic_encrypt(w,cand,text,7,2)==ct;expected.append((tuple(w),tuple(cand),tuple(map(tuple,text))))
        for arm in [0,1,2]:
            hs,rec=call(p,f'pcontrol_tiny_{i}_{arm}',arm)
            actual=sorted((tuple(w['keyword']),tuple(w['q']),tuple(map(tuple,verify(w,p)))) for w in hs)
            assert actual==sorted(expected),(i,arm,len(actual),len(expected));sets.append(dict(case=i,arm=arm,witnesses=len(actual),call=rec))
    for i in range(4):
        rng=random.Random(1062210000+i);q=list(range(83));rng.shuffle(q);word=[rng.randrange(27),rng.randrange(27),0,0];plain=[[rng.randrange(27) for _ in range(n)] for n in L]
        ct=physical_encrypt('M61_A4',word,q,plain,27);assert generic_encrypt(word,q,plain,83,27)==ct
        cr=[[-1 if t%3 else x for t,x in enumerate(row)] for row in plain]
        p=default(ct,cr,cap=5,q=q,word=word)
        for arm in [1,2]:
            hs,rec=call(p,f'pcontrol_full_{i}_{arm}',arm);assert hs and verify(hs[0],p)==plain;full.append(dict(case=i,arm=arm,reencrypted=1027,call=rec))
        bad=dict(p,cr=[r[:] for r in cr]);bad['cr'][0][0]=(plain[0][0]+1)%27
        hs,rec=call(bad,f'pcontrol_wrong_sparse_{i}',1);assert not hs;faults.append(dict(kind='wrong sparse crib',case=i,caught=True,call=rec))
        assert physical_encrypt('M61_A4',word,q,[sum(plain,[])],27)[0]!=sum(ct,[])
    write(R/'P1_CONTROLS1062.json',dict(status='PASS',sets=sets,full_truths=full,faults=faults,tables=tables,binary=pin(G/'pengine'),source=pin(ROOT/'scripts/ss1062_pengine.cpp'),changes='Only three crib checks accept negative sparse holes. All candidate orders,keywords,naming,ANNEAL and LDS rules unchanged from1019. Missing body reset independently caught by concatenation; wrong sparse crib caught4/4.'))
    clock('stage2_p1_controls_complete',reduced_complete_sets=len(sets),full_truths=len(full),faults=len(faults))
if __name__=='__main__':main()
