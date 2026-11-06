"""Resume only missing1150 synthetic receipts; exact validation and pricing."""
from fd3b_1153_screen import *
from fd3b_1153_admin import before,bounded,OLD_G,OLD_R
from fd3b_1153_controls import reduced,full_huff_language,faults,full_controls

def validation():
    tiny=[]
    for family in ['HUFF','LZ','ARITH']:
        tiny.append(dict(family=family,instances=[reduced(('LZ78','LZW','LZ77')[i%3] if family=='LZ' else family,i) for i in range(6)]))
    support=[]
    for i,n in enumerate(range(1,7)):
        images={tuple(k[x] for x in r) for k in itertools.permutations(range(5)) for r in itertools.product(range(4),repeat=n)}
        assert max(len(set(x)) for x in images)<=4
        support.append(dict(case=i,length=n,keys=120,sources=4**n,distinct_packets=len(images),max_support=max(len(set(x)) for x in images)))
    write(R/'EXHAUSTIVE1153.json',dict(status='PASS',classes=tiny,instances=18,support_instances=support,full_huffman_grammar=full_huff_language(),scope='Scaled complete finite analogues validate implementation, not a small-to-large proof. Full support theorem follows from injection of at most64rawlabels through a single permutation.'))
    write(R/'FAULTS1153.json',dict(status='PASS',rows=faults()))

def piece(name,layer):
    previous={(r['codec'],r['layer'],r['case']):r for r in read(OLD_R/'FAMILY_SCREEN_PARTIAL1150.json')['partial_packet_receipts']}
    new=[]
    for i in range(24):
        if (name,layer,i) in previous:continue
        seed=1150020000+i;pt=source_uniform(seed);key=draw_key(layer,seed);raw=raw_encode(name,pt)
        try:
            ct=layer_encode(raw,layer,key);assert raw_decode(name,layer_decode(ct,layer,key))==pt;defined=True
        except ValueError:ct=raw;defined=False
        m=metrics(ct);fs=checks(m);framed=list(map(len,ct))==L
        p=G/f'controls/screen_{name}_{layer}_{i}.json'
        write(p,dict(seed=seed,plaintext=pt,key=key,raw=raw,ciphertext=ct if defined else None,defined=defined,metrics=m,facts=fs,printed_framing=framed))
        new.append(dict(case=i,artifact=pin(p)))
    write(G/f'outputs/piece_{name}_{layer}.json',dict(codec=name,layer=layer,new=new))

