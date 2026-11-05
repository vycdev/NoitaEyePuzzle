"""Finite puzzle decoder controls. Previous model code is used read-only here."""
from rt1065_controls import *
R=R/'v3';G=G/'v3';R.mkdir(exist_ok=True);G.mkdir(parents=True,exist_ok=True)
import math
from m82_1061_models import wreath_element,wreath_generators,other_recipe
DOMAIN=2**24

def physical(key,text,K=27,A=27,fault=0):
    n=3*K+2;deck=wreath_element(3,K,key)+[3*K,3*K+1];gens=[p+[3*K,3*K+1] for p in wreath_generators(3,K)];bank=list(range(A-2))+[3*K,3*K+1];cipher=[];state=list(deck)
    for j,row in enumerate(text):
        if fault!=2 or j==0:state=list(deck)
        out=[]
        for a in row:
            if fault==1:state=[state[x] for x in gens[a%4]]
            out.append(state[bank[a]])
            if fault!=1:state=[state[x] for x in gens[a%4]]
        cipher.append(out)
    return cipher

def oracle(cipher,K,A,domain):
    gs=[p+[3*K,3*K+1] for p in wreath_generators(3,K)];bank=list(range(A-2))+[3*K,3*K+1];out=[]
    for key in range(domain):
        reset=wreath_element(3,K,key)+[3*K,3*K+1];texts=[]
        for row in cipher:
            d=list(reset);pt=[]
            for y in row:
                try:a=[d[p] for p in bank].index(y)
                except ValueError:break
                pt.append(a);d=[d[x] for x in gs[a%4]]
            if len(pt)!=len(row):break
            texts.append(pt)
        if len(texts)==len(cipher):out.append(dict(key=key,text=texts))
    return out

def solve(cipher,label,K=27,A=27,domain=DOMAIN,fault=0,key=None,cap=90):
    p=G/f'decode/{label}.txt';p.parent.mkdir(parents=True,exist_ok=True);p.write_text(str(len(cipher))+'\n'+'\n'.join(str(len(b))+' '+' '.join(map(str,b)) for b in cipher)+'\n')
    args=[str(G/'decode_engine'),str(K),str(A),str(domain),str(fault)]+([] if key is None else [str(key)])
    tick=time.monotonic();result=subprocess.run(args,input=p.read_text(),text=True,capture_output=True,timeout=cap,check=True);obj=json.loads(result.stdout);out=G/f'decode/{label}.json';write(out,obj)
    receipt=dict(label=label,seconds=time.monotonic()-tick,input=pin(p),output=pin(out),domain=domain,K=K,A=A,fault=fault,supplied_key=key,visits=obj['visits'],legal_keys=obj['legal_keys'])
    with (G/'decode_calls.jsonl').open('a') as f:f.write(json.dumps(receipt,sort_keys=True)+'\n')
    return obj,receipt

