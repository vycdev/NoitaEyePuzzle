"""Synthetic proof controls, then separately pushed extraction-only freeze."""
from rj1224_law import *
def clauses():return read(ROOT/'results/marathon109_1222_20261109/ISOTARGET1222.json')['candidates']
def prove():
    clock('stage1_synthetic_start');disk('stage1_synthetic_start');cs=clauses();rows=[];start=time.monotonic()
    for i in range(200):
        if i%20==0:clock('stage1_synthetic_'+str(i));disk('stage1_synthetic_'+str(i))
        lang=('EN','FI')[i%2];seed=1224100000+i;pt,recipe=source(lang,'panel',seed,cs);radius=2 if i%4<2 else 4
        k=uniform_key(seed+10000,radius=radius);T,q=k['T'],k['q'];rng=random.Random(seed+20000);initials=[]
        for b in range(9):D=list(range(83));rng.shuffle(D);initials.append(D)
        ct,states=trace(pt,T,q,initials=initials);U=pulls(T);mm=extract(ct,cs);checks=0
        for j,c in enumerate(cs):
            A=states[c['i']][c['start']];B=states[c['j']][c['other_start']];M=compose(B,inverse(A))
            assert all(M[g]==h for g,h in mm[j].items()),'BUILDER_ERROR_EXTRACT'
            for t in range(c['length']+1):
                At=states[c['i']][c['start']+t];Bt=states[c['j']][c['other_start']+t]
                assert compose(Bt,inverse(At))==M,'BUILDER_ERROR_COPY_LAW';checks+=1
        audit=closure_audit(cs,mm);assert audit['status']=='SAT_RELAXATION','BUILDER_ERROR_CLOSURE'
        con=constraints(cs,mm);segment_checks=0
        for s in con['segments']:
            b,p=s['source'];_,t=s['target'];D=states[b][p];E=states[b][t];W=permutation_word(pt[b][p:t],U)
            trueM=compose(E,inverse(D));assert E==compose(D,W),'BUILDER_ERROR_WORD'
            assert all(trueM[int(g)]==h for g,h in s['partial_map'].items()),'BUILDER_ERROR_SEGMENT'
            assert cycle_type(trueM)==cycle_type(W),'BUILDER_ERROR_CONJUGACY';segment_checks+=1
        assert con['violating_cycles']==0,'BUILDER_ERROR_CYCLE'
        # One-letter variation formula, without assuming the two emitted
        # letters are the same. This is a state identity, not an equality crib.
        a=rng.randrange(27);b=rng.randrange(27);D=initials[0];E=initials[1]
        delta=compose(inverse(D),E)
        D1=compose(D,U[a]);E1=compose(E,U[b]);delta1=compose(inverse(D1),E1)
        assert delta1==compose(compose(inverse(U[a]),delta),U[b]),'BUILDER_ERROR_490'
        M=compose(E,inverse(D));M1=compose(E1,inverse(D1))
        assert cycle_type(compose(inverse(M),M1))==cycle_type(compose(U[b],inverse(U[a]))),'BUILDER_ERROR_PAIR_CLASS'
        rec=dict(seed=seed,language=lang,radius=radius,recipe=recipe,copy_state_checks=checks,segment_conjugacy_checks=segment_checks,informative_segments=con['informative_segments'],informative_cycles=con['informative_cycles'],closure=audit['status'],ciphertext_sha256=sha(json.dumps(ct).encode()),plaintext_sha256=sha(json.dumps(pt).encode()))
        rows.append(rec)
        if i<2:write(G/f'law_example_{lang}.json',dict(plaintext=pt,T=T,q=q,initials=initials,ciphertext=ct,constraints=con))
    write(G/'law_plants.json',rows)
    result=dict(utc=utc(),plants=200,languages={'EN':100,'FI':100},legal_free_initial_decks=True,radii=[2,4],violations=0,copy_state_checks=sum(x['copy_state_checks'] for x in rows),segment_conjugacy_checks=sum(x['segment_conjugacy_checks'] for x in rows),informative_segments={'min':min(x['informative_segments'] for x in rows),'max':max(x['informative_segments'] for x in rows),'total':sum(x['informative_segments'] for x in rows)},informative_cycles={'min':min(x['informative_cycles'] for x in rows),'max':max(x['informative_cycles'] for x in rows),'total':sum(x['informative_cycles'] for x in rows)},seconds=time.monotonic()-start,bulk=pin(G/'law_plants.json'))
    dump('LAW_PROOF1224',result);print(json.dumps(result),flush=True)
    freeze=dict(utc=utc(),scope='EXTRACTION_ONLY; not a decoder/owner-gate freeze and not authorization for Eye recovery fitting',model='Any fixed injective-reader letter-only right-action permutation deck, including all pinned TC/K0 finite m. Arbitrary per-body entrance decks allowed.',rule='Keep all18 whole clauses; extract each exact bijection; fixed graph includes every aligned offset. Enumerate every same-body pair connected by copy edges, with lexicographic shortest path; compose supported partial maps and record forced cycles/open paths. Fundamental cycles plus independent all-equalities row-bijection closure. No clipping, offset search, naming or key fit.',theorem='D_next=D o U_a; M_w=D_target o D_source^-1. For same-body p<q, H=D_p W_pq D_p^-1, so H and W_pq have the same cycle type. Every state-chart closure product is identity. Overlapping windows at the same alignment share the same full M.',law_proof=pin(R/'LAW_PROOF1224.json'),code=[pin(ROOT/p) for p in ('scripts/rj1224_models.py','scripts/rj1224_law.py','scripts/rj1224_stage1.py')],Eye_metadata=read(R/'PINS1224.json')['Eye_metadata_only'],parents=read(R/'PINS1224.json')['parents_metadata_only'],no_Eye_bytes_yet=True,predeclared_stop='Any exact closure contradiction forbids the all18 literal-copy TC source contract. This does not exclude TC plaintexts where some isomorphs are nonliteral source relations. No recovery call before a powered fresh owner gate.')
    dump('RELABEL1224',freeze);dump('FREEZE1224',freeze)
    checkpoint('stage1 zero-violation law and extraction-only FREEZE1224')
