"""Exact pooled-support screen for a single carried-phase fractionation model.

Reads only the isolated first-eight snapshot, and only after exclusive STARTED.
No language scoring, native optimizer, old result body, RAW or ninth access.
"""
from collections import Counter
from itertools import permutations
import hashlib, json, random, re, time
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
BRIEF=ROOT/'scratch/luna_breadth_brief_v3.md'
INPUT=ROOT/'scratch/luna_first_eight_input_v1.json'
EXPECTED_LENGTHS=(98,102,117,101,136,123,118,119)
ALPHABET_CAP=30
CONTROL_SEED=990401
PROCESS_CAP_SECONDS=55.0

def digest(path):
    b=Path(path).read_bytes()
    return {'path':str(Path(path).resolve()),'sha256':hashlib.sha256(b).hexdigest(),'size_bytes':len(b)}

def expected_input_sha():
    text=BRIEF.read_text(encoding='utf-8')
    match=re.search(r'Exact path: scratch/luna_first_eight_input_v1\.json\s+SHA256: ([0-9a-f]{64})',text)
    if not match: raise ValueError('expected isolated-input SHA field is missing from brief')
    return match.group(1)

def expand(labels,max_label=83):
    digits=[]
    for x in labels:
        if type(x) is not int or not 0<=x<max_label: raise ValueError('input labels outside declared range')
        digits.extend((x//25,(x//5)%5,x%5))
    return digits

def chunks(length,period,phase):
    if length<1 or period<1 or not 0<=phase<period: raise ValueError('invalid block schedule')
    width=period-phase if phase else period
    at=0; out=[]
    while at<length:
        w=min(width,length-at); out.append((at,w)); at+=w; width=period
    return out

def direct_decode(digits,period,phase,length):
    if len(digits)!=3*length: raise ValueError('transposed stream must retain 3 digits per token')
    out=[]
    for at,w in chunks(length,period,phase):
        block=digits[3*at:3*(at+w)]
        out.extend(25*block[j]+5*block[w+j]+block[2*w+j] for j in range(w))
    return out

def direct_encode(values,period,phase):
    out=[]
    for at,w in chunks(len(values),period,phase):
        triples=[(v//25,(v//5)%5,v%5) for v in values[at:at+w]]
        out.extend(triples[j][axis] for axis in range(3) for j in range(w))
    return out

def digit_labels(digits):
    if len(digits)%3: raise ValueError('triple boundary')
    return [25*digits[i]+5*digits[i+1]+digits[i+2] for i in range(0,len(digits),3)]

def direct_transform(digit_bodies,period,initial_phase,direction='forward'):
    out=[]; prior=0
    for source in digit_bodies:
        d=source if direction=='forward' else list(reversed(source))
        phase=(initial_phase+prior)%period
        out.append(direct_decode(d,period,phase,len(source)//3))
        prior+=len(source)//3
    return out

def precompute_masks(digit_bodies):
    all_masks=[]
    for body in digit_bodies:
        n=len(body)//3; per_start=[]
        for start in range(n):
            by_width=[0]*(n-start+1)
            for width in range(1,n-start+1):
                off=3*start; span=body[off:off+3*width]; mask=0
                for j in range(width):
                    v=25*span[j]+5*span[width+j]+span[2*width+j]
                    mask|=1<<v
                by_width[width]=mask
            per_start.append(by_width)
        all_masks.append(per_start)
    return all_masks

def mask_for_setting(masks,lengths,period,phase,direction_index):
    union=0; prior=0
    for i,n in enumerate(lengths):
        p=(phase+prior)%period
        for at,w in chunks(n,period,p): union|=masks[direction_index][i][at][w]
        prior+=n
    return union.bit_count()

def long_period_plans(lengths):
    """T>N quotient: no interior boundary, or one body-interior cut."""
    yield ('no_cut',None,[[(0,n)] for n in lengths])
    prefix=0
    for bi,n in enumerate(lengths):
        for local in range(1,n):
            x=prefix+local
            plans=[[(0,m)] for m in lengths]
            plans[bi]=[(0,local),(local,n-local)]
            yield (f'cut_after_global_{x}',x,plans)
        prefix+=n

def mask_for_plan(masks,lengths,plans,direction_index):
    union=0
    for i,blocks in enumerate(plans):
        for at,w in blocks: union|=masks[direction_index][i][at][w]
    return union.bit_count()

def direct_for_plan(digit_bodies,plans,direction_index):
    out=[]
    for body,blocks in zip(digit_bodies,plans):
        d=body if direction_index==0 else list(reversed(body)); decoded=[]
        for at,w in blocks:
            span=d[3*at:3*(at+w)]
            decoded.extend(25*span[j]+5*span[w+j]+span[2*w+j] for j in range(w))
        out.append(decoded)
    return out

def synthetic_controls():
    rng=random.Random(CONTROL_SEED)
    roundtrip_cases=0; mask_crosschecks=0
    # Tiny exhaustive schedule checks, including short first/final blocks.
    for lengths in ((1,), (2,3), (1,4,7)):
        values=[[rng.randrange(125) for _ in range(n)] for n in lengths]
        for T in range(1,14):
            for phase0 in range(T):
                phases=[]; prior=0
                for n in lengths: phases.append((phase0+prior)%T); prior+=n
                for direction in (0,1):
                    raw=[]
                    for body,p in zip(values,phases):
                        d=direct_encode(body,T,p)
                        if direction: d.reverse()
                        raw.append(d)
                    got=[]
                    for body,d,p in zip(values,raw,phases):
                        d=list(reversed(d)) if direction else d
                        got.append(direct_decode(d,T,p,len(body)))
                    if got!=values: raise RuntimeError('tiny direct roundtrip failed')
                    read=[list(reversed(b)) if direction else b for b in raw]
                    masks=precompute_masks(read)
                    mask_support=mask_for_setting([masks],lengths,T,phase0,0)
                    direct_support=len({x for b in got for x in b})
                    if mask_support!=direct_support: raise RuntimeError('tiny direct/mask support mismatch')
                    roundtrip_cases+=1; mask_crosschecks+=1
    # Four eight-body synthetic plants exercise exact fixed-shape boundary behavior.
    lengths=EXPECTED_LENGTHS
    for ix,(T,phase0,direction) in enumerate(((2,1,0),(7,5,1),(67,63,0),(136,135,1))):
        key=rng.sample(range(125),30); inverse={v:i for i,v in enumerate(key)}
        plain=[[rng.randrange(30) for _ in range(n)] for n in lengths]
        plain[0][:30]=list(range(30))
        prior=0; ciphers=[]; phases=[]
        for body in plain:
            p=(phase0+prior)%T; phases.append(p); prior+=len(body)
            ds=direct_encode([key[c] for c in body],T,p)
            if direction: ds.reverse()
            ciphers.append(digit_labels(ds))
        recovered=[]; prior=0
        for cipher,n in zip(ciphers,lengths):
            d=expand(cipher,125)
            if direction: d.reverse()
            p=(phase0+prior)%T; prior+=n
            recovered.append(direct_decode(d,T,p,n))
        decoded=[[inverse[v] for v in b] for b in recovered]
        if decoded!=plain or len({v for b in recovered for v in b})!=30:
            raise RuntimeError('fixed-shape planted known-key control failed')
    # Exhaustively validate T>N quotient on short synthetic body lengths.
    lengths=(4,5,3); values=[[rng.randrange(125) for _ in range(n)] for n in lengths]
    quotient_cases=0
    for T in range(sum(lengths)+1,41):
        for phase0 in range(T):
            prior=0; phases=[]
            for n in lengths: phases.append((phase0+prior)%T); prior+=n
            direct_plan=[chunks(n,T,p) for n,p in zip(lengths,phases)]
            first=(T-phase0) if phase0 else T
            if first>=sum(lengths): key=('no_cut',None)
            else:
                prefix=0; cut=None
                for bi,n in enumerate(lengths):
                    if prefix<first<prefix+n: cut=('cut_after_global_'+str(first),first); break
                    prefix+=n
                key=cut if cut else ('no_cut',None)
            if key[0]=='no_cut': quotient=[[(0,n)] for n in lengths]
            else:
                x=key[1]; prefix=0; quotient=[[(0,n)] for n in lengths]
                for bi,n in enumerate(lengths):
                    if prefix<x<prefix+n:
                        local=x-prefix; quotient[bi]=[(0,local),(local,n-local)]; break
                    prefix+=n
            if direct_plan!=quotient: raise RuntimeError('T>N single-cut quotient mismatch')
            quotient_cases+=1
    return {'status':'PASS_SYNTHETIC','seed':CONTROL_SEED,'tiny_roundtrip_and_mask_cases':roundtrip_cases,
        'fixed_shape_plants':4,'long_period_quotient_cases':quotient_cases,
        'scope':'synthetic only; no actual input, result, or native optimizer'}

def write_exclusive(path,obj):
    with Path(path).open('x',encoding='utf-8',newline='\n') as f:
        json.dump(obj,f,indent=2,ensure_ascii=False); f.write('\n')

def main():
    outdir=Path(__file__).resolve().parent
    if any((outdir/name).exists() for name in ('STARTED.json','support_rows.csv','result.json','COMPLETION.json')):
        raise FileExistsError('attempt output already exists')
    expected=expected_input_sha()  # Parse the literal from the brief, not from input bytes.
    source_ids=[digest(Path(__file__)),digest(ROOT/'scripts/breadth_fractionation.py'),
                digest(ROOT/'scripts/breadth_first_eight_screen.py'),digest(BRIEF)]
    controls=synthetic_controls()
    lengths=EXPECTED_LENGTHS; N=sum(lengths)
    settings={'periods_le_N':list(range(1,N+1)),'phases_per_period':'all 0..T-1',
        'long_period_quotient':'T>N has no interior cut or one cut strictly inside one body; enumerate every such partition once',
        'directions':['forward','reverse_each_complete_body_digit_stream'],
        'phase_policy':'one common initial phase; advance by prior payload token counts only; omitted markers consume zero',
        'message_boundary_policy':'truncate blocks at each body boundary; first width T-phase (T if phase0), then T; final actual short width',
        'codebook_assumption':'one shared injective coordinate triple per plaintext character; pooled support cap 30',
        'candidate_count':2*(N*(N+1)//2 + 1 + sum(n-1 for n in lengths)),
        'expected_period_phase_direction_count':2*(N*(N+1)//2),
        'expected_T_gt_N_quotient_count':2*(1+sum(n-1 for n in lengths)),
        'decision':'exact necessary condition: zero support<=30 survivors excludes only this model; any survivor is compatibility only',
        'process_cap_seconds':PROCESS_CAP_SECONDS,'seed':CONTROL_SEED}
    started={'schema':'carried-phase-fractionation-start-v1','status':'STARTED',
        'hypothesis':'base-five coordinate row fractionation with one shared phase continued across the eight payload bodies',
        'input_expected':{'path':str(INPUT.resolve()),'sha256_from_brief':expected,'body_count':8,'trigram_count':914},
        'authorities':source_ids,'settings':settings,'synthetic_controls':controls,
        'actual_read_follows_exclusive_marker':True}
    write_exclusive(outdir/'STARTED.json',started)

    began=time.monotonic()
    blob=INPUT.read_bytes(); observed=hashlib.sha256(blob).hexdigest()
    if observed!=expected: raise ValueError('isolated first-eight SHA differs from literal brief digest')
    obj=json.loads(blob); rows=obj.get('body_rows')
    if not isinstance(rows,list) or len(rows)!=8: raise ValueError('expected eight body_rows')
    names=[r[0] for r in rows]; labels=[r[1] for r in rows]
    if len(set(names))!=8 or tuple(map(len,labels))!=EXPECTED_LENGTHS or sum(map(len,labels))!=914:
        raise ValueError('input names/lengths disagree with frozen eight-body shape')
    digit_bodies=[expand(b) for b in labels]; N=sum(map(len,labels))
    oriented=[[body,list(reversed(body))] for body in digit_bodies]
    masks=[precompute_masks([pair[d] for pair in oriented]) for d in range(2)]
    hist=Counter(); survivors=[]; per_period={}; rows_written=0; complete=True
    csv_path=outdir/'support_rows.csv'
    with csv_path.open('x',encoding='ascii',newline='') as csv:
        csv.write('period,phase_or_cut,direction,support\n')
        def record(period,phase_name,direction,support):
            nonlocal rows_written
            csv.write(f'{period},{phase_name},{direction},{support}\n')
            rows_written+=1; hist[support]+=1
            tag=str(period)
            per_period[tag]=min(per_period.get(tag,125),support)
            if support<=ALPHABET_CAP: survivors.append({'period':period,'phase_or_cut':phase_name,'direction':direction,'pooled_support':support})
        for T in range(1,N+1):
            min_for_T=125
            for phase in range(T):
                for d,dirname in enumerate(('forward','reverse')):
                    support=mask_for_setting(masks,EXPECTED_LENGTHS,T,phase,d)
                    record(T,phase,dirname,support); min_for_T=min(min_for_T,support)
                if rows_written%512==0 and time.monotonic()-began>PROCESS_CAP_SECONDS:
                    complete=False; break
            per_period[str(T)]=min_for_T
            if not complete: break
        if complete:
            for plan_name,cut,plans in long_period_plans(EXPECTED_LENGTHS):
                for d,dirname in enumerate(('forward','reverse')):
                    record(f'>{N}',plan_name,dirname,mask_for_plan(masks,EXPECTED_LENGTHS,plans,d))
                    if rows_written%512==0 and time.monotonic()-began>PROCESS_CAP_SECONDS:
                        complete=False; break
                if not complete: break
    expected_total=settings['candidate_count']
    status='EXACT_COMPLETED' if complete and rows_written==expected_total else 'UNKNOWN_PROCESS_CAP'
    result={'schema':'carried-phase-fractionation-result-v1','status':status,
        'scope':{'isolated_first_eight_only':True,'ninth_read_or_decoded':False,'private_fixture_read':False,
                 'input_identity':{'path':str(INPUT.resolve()),'sha256':observed,'size_bytes':len(blob)},
                 'plaintext_or_key_recovered':False},
        'settings':settings,'authorities':source_ids,'synthetic_controls':controls,
        'rows_completed':rows_written,'rows_expected':expected_total,'full_support_histogram':dict(sorted(hist.items())),
        'min_support_completed_rows':min(hist) if hist else None,
        'per_period_minimum_support':per_period,'survivors_support_le_30':survivors,
        'support_rows_file':'support_rows.csv','elapsed_seconds':round(time.monotonic()-began,3),
        'conclusion':('zero survivors: exact exclusion of this carried-phase injective codebook model only' if status=='EXACT_COMPLETED' and not survivors else
                      'survivors are compatibility only; no codebook/plaintext follows' if status=='EXACT_COMPLETED' else
                      'UNKNOWN: process cap reached; partial histogram is not an exclusion')}
    write_exclusive(outdir/'result.json',result)
    completion={'schema':'carried-phase-fractionation-completion-v1','status':status,
        'started_sha256':digest(outdir/'STARTED.json')['sha256'],'result':digest(outdir/'result.json'),
        'support_rows':digest(csv_path)}
    write_exclusive(outdir/'COMPLETION.json',completion)
    print(json.dumps({'status':status,'rows_completed':rows_written,'rows_expected':expected_total,
                      'minimum_support':result['min_support_completed_rows'],'survivor_count':len(survivors),
                      'elapsed_seconds':result['elapsed_seconds']},sort_keys=True))

if __name__=='__main__': main()