def controls():
    clock('stage3_decoder_controls_start')
    write(R/'DECODE_FREEZE1065.json',dict(before_controls=True,machine='SD_TRIPLE',domain=DOMAIN,reason='Conservative provisional SINGLE_FRAGILE: single-removal certificate gaps at0/10/17 are UNKNOWN, not asserted legal partitions. Decoder does not rely on any copy assumption.',source_model=pin(ROOT/'scripts/m82_1061_models.py'),engine=pin(ROOT/'scripts/rt1065_decode_v3.cpp'),adapter=pin(pathlib.Path(__file__)),law='Exact symbolic census over disjoint paid reset-digit domains, not a per-key loop. First2^24ranks have identity block permutation because2^24<6^27. At each observed card its initial triple is known; branch over at most3 possible source readers and intersect their initial-permutation domains. Complete leaves partition compatible keys; bounded base6 digit DP counts every remaining reset rank exactly. Exact frozen SD_TRIPLE mixed-factoradic reset; generators first-triple cycle/swap and whole-block cycle/swap, chosen by source rank mod4; fixed81/82; readers0..24,81,82; emit then act; reset every body.',selector='lexicographically smallest legal paid reset key; no score, book, source offset or crib used by solver',cap_seconds_per_call=90,gate='Fresh4plants+4 common-label-permutation isomorph nulls, all outputs sealed before reveal. >=3/4 at98% plus certified residual ciphertext-equivalence, exact re-encryption all9 bodies. If a cohort has unique plaintext require exact;null emissions0. Pilot4/4 required first.',keys='No quotient of paid factoradic ranks. Count every key; compare all recovered plaintexts directly to determine uniqueness. Full-size outputs retain first text and count all keys; reduced outputs retain full key/text census.',null_law='One fresh random common permutation of all83 ciphertext labels. Preserves every equality and copy isomorph under common conjugacy; no histogram exchangeability or contrast claim.',pilot_sources=[63010,63011],gate_sources=[63004,63005,63006,63007],pilot_seeds=[1065380000+i for i in range(4)],gate_seeds=[1065480000+i for i in range(4)],eye_null_seeds=[1065900000+i for i in range(4)],eye='One exhaustive run only if fresh gate passes; four actual-parent isomorph nulls sealed and pushed first.',readability='No score selects keys. Any null legal emission fails. Natural-prose truth readability is source construction, synthetic only.'))
    subprocess.run(['clang++','-O2','-std=c++17',str(ROOT/'scripts/rt1065_decode_v3.cpp'),'-o',str(G/'decode_engine')],check=True,env=dict(os.environ,TMPDIR=str(G),TMP=str(G),TEMP=str(G)))
    rows=[];caught={1:False,2:False,3:False}
    for k in range(12):
        rng=random.Random(1065460000+k);K=3;A=5;domain=6**K-(7 if k%2 else 0);key=rng.randrange(domain);text=[[rng.randrange(A) for _ in range(8)] for _ in range(3)];cipher=physical(key,text,K,A)
        expected=oracle(cipher,K,A,domain);actual,receipt=solve(cipher,f'control{k}',K,A,domain);assert actual['witnesses']==expected
        mutant=[]
        for f in [1,2,3]:
            obj,r=solve(cipher,f'fault{k}_{f}',K,A,domain,fault=f);diff=obj['witnesses']!=expected;caught[f]|=diff;mutant.append(dict(fault=f,caught=diff,call=r))
        rows.append(dict(seed=1065460000+k,key=key,legal_keys=len(expected),call=receipt,faults=mutant))
    full=[]
    for k in range(4):
        rng=random.Random(1065470000+k);key=rng.randrange(DOMAIN);text=[[rng.randrange(27) for _ in range(n)] for n in L];cipher=physical(key,text);obj,r=solve(cipher,f'full_key{k}',key=key);assert obj['text']==text and obj['legal_keys']==1;assert physical(key,obj['text'])==cipher;full.append(dict(seed=1065470000+k,key=key,call=r))
    assert all(caught.values());write(R/'DECODE_CONTROLS1065.json',dict(status='PASS',reduced_cases=rows,fault_classes_caught=caught,full_size_supplied_key=full,reduced_census_key_text_comparisons=len(rows),independent_oracle='Literal full83-card forward tables versus circular triple/block native engine; reduced full-domain comparison retains every key and text.'))
    # A complete unknown-key synthetic call gives a measured price and native
    # packet witness audit before any pilot/gate or Eye run.
    obj,r=solve(cipher,'price_full',cap=120);assert obj['legal_keys']>0 and physical(obj['first_key'],obj['text'])==cipher
    write(R/'PRICE1065.json',dict(machine='SD_TRIPLE',call=r,selected_reencrypts=True,scope='Measured complete2^24-key synthetic call, one numerical worker; not an upper bound.'));clock('stage3_decoder_controls_checkpoint',price=r['seconds'],legal_keys=obj['legal_keys'])
if __name__=='__main__':controls()
