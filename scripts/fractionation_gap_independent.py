"""Independent exact support enumerator for two separately frozen fractionation gaps."""
import argparse
from collections import Counter
import hashlib
import itertools
import json
from pathlib import Path
import random
import re
import time

ROOT=Path(__file__).resolve().parents[1]
INPUT=ROOT/'scratch/luna_first_eight_input_v1.json'
BRIEF=ROOT/'scratch/luna_breadth_brief_v3.md'
LENGTHS=[98,102,117,101,136,123,118,119]


def save(path,value):
    with path.open('x',encoding='utf-8',newline='\n') as f:
        json.dump(value,f,indent=2)
        f.write('\n')


def digits(value):
    result=[0,0,0]
    for i in (2,1,0):
        value,result[i]=divmod(value,5)
    if value:raise ValueError('not a base5 trigram')
    return result


def block_mask(stream,start,width):
    # Independently zip three coordinate rows of the chosen ciphertext block.
    offset=3*start
    rows=[stream[offset+j*width:offset+(j+1)*width] for j in range(3)]
    mask=0
    for triple in zip(*rows):
        label=0
        for d in triple:label=5*label+d
        mask |= 1<<label
    return mask


def chunks(n,period,phase):
    start=0
    while start<n:
        width=min(n-start,period-phase if phase else period)
        yield start,width
        start+=width
        phase=0


def controls():
    rng=random.Random(2026100504)
    checked=0
    for n in range(1,15):
        plain=[[rng.randrange(5) for _ in range(3)] for _ in range(n)]
        for period in range(1,19):
            for phase in range(period):
                stream=[]
                wanted=set()
                for start,width in chunks(n,period,phase):
                    block=plain[start:start+width]
                    encoded=[row[j] for j in range(3) for row in block]
                    stream.extend(encoded)
                    mask=block_mask(encoded,0,width)
                    expected={25*a+5*b+c for a,b,c in block}
                    if mask!=sum(1<<x for x in expected):raise ValueError('block plant')
                    wanted.update(expected)
                recovered=0
                for start,width in chunks(n,period,phase):
                    recovered|=block_mask(stream,start,width)
                if recovered!=sum(1<<x for x in wanted):raise ValueError('chunk plant')
                checked+=1
    return {'status':'PASS','seed':2026100504,'synthetic_roundtrips':checked}


def streams(rows,perm,reverse):
    all_streams=[]
    for _,body in rows:
        stream=[digits(c)[j] for c in body for j in perm]
        all_streams.append(stream[::-1] if reverse else stream)
    return all_streams


def cipher_axes(rows):
    cases=[]
    for perm in itertools.permutations(range(3)):
        if perm==(0,1,2):continue
        for reverse in (False,True):
            transformed=streams(rows,perm,reverse)
            for period in range(1,137):
                pooled=0
                for stream,n in zip(transformed,LENGTHS):
                    for start,width in chunks(n,period,0):
                        pooled|=block_mask(stream,start,width)
                cases.append({'permutation':list(perm),'reverse':reverse,'period':period,'support':pooled.bit_count()})
    return {'cases':cases,'histogram':dict(sorted(Counter(c['support'] for c in cases).items())),
            'minimum_support':min(c['support'] for c in cases),
            'compatible_cases':sum(c['support']<=30 for c in cases)}


