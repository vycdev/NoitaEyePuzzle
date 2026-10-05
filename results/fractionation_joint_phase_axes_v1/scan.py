"""Joint screen: common within-glyph S3 permutation + carried-phase fractionation.

Only the isolated first-eight projection is read, after exclusive STARTED.
Identity axis and reset-phase menus are intentionally excluded as already closed.
"""
from collections import Counter
from itertools import permutations
import hashlib, json, random, re, sys, time
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
BRIEF=ROOT/'scratch/luna_breadth_brief_v3.md'
INPUT=ROOT/'scratch/luna_first_eight_input_v1.json'
PRIOR_AXES=ROOT/'scripts/fractionation_gap_independent.py'
PRIOR_PHASE=ROOT/'results/fractionation_carried_phase_v1/scan.py'
LENGTHS=(98,102,117,101,136,123,118,119)
N=sum(LENGTHS); CAP=30; SEED=991104; PROCESS_CAP=55.0
ALL_PERMS=tuple(permutations(range(3))); IDENTITY=(0,1,2)
AXIS_CASES=tuple(p for p in ALL_PERMS if p!=IDENTITY)

def ident(path):
    data=Path(path).read_bytes()
    return {'path':str(Path(path).resolve()),'sha256':hashlib.sha256(data).hexdigest(),'size_bytes':len(data)}

def expected_sha_from_brief():
    text=BRIEF.read_text(encoding='utf-8')
    m=re.search(r'Exact path: scratch/luna_first_eight_input_v1\.json\s+SHA256: ([0-9a-f]{64})',text)
    if not m: raise ValueError('literal input SHA field absent from brief')
    return m.group(1)

