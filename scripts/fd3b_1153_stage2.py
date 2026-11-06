"""Exact parser controls and unchanged COUNTGATE1141, in bounded jobs."""
from fd3b_1153_count import *
from fd3b_1153_controls import toy_comp,toy_parse,toy_pack,toy_unpack,toy_layer
from fd3b_1153_admin import before,bounded

def tables():
    rows=count_rows();ms=menus(rows);ns=dict(globals())
    defs(ROOT/'scripts/m96_1141_countgate.py',{'summary','expectation','admission_report'},ns)
    try:ns['admission_report'](label='AVERAGED_REACH_MUTANT',mechanical_count=83,naming_count=1,alias_classes=83,reach=[27,64],first_death=lambda _:None,proof={});bad=False
    except AssertionError:bad=True
    assert bad
    write(R/'COUNTGATE1153.json',dict(status='EXACT_DFA_COUNTS_AND_CERTIFIED_BOUNDS',rule='UNCHANGED1141:Epaid49>=1 AND Eall-text-alias1027<=1e-6',adapter=pin(ROOT/'scripts/m96_1141_countgate.py'),prior_adapters=[pin(ROOT/'scripts/fd1145_count.py'),pin(ROOT/'scripts/fv1148_count.py')],rows=rows,unknown_tree_menus=ms,averaged_reach_mutant_rejected=True,horizons='Separate mandatory64paired controls; no fixed numeric COUNT cells, hence conditional COUNT replay equals unconditioned. Opening-conditioned calibration is separate.'))

def tiny(f,layer):
    out=[]
    keys=list(itertools.permutations(range(5))) if layer=='SUB' else list(itertools.product(range(5),repeat=int(layer[-1]) if layer.startswith('ADD') else 1))
    sources=[tuple(p) for n in range(4) for p in itertools.product(range(2),repeat=n)]
    for case in range(6):
        n=(3+case%2) if f=='LZW' else 1+case%3
        image=set()
        for key in keys:
            for p in sources:
                raw=toy_pack(toy_comp(f,p))
                if len(raw)==n:image.add(toy_layer(raw,layer,key))
        predicted=set()
        for ct in itertools.product(range(5),repeat=n):
            for key in keys:
                try:p=toy_parse(f,toy_unpack(toy_layer(ct,layer,key,True)))
                except (ValueError,IndexError):continue
                assert toy_layer(toy_pack(toy_comp(f,p)),layer,key)==ct
                predicted.add(ct);break
        assert image==predicted
        out.append(dict(case=case,source_words=len(sources),keys=len(keys),ciphertexts=5**n,SAT=len(image),UNSAT=5**n-len(image),differences=0))
    write(G/f'controls/tiny_{f}_{layer}.json',dict(backend=f,layer=layer,instances=out,scope='Complete scaled A2/field5 analogue; literal full tree grammars independently enumerated in EXHAUSTIVE1153.'))

def full(name,i):
    rng=random.Random(1150060000+i);layer='ADD1' if i%2==0 else 'DIFF';key=draw_key(layer,1150060000+i)
    if spec(name)['q']==5:
        d=huff_dfa(name);good=[list(d['accept'])]
        for _ in range(max(L)):good.append([any(good[-1][j] for j in row) for row in d['transitions']])
        raw=[]
        for n in L:
            st=0;r=[]
            for j in range(n):
                opts=[x for x,k in enumerate(d['transitions'][st]) if good[n-j-1][k]];x=rng.choice(opts);r.append(x);st=d['transitions'][st][x]
            assert d['accept'][st];raw.append(r)
        pt=raw_decode(name,raw);ct=layer_encode(raw,layer,key)
    else:pt=[[rng.randrange(27) for _ in range(n)] for n in L];ct=encode(name,pt,layer,key)
    assert independent_encode(name,pt,layer,key)==ct
    o=solve(name,ct,layer,45)
    assert o['status']=='SAT',(name,i,o)
    assert independent_encode(name,o['plaintext'],layer,o['key'])==ct
    write(G/f'controls/full_{name}_{i}.json',dict(seed=1150060000+i,codec=name,layer=layer,key=key,plaintext=pt,ciphertext=ct,output=o))

def mutants():
    rows=[]
    for name in CODECS:
        for layer in LAYERS:
            if layer=='SUB' and spec(name)['q']==2:continue
            found=None
            for a in range(27):
                pt=[[a]];raw=raw_encode(name,pt)
                if any(x>=83 for x in flat(raw)):continue
                for k in range(1,83):
                    key=[(x+k)%83 for x in range(83)] if layer=='SUB' else [k]*(int(layer[-1]) if layer.startswith('ADD') else 1)
                    ct=layer_encode(raw,layer,key)
                    try:raw_decode(name,ct);accepted=True
                    except (ValueError,IndexError,ZeroDivisionError):accepted=False
                    if not accepted:
                        found=dict(codec=name,layer=layer,source=pt,key=key,ciphertext=ct,disabled_layer_mutant_rejects_valid_packet=True);break
                if found:break
            assert found,(name,layer)
            rows.append(found)
    write(R/'KEY_DISABLED_MUTANTS1153.json',dict(status='PASS',rows=rows,scope='Each admitted literal arm has a legal packet rejected if its keyed layer is disabled. This establishes that controls exercise that layer; it is not a gate or family exclusion.'))