def carried_phase(rows):
    results=[]
    total=sum(LENGTHS)
    for reverse in (False,True):
        transformed=streams(rows,(0,1,2),reverse)
        # Every interval is reconstructed independently. No producer cache used.
        masks=[]
        for stream,n in zip(transformed,LENGTHS):
            table={}
            for start in range(n):
                for width in range(1,n-start+1):
                    table[start,width]=block_mask(stream,start,width)
            masks.append(table)
        body_tables={}
        # Only 136 distinct short periods need per-body phase tables. For a
        # longer period a body has at most one interior cut; use interval cache.
        maximum=max(LENGTHS)
        for period in range(1,maximum+1):
            per_body=[]
            for table,n in zip(masks,LENGTHS):
                options=[]
                for phase in range(period):
                    support=0
                    for start,width in chunks(n,period,phase):support|=table[start,width]
                    options.append(support)
                per_body.append(options)
            body_tables[period]=per_body
        histogram=Counter()
        minimum=126
        witness=None
        compatible=0
        for period in range(1,total+1):
            for initial in range(period):
                phase=initial
                pooled=0
                for bi,n in enumerate(LENGTHS):
                    if period<=maximum:
                        pooled|=body_tables[period][bi][phase]
                    else:
                        cut=period-phase if phase else period
                        pooled|=(masks[bi][0,cut]|masks[bi][cut,n-cut]) if cut<n else masks[bi][0,n]
                    phase=(phase+n)%period
                size=pooled.bit_count()
                histogram[size]+=1
                compatible+=size<=30
                if size<minimum:minimum,witness=size,{'period':period,'initial_phase':initial}
        finite_cases=sum(histogram.values())
        long_hist=Counter()
        full=[table[0,n] for table,n in zip(masks,LENGTHS)]
        pooled=0
        for mask in full:pooled|=mask
        long_hist[pooled.bit_count()]+=1
        if pooled.bit_count()<minimum:minimum,witness=pooled.bit_count(),{'long_period':'no_cut'}
        compatible+=pooled.bit_count()<=30
        for bi,n in enumerate(LENGTHS):
            other=0
            for j,mask in enumerate(full):
                if j!=bi:other|=mask
            for cut in range(1,n):
                size=(other|masks[bi][0,cut]|masks[bi][cut,n-cut]).bit_count()
                long_hist[size]+=1
                compatible+=size<=30
                if size<minimum:minimum,witness=size,{'long_period':'one_cut','body_index':bi,'cut':cut}
        results.append({'reverse':reverse,'finite_cases':finite_cases,
                        'finite_histogram':dict(sorted(histogram.items())),
                        'long_representatives':sum(long_hist.values()),
                        'long_histogram':dict(sorted(long_hist.items())),
                        'minimum_support':minimum,'witness':witness,'compatible_cases':compatible})
    return results


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir',type=Path,required=True)
    args=parser.parse_args()
    out=args.output_dir
    out.mkdir(parents=True,exist_ok=False)
    expected=re.search(r'^SHA256: ([0-9a-f]{64})$',BRIEF.read_text(),re.M)[1]
    save(out/'STARTED.json',{'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
         'input_path':str(INPUT.relative_to(ROOT)),'input_sha256':expected,
         'lengths':LENGTHS,'support_cap':30,'controls_seed':2026100504,
         'cipher_axes':'5 nonidentity common S3 input permutations, then full perbody digit reversal or forward; periods1..136; resetperbody; shortlastblock.',
         'carried_phase':'Canonical digits; directionsforward/reverseperbody; T1..914 eachinitialphase0..T-1, phaseadvancesbybodylength, boundariestruncate; T>914=no_cut or onecutstrictlyinsideonebody.',
         'interpretation':'Two separate menus, not their joint product. Pooled≤30 is necessary, not decryption.',
         'input_reused':True,'ninth_read':False,'producer_imported':False,
         'outer_process_cap_seconds':60,'cap_policy':'UNKNOWN on timeout, preserve incomplete attempt.'})
    try:
        checked=controls()
        save(out/'controls.json',checked)
        blob=INPUT.read_bytes()
        if hashlib.sha256(blob).hexdigest()!=expected:raise ValueError('input hash')
        rows=json.loads(blob)['body_rows']
        if [len(c) for _,c in rows]!=LENGTHS:raise ValueError('input lengths')
        if any(type(x)!=int or not 0<=x<83 for _,c in rows for x in c):raise ValueError('input value')
        started=time.monotonic()
        result={'cipher_axes':cipher_axes(rows),'carried_phase':carried_phase(rows)}
        result['seconds']=time.monotonic()-started
        save(out/'result.json',result)
        save(out/'COMPLETION.json',{'status':'COMPLETED','result_sha256':hashlib.sha256((out/'result.json').read_bytes()).hexdigest(),'goal':'UNSOLVED'})
        print(json.dumps({'axes_min':result['cipher_axes']['minimum_support'],
                          'phase_min':[r['minimum_support'] for r in result['carried_phase']],
                          'seconds':result['seconds']}))
    except Exception as exc:
        save(out/'FAILURE.json',{'status':'UNKNOWN','error':type(exc).__name__,'detail':str(exc)})
        raise


if __name__=='__main__':main()