def digits_for_label(label,limit=125):
    if type(label) is not int or not 0<=label<limit: raise ValueError('cipher label outside declared range')
    return (label//25,(label//5)%5,label%5)

def glyph_permute(bodies,perm,limit=125):
    # The same coordinate-position permutation is applied within every glyph.
    return [[d for label in body for d in (digits_for_label(label,limit)[i] for i in perm)] for body in bodies]

def digits_of_values(values):
    out=[]
    for v in values:
        if type(v) is not int or not 0<=v<125: raise ValueError('synthetic coordinate triple outside 0..124')
        out.extend((v//25,(v//5)%5,v%5))
    return out

def labelize(digits):
    if len(digits)%3: raise ValueError('digit stream not trigram aligned')
    return [25*digits[i]+5*digits[i+1]+digits[i+2] for i in range(0,len(digits),3)]

def chunks(n,T,phase):
    if n<1 or T<1 or not 0<=phase<T: raise ValueError('bad chunk parameters')
    at=0; width=T-phase if phase else T; out=[]
    while at<n:
        w=min(width,n-at); out.append((at,w)); at+=w; width=T
    return out

def direct_decode(stream,T,phase,n):
    if len(stream)!=3*n: raise ValueError('stream length mismatch')
    out=[]
    for at,w in chunks(n,T,phase):
        block=stream[3*at:3*(at+w)]
        out.extend(25*block[j]+5*block[w+j]+block[2*w+j] for j in range(w))
    return out

def direct_encode(values,T,phase):
    out=[]
    for at,w in chunks(len(values),T,phase):
        triples=[(v//25,(v//5)%5,v%5) for v in values[at:at+w]]
        out.extend(triples[j][axis] for axis in range(3) for j in range(w))
    return out

def inverse_glyph_permutation(digits,perm):
    if len(digits)%3: raise ValueError('glyph inverse alignment')
    inv=tuple(perm.index(i) for i in range(3)); out=[]
    for at in range(0,len(digits),3):
        y=digits[at:at+3]
        out.extend(y[inv[i]] for i in range(3))
    return out

def precompute_masks(digit_bodies):
    result=[]
    for body in digit_bodies:
        n=len(body)//3; starts=[]
        for at in range(n):
            widths=[0]*(n-at+1)
            for w in range(1,n-at+1):
                span=body[3*at:3*(at+w)]; mask=0
                for j in range(w): mask|=1<<(25*span[j]+5*span[w+j]+span[2*w+j])
                widths[w]=mask
            starts.append(widths)
        result.append(starts)
    return result

def mask_finite(masks,lengths,T,initial):
    pooled=0; prior=0
    for i,n in enumerate(lengths):
        phase=(initial+prior)%T
        for at,w in chunks(n,T,phase): pooled|=masks[i][at][w]
        prior+=n
    return pooled.bit_count()

def long_plans(lengths):
    yield ('no_cut',[[(0,n)] for n in lengths])
    prefix=0
    for bi,n in enumerate(lengths):
        for local in range(1,n):
            blocks=[[(0,m)] for m in lengths]
            blocks[bi]=[(0,local),(local,n-local)]
            yield (f'cut_after_global_{prefix+local}',blocks)
        prefix+=n

def mask_long(masks,plans):
    pooled=0
    for i,body_blocks in enumerate(plans):
        for at,w in body_blocks: pooled|=masks[i][at][w]
    return pooled.bit_count()

def tiny_and_plant_controls():
    rng=random.Random(SEED); checked=0; quotient=0
    tiny_lengths=((1,), (2,3), (1,4,7))
    for lengths in tiny_lengths:
        plain=[[rng.randrange(125) for _ in range(n)] for n in lengths]
        for perm in ALL_PERMS:
            for T in range(1,10):
                for initial in range(T):
                    phases=[]; prior=0
                    for n in lengths: phases.append((initial+prior)%T); prior+=n
                    for rev in (False,True):
                        observed=[]
                        for body,p in zip(plain,phases):
                            encoded=direct_encode(body,T,p)
                            if rev: encoded.reverse()
                            observed.append(labelize(inverse_glyph_permutation(encoded,perm)))
                        # Independent direct decode: apply global in-glyph permutation,
                        # then optional full digit-stream reversal, then deinterleave.
                        read=glyph_permute(observed,perm)
                        if rev: read=[list(reversed(x)) for x in read]
                        recovered=[]; prior=0
                        for stream,n in zip(read,lengths):
                            p=(initial+prior)%T; prior+=n
                            recovered.append(direct_decode(stream,T,p,n))
                        if recovered!=plain: raise RuntimeError('joint synthetic roundtrip failed')
                        masks=precompute_masks(read)
                        direct_support=len({x for b in recovered for x in b})
                        if mask_finite(masks,lengths,T,initial)!=direct_support:
                            raise RuntimeError('joint synthetic direct/mask mismatch')
                        checked+=1
    # Fixed eight-body plants use one shared 30-triple codebook and exact key.
    for ix,(T,initial,perm,rev) in enumerate(((2,1,(1,0,2),False),(7,5,(1,2,0),True),
                                               (67,63,(2,1,0),False),(136,135,(2,0,1),True))):
        key=rng.sample(range(125),30); inverse={v:i for i,v in enumerate(key)}
        plain=[[rng.randrange(30) for _ in range(n)] for n in LENGTHS]; plain[0][:30]=range(30)
        observed=[]; prior=0
        for body in plain:
            phase=(initial+prior)%T; prior+=len(body)
            encoded=direct_encode([key[c] for c in body],T,phase)
            if rev: encoded.reverse()
            observed.append(labelize(inverse_glyph_permutation(encoded,perm)))
        read=glyph_permute(observed,perm)
        if rev: read=[list(reversed(x)) for x in read]
        recovered=[]; prior=0
        for stream,n in zip(read,LENGTHS):
            phase=(initial+prior)%T; prior+=n
            recovered.append(direct_decode(stream,T,phase,n))
        if [[inverse[v] for v in body] for body in recovered]!=plain:
            raise RuntimeError('joint fixed-shape known-key plant failed')
    # Validate the T>N one-cut quotient against every phase on a short corpus.
    lengths=(3,5,4); plain=[[rng.randrange(125) for _ in range(n)] for n in lengths]
    for perm in ALL_PERMS:
        for rev in (False,True):
            for T in range(sum(lengths)+1,34):
                for initial in range(T):
                    phases=[]; prior=0; observed=[]
                    for body in plain:
                        p=(initial+prior)%T; prior+=len(body); phases.append(p)
                        encoded=direct_encode(body,T,p)
                        if rev: encoded.reverse()
                        observed.append(labelize(inverse_glyph_permutation(encoded,perm)))
                    first=T-initial if initial else T
                    plans=[[(0,n)] for n in lengths]
                    if first<sum(lengths):
                        prior=0
                        for bi,n in enumerate(lengths):
                            if prior<first<prior+n:
                                local=first-prior; plans[bi]=[(0,local),(local,n-local)]; break
                            prior+=n
                    explicit=[chunks(n,T,p) for n,p in zip(lengths,phases)]
                    if explicit!=plans: raise RuntimeError('joint long-period quotient plan mismatch')
                    read=glyph_permute(observed,perm)
                    if rev: read=[list(reversed(x)) for x in read]
                    recovered=[direct_decode(stream,T,p,n) for stream,p,n in zip(read,phases,lengths)]
                    if recovered!=plain: raise RuntimeError('joint long-period decode failed')
                    quotient+=1
    return {'status':'PASS_SYNTHETIC','seed':SEED,'tiny_full_combination_roundtrips':checked,
            'fixed_shape_plants':4,'long_period_quotient_checks':quotient,
            'permutations_in_controls':6,'scope':'synthetic only'}

def write_exclusive(path,obj):
    with Path(path).open('x',encoding='utf-8',newline='\n') as f:
        json.dump(obj,f,indent=2,ensure_ascii=False); f.write('\n')

def main():
    if sys.flags.optimize: raise RuntimeError('critical checks require Python assertions enabled')
    outdir=Path(__file__).resolve().parent
    if any((outdir/n).exists() for n in ('STARTED.json','support_rows.u8','result.json','COMPLETION.json')):
        raise FileExistsError('attempt outputs already exist')
    expected=expected_sha_from_brief()
    authorities=[ident(Path(__file__)),ident(PRIOR_AXES),ident(PRIOR_PHASE),ident(BRIEF)]
    controls=tiny_and_plant_controls()
    settings={'glyph_permutations':[list(p) for p in AXIS_CASES],
        'axis_permutation_semantics':'one fixed nonidentity coordinate-position permutation applied inside every ciphertext trigram before digit-stream reversal and deinterleaving',
        'phase_carried_periods':{'T':f'1..{N}','initial_phase':'0..T-1 all values','phase_advance':'prior payload token lengths; markers consume zero'},
        'long_period_quotient':'>N: no cut or one strict interior cut per concatenated payload, retaining body boundaries',
        'block_policy':'body boundaries truncate blocks; first width T-phase (or T at zero), following full T, final actual short',
        'directions':['forward','reverse each body complete digit stream after the common in-glyph permutation'],
        'codebook_assumption':'one shared injective coordinate triple per plaintext symbol; pooled support <=30',
        'finite_phase_cases_per_perm':2*(N*(N+1)//2),
        'long_quotient_cases_per_perm':2*(1+sum(n-1 for n in LENGTHS)),
        'cases_per_perm':2*(N*(N+1)//2+1+sum(n-1 for n in LENGTHS)),
        'total_cases':5*2*(N*(N+1)//2+1+sum(n-1 for n in LENGTHS)),
        'row_file_encoding':'one unsigned byte per case in menu order; value=pooled support 0..125; menu coordinates are deterministic from this settings object',
        'menu_order':'permutation lexicographic; direction forward then reverse; T ascending and phase ascending; then long no_cut followed by body/local cut order',
        'criterion':'zero pooled-support<=30 survivors excludes only this exact joint model; survivors are compatibility only',
        'process_cap_seconds':PROCESS_CAP,'seed':SEED}
    started={'schema':'fractionation-joint-phase-axes-start-v1','status':'STARTED',
        'hypothesis':'A common nonidentity permutation of the three digit positions within every observed cipher trigram precedes fixed-period coordinate row fractionation; period phase carries across the eight payload bodies.',
        'input_expected':{'path':str(INPUT.resolve()),'sha256_from_brief':expected,'body_count':8,'trigram_count':914},
        'authorities':authorities,'settings':settings,'synthetic_controls':controls,
        'actual_read_follows_exclusive_marker':True}
    write_exclusive(outdir/'STARTED.json',started)

    began=time.monotonic(); blob=INPUT.read_bytes(); observed=hashlib.sha256(blob).hexdigest()
    if observed!=expected: raise ValueError('input SHA differs from brief literal')
    obj=json.loads(blob); rows=obj.get('body_rows')
    if not isinstance(rows,list) or len(rows)!=8: raise ValueError('expected eight body_rows')
    names=[r[0] for r in rows]; labels=[r[1] for r in rows]
    if len(set(names))!=8 or tuple(map(len,labels))!=LENGTHS or sum(map(len,labels))!=N:
        raise ValueError('pinned body shape mismatch')
    if any(type(x) is not int or not 0<=x<83 for b in labels for x in b): raise ValueError('actual cipher label out of range')

    all_hist={}; minima={}; survivors=[]; total_rows=0; complete=True
    support_path=outdir/'support_rows.u8'; per_perm_reports=[]
    with support_path.open('xb') as rows_file:
        row_buffer=bytearray()
        for perm in AXIS_CASES:
            glyph_digits=glyph_permute(labels,perm,83)
            oriented=[[body,list(reversed(body))] for body in glyph_digits]
            masks=[precompute_masks([pair[d] for pair in oriented]) for d in range(2)]
            for d,dirname in enumerate(('forward','reverse')):
                hist=Counter(); min_support=126; min_case=None; cases_for_group=0
                for T in range(1,N+1):
                    for phase in range(T):
                        support=mask_finite(masks[d],LENGTHS,T,phase)
                        row_buffer.append(support); total_rows+=1; cases_for_group+=1; hist[support]+=1
                        if len(row_buffer)>=65536: rows_file.write(row_buffer); row_buffer.clear()
                        if support<min_support: min_support,min_case=support,{'period':T,'phase':phase}
                        if support<=CAP: survivors.append({'permutation':list(perm),'direction':dirname,'period':T,'phase':phase,'support':support})
                    if total_rows%4096==0 and time.monotonic()-began>PROCESS_CAP:
                        complete=False; break
                if complete:
                    for plan_name,plans in long_plans(LENGTHS):
                        support=mask_long(masks[d],plans)
                        row_buffer.append(support); total_rows+=1; cases_for_group+=1; hist[support]+=1
                        if len(row_buffer)>=65536: rows_file.write(row_buffer); row_buffer.clear()
                        if support<min_support: min_support,min_case=support,{'long_period':plan_name}
                        if support<=CAP: survivors.append({'permutation':list(perm),'direction':dirname,'phase_or_cut':plan_name,'support':support})
                        if total_rows%4096==0 and time.monotonic()-began>PROCESS_CAP:
                            complete=False; break
                key=f'{perm}:{dirname}'
                all_hist[key]=dict(sorted(hist.items())); minima[key]={'support':min_support,'case':min_case}
                per_perm_reports.append({'permutation':list(perm),'direction':dirname,'cases':cases_for_group,
                    'minimum_support':min_support,'histogram':dict(sorted(hist.items()))})
                if not complete: break
            if not complete: break
        if row_buffer: rows_file.write(row_buffer)
    expected_total=settings['total_cases']
    status='EXACT_COMPLETED' if complete and total_rows==expected_total else 'UNKNOWN_PROCESS_CAP'
    result={'schema':'fractionation-joint-phase-axes-result-v1','status':status,
        'scope':{'isolated_first_eight_only':True,'ninth_read_or_decoded':False,'private_fixture_read':False,
            'input_identity':{'path':str(INPUT.resolve()),'sha256':observed,'size_bytes':len(blob)},
            'plaintext_or_key_recovered':False,'identity_permutation_screen_repeated':False,'phase_reset_screen_repeated':False},
        'settings':settings,'authorities':authorities,'synthetic_controls':controls,
        'cases_completed':total_rows,'cases_expected':expected_total,'per_permutation_direction':per_perm_reports,
        'histograms':all_hist,'minima':minima,'all_survivors_support_le_30':survivors,
        'support_vector_file':'support_rows.u8','support_vector_bytes_per_row':1,
        'support_vector_order':settings['menu_order'],'elapsed_seconds':round(time.monotonic()-began,3),
        'conclusion':('zero survivors: excludes only the frozen joint nonidentity-axis-permutation plus carried-phase model' if status=='EXACT_COMPLETED' and not survivors else
            'survivors are compatibility only, not a codebook/plaintext' if status=='EXACT_COMPLETED' else
            'UNKNOWN: cap reached; partial support summaries do not exclude')}
    write_exclusive(outdir/'result.json',result)
    completion={'schema':'fractionation-joint-phase-axes-completion-v1','status':status,
        'started_sha256':ident(outdir/'STARTED.json')['sha256'],'result':ident(outdir/'result.json'),
        'support_vector':ident(support_path)}
    write_exclusive(outdir/'COMPLETION.json',completion)
    print(json.dumps({'status':status,'cases_completed':total_rows,'cases_expected':expected_total,
        'survivors':len(survivors),'global_minimum':min((x['minimum_support'] for x in per_perm_reports),default=None),
        'elapsed_seconds':result['elapsed_seconds']},sort_keys=True))

if __name__=='__main__': main()