def observe():
    clock('stage1_observed_start');disk('stage1_observed_start');pushed('RELABEL1224');pushed('FREEZE1224')
    frozen=read(R/'RELABEL1224.json')
    for p in frozen['code']:assert pin(ROOT/p['path'])==p
    cs=clauses();eye_pin=frozen['Eye_metadata'];actual=pin(ROOT/eye_pin['path']);assert actual==eye_pin
    x=read(ROOT/eye_pin['path']);ct=x.get('ct',x.get('ciphertext'));assert list(map(len,ct))==L
    packets=[('Eye',ct)]
    for j,p in enumerate(frozen['parents']):
        assert pin(ROOT/p['path'])==p;x=read(ROOT/p['path']);packets.append(('parent'+str(j),x.get('ct',x.get('ciphertext'))))
    out=[]
    for label,ct in packets:
        mm=extract(ct,cs);con=constraints(cs,mm);audit=closure_audit(cs,mm)
        write(G/f'outputs/extraction_{label}.json',dict(label=label,maps=mm,constraints=con,closure=audit))
        rec=dict(label=label,clauses=len(cs),informative_segments=con['informative_segments'],total_segments=len(con['segments']),informative_cycles=con['informative_cycles'],total_cycles=len(con['cycles']),violating_cycles=con['violating_cycles'],closure=audit,bulk=pin(G/f'outputs/extraction_{label}.json'))
        out.append(rec);print(json.dumps(rec),flush=True)
    # Read the old closure receipt only after both extraction freezes are pushed.
    old=read(ROOT/'results/marathon109_1222_20261109/CLOSURE_QA1222.json')
    dump('OBSERVED1224',dict(utc=utc(),rows=out,Eye_packet=actual,old_QA=pin(ROOT/'results/marathon109_1222_20261109/CLOSURE_QA1222.json'),old_receipt_agrees=old['Eye']['status']=='REJECTS' and out[0]['closure']['status']=='UNSAT',Eye_recovery_calls=0,readable=False))
    clock('stage1_observed_complete');checkpoint('stage1 observed segment and closure extraction')
if __name__=='__main__':globals()[sys.argv[1]]()