def horizon(codec,layer,start):
    rows=[]
    for i in range(start,start+4):
        ct=random_packet(1150200000+i);started=time.monotonic();death=None;last='SAT'
        for b in range(1,10):
            remain=8-(time.monotonic()-started)
            if remain<=.02:last='UNKNOWN';break
            o=menu_solve(codec,ct[:b],layer,remain);last=o['status']
            if last=='UNSAT':death=sum(L[:b]);break
            if last=='UNKNOWN':break
        rows.append(dict(seed=1150200000+i,unconditioned=death if last!='UNKNOWN' else 'UNKNOWN',conditioned=death if last!='UNKNOWN' else 'UNKNOWN',full_horizon_status=last,cap_seconds=8))
    write(G/f'outputs/horizon_{codec}_{layer}_{start}.json',dict(codec=codec,layer=layer,rows=rows))

def run():
    before('stage2_before');calls=[]
    c=bounded('fd3b_1153_stage2.py',['tables']);calls.append(c);assert c['status']=='DONE',c
    for f in ['HUFF','LZ78','LZW','LZ77','ARITH']:
        for layer in LAYERS:
            c=bounded('fd3b_1153_stage2.py',['tiny',f,layer]);calls.append(c);assert c['status']=='DONE',c
    for name in CODECS:
        for i in range(6):
            c=bounded('fd3b_1153_stage2.py',['full',name,str(i)]);calls.append(c);assert c['status']=='DONE',c
    c=bounded('fd3b_1153_stage2.py',['mutants']);calls.append(c);assert c['status']=='DONE',c
    controls=[]
    for name in CODECS:
        for layer in LAYERS:
            f='HUFF' if name.startswith('HUFF') else name
            if not (spec(name)['q']==2 and layer=='SUB'):controls.append(dict(codec=name,layer=layer,reduced=pin(G/f'controls/tiny_{f}_{layer}.json'),instances=6,full_grammar=pin(R/'EXHAUSTIVE1153.json'),faults=pin(R/'FAULTS1153.json')))
    write(R/'CONTROLS1153.json',dict(status='PASS',survivors=controls,reduced_backend_instances=150,survivor_instance_references=204,full_size=[pin(G/f'controls/full_{name}_{i}.json') for name in CODECS for i in range(6)],full_size_packets=48,all_returned_keys_reencrypt=True,mutants=pin(R/'KEY_DISABLED_MUTANTS1153.json')))
    # Each batch is <=32s of solver time, with8s total per horizon,
    # so no nested native helper can remain at the60s outer deadline.
    rr=read(R/'COUNTGATE1153.json');arms=rr['unknown_tree_menus']+[r for r in rr['rows'] if not r['codec'].startswith('HUFF')]
    horizons=[]
    for arm in arms:
        if arm['status'].startswith('REFUTED'):continue
        for start in range(0,64,4):
            c=bounded('fd3b_1153_stage2.py',['horizon',arm['codec'],arm['layer'],str(start)]);calls.append(c)
            assert c['status']=='DONE',c
        hs=[x for start in range(0,64,4) for x in read(G/f'outputs/horizon_{arm["codec"]}_{arm["layer"]}_{start}.json')['rows']]
        ns=dict(globals());defs(ROOT/'scripts/m96_1141_countgate.py',{'summary'},ns)
        horizons.append(dict(codec=arm['codec'],layer=arm['layer'],rows=hs,summary=ns['summary']([r['unconditioned'] if isinstance(r['unconditioned'],int) else None for r in hs])))
    write(R/'COUNT_HORIZONS1153.json',dict(status='COMPLETE_WITH_EXPLICIT_RIGHT_CENSORING',rows=horizons,scope='Completed-body certified UNSAT horizons, never claimed earliest partial-body deaths. Empty fixed numeric COUNT set makes conditioned replay identical;64opening-conditioned random rates are later separate.'))
    write(R/'STAGE2_CALLS1153.json',calls)
    before('stage2_complete');checkpoint('stage2 exact parser controls COUNTGATE and64paired horizon diagnostics')

if __name__=='__main__':
    op=sys.argv[1];args=sys.argv[2:]
    if op=='full':full(args[0],int(args[1]))
    elif op=='horizon':horizon(args[0],args[1],int(args[2]))
    else:globals()[op](*args)