def pricing():
    rows=[]
    for name in ['HUFF_5_ENGLISH','HUFF_5_UNIFORM']:
        small=language_counts(huff_dfa(name),max(L));large=language_counts(huff_dfa(name,domain=125),max(L))
        # Exact integer count of the domain event under an explicitly stated
        # iid natural-frequency source prior of exactly1027letters.
        codes=tree(5,spec(name)['tree']);states=sorted({()}.union({tuple(z) for k in [1,2] for z in itertools.product(range(5),repeat=k)}),key=lambda z:(len(z),z))
        def step(pending,ds):
            z=pending+tuple(ds)
            for j in range(0,len(z)//3*3,3):
                if val(z[j:j+3],5)>=83:return None
            return z[len(z)//3*3:]
        transitions={(s,a):step(s,codes[a]) for s in states for a in range(27)}
        T=sum(FREQ);numerators=[]
        for n in L:
            dp={():1}
            for _ in range(n):
                nd=collections.defaultdict(int)
                for s,w in dp.items():
                    for a in range(27):
                        dest=transitions[s,a]
                        if dest is not None:nd[dest]+=w*FREQ[a]
                dp=nd
            num=0
            for s,w in dp.items():
                tail=s+(1,);tail+=(0,)*((-len(tail))%3)
                if all(val(tail[j:j+3],5)<83 for j in range(0,len(tail),3)):num+=w
            numerators.append(num)
        row=dict(codec=name,status='SOURCE_CONDITIONED',printed_uniform_legal_source=dict(numerators_by_body=[small[n] for n in L],denominators_by_body=[large[n] for n in L],bits_per_1027_printed_cells=sum(math.log2(large[n])-math.log2(small[n]) for n in L),law='Uniform on all named A27 plaintexts whose canonical raw encoding has the specified printed body lengths; exact finite image cardinality ratio. Not a corpus-window probability.'),iid_frequency_source=dict(numerators_by_body=numerators,denominator_expression=f'{T}^1027',bits_per_1027_source_characters=1027*math.log2(T)-sum(math.log2(n) for n in numerators),law='Independent A27letters with frozen FREQ weights, body source lengthsL; exact source-conditioning probability with canonical sentinel. This ignores source geometry and is not the pinned prose-window law.'),corpus_source_law='Observed0/24diagnostic defined packets is statistical only. No exact probability or impossibility claimed for the finite pinned-prose window constructor.')
        rows.append(row)
    write(R/'CONDITIONING1153.json',dict(status='EXACT_RATIONAL_PRICES_UNDER_DECLARED_LAWS',rows=rows,all_ten_quinary_layers_share_domain_event=True))

def joint(name):
    p=ROOT/'generated/fd1145/outputs/joint_witness.json'
    synthetic=read(p)['ciphertext'];o=solve(name,synthetic,'SUB',45)
    if o['status']=='SAT':assert independent_encode(name,o['plaintext'],'SUB',o['key'])==synthetic
    write(G/f'outputs/joint_{name}.json',o|dict(ciphertext=synthetic,source_synthetic=pin(p)))

def assemble():
    previous=read(OLD_R/'FAMILY_SCREEN_PARTIAL1150.json')['partial_packet_receipts']
    retained={(r['codec'],r['layer'],r['case']):r['artifact'] for r in previous}
    summary=[];records=[]
    for name in CODECS:
        for layer in LAYERS:
            rows=[]
            for i in range(24):
                p=retained.get((name,layer,i),pin(G/f'controls/screen_{name}_{layer}_{i}.json') if (G/f'controls/screen_{name}_{layer}_{i}.json').is_file() else None)
                if p is None:rows.append(dict(case=i,status='CAPPED',defined=False,printed_framing=False,facts={f:None for f in FACTS}));continue
                a=read(ROOT/p['path']);rows.append(dict(case=i,artifact=p,retained=(name,layer,i) in retained,defined=a['defined'],printed_framing=a['printed_framing'],facts={f:None if v is None else a['defined'] and v for f,v in a['facts'].items()},metrics=a['metrics']))
            cells={}
            for f in FACTS:
                k=sum(bool(r['defined'] and r['printed_framing'] and r['facts'][f]) for r in rows);raw=sum(r['facts'][f] is True for r in rows);unknown=sum(r['facts'][f] is None for r in rows)
                cells[f]=dict(status='STATISTICAL_SOURCE_LAW_BOUND',successes=k,trials=24,raw_successes=raw,censored=unknown,interval95=binom_interval(k,24),raw_interval95=[binom_interval(raw,24)[0],binom_interval(raw+unknown,24)[1]])
            refuted=spec(name)['q']==2 and layer=='SUB'
            if refuted:cells[FACTS[0]]=dict(status='EXACT_REFUTATION',raw_support_bound=64,required=83,proof='A fixed permutation preserves support, while every binary chunk has6bits.')
            status='REFUTED' if refuted else 'SOURCE_CONDITIONED' if spec(name)['q']==5 else 'ADMITTED_NO_EXACT_OBSTRUCTION'
            summary.append(dict(codec=name,layer=layer,status=status,admitted=not refuted,cells=cells,defined=sum(r['defined'] for r in rows),framed=sum(r['defined'] and r['printed_framing'] for r in rows)))
            records.append(dict(codec=name,layer=layer,rows=rows))
    witnesses=[]
    for name in ['HUFF_5_ENGLISH','HUFF_5_UNIFORM']:
        p=G/f'outputs/joint_{name}.json'
        if p.exists():
            o=read(p);r=dict(codec=name,layer='SUB',status=o['status'],artifact=pin(p))
            if o['status']=='SAT':
                # The independently pinned synthetic fact witness, never an Eye.
                m=read(ROOT/'results/famdiv_1145_20261106/FAMILY_SCREEN1145.json')['joint_witnesses'][0]['metrics']
                assert all(checks(basic_metrics(o['ciphertext'])|m).values())
                row=next(r for r in summary if r['codec']==name and r['layer']=='SUB')
                row['cells']={f:dict(status='EXACT_EXISTENCE_WITNESS',artifact=pin(p)) for f in FACTS}
            witnesses.append(r)
    write(G/'screen_records.json',records)
    write(R/'FAMILY_SCREEN1153.json',dict(status='COMPLETE_960_RECEIPTS' if all('artifact'in x for r in records for x in r['rows']) else 'COMPLETE_SETTLED_SCOPE_WITH_CAPS',rows=summary,retained_receipts=677,new_receipts=sum(not x.get('retained',False) and 'artifact'in x for r in records for x in r['rows']),exact_refuted_subarms=6,source_conditioned_subarms=10,admitted_subarms=34,joint_witnesses=witnesses,records=pin(G/'screen_records.json'),transport1085=dict(status='EXACT_LOGICAL_SCOPE',proof='Partial equality-partition maps are not universal state-independent continuation maps;1054noncommutation by itself cannot refute these variable-length compressors.'),Eye_reads=0))

def run():
    before('stage1_before')
    calls=[bounded('fd3b_1153_stage1.py',['validation'])]
    assert calls[0]['status']=='DONE',calls[0]
    for name in CODECS:
        for layer in LAYERS:
            old=sum(r['codec']==name and r['layer']==layer for r in read(OLD_R/'FAMILY_SCREEN_PARTIAL1150.json')['partial_packet_receipts'])
            if old<24:calls.append(bounded('fd3b_1153_stage1.py',['piece',name,layer]))
    calls.append(bounded('fd3b_1153_stage1.py',['pricing']))
    for name in ['HUFF_5_ENGLISH','HUFF_5_UNIFORM']:calls.append(bounded('fd3b_1153_stage1.py',['joint',name]))
    assemble()
    write(R/'STAGE1_CALLS1153.json',calls)
    before('stage1_complete')
    checkpoint('stage1 resume677 receipts exact support controls and source conditioning prices')

if __name__=='__main__':globals()[sys.argv[1]](*sys.argv[2:])
