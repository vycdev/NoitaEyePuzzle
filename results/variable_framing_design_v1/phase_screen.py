"""Synthetic-only exact screen for a fixed-period block framing with body phase."""
from datetime import datetime, timezone
from pathlib import Path
import hashlib, itertools, json, random

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent / 'attempt_05'
LENGTHS = (98,102,117,101,136,123,118,119)
PERMS = tuple(itertools.permutations(range(3)))

def save(name, obj):
    with (OUT/name).open('x', encoding='utf-8', newline='\n') as f:
        json.dump(obj, f, indent=2); f.write('\n')

def digits(values, perm=(0,1,2)):
    return [((v//25, v//5%5, v%5)[j]) for v in values for j in perm]

def widths(n, period, phase):
    assert 1 <= period <= n and 0 <= phase < period
    if phase == 0: return [min(period, n-i) for i in range(0,n,period)]
    out=[phase]; rem=n-phase
    out += [min(period, rem-i) for i in range(0,rem,period)]
    return out

def encode(values, period, phase, perm, reverse):
    ds=[]; at=0
    for w in widths(len(values),period,phase):
        block=values[at:at+w]; at+=w
        rows=[[(v//25,v//5%5,v%5)[j] for j in perm] for v in block]
        ds.extend(rows[i][k] for k in range(3) for i in range(w))
    if reverse: ds=ds[::-1]
    return [25*ds[i]+5*ds[i+1]+ds[i+2] for i in range(0,len(ds),3)]

def decode(ds, n, period, phase, perm, reverse):
    if len(ds)!=3*n: raise ValueError('incomplete digit stream')
    if reverse: ds=ds[::-1]
    result=[]; at=0
    for w in widths(n,period,phase):
        block=ds[at:at+3*w]; at+=3*w
        for i in range(w):
            coords=[block[k*w+i] for k in range(3)]
            canonical=[0]*3
            for j,c in zip(perm,coords): canonical[j]=c
            result.append(25*canonical[0]+5*canonical[1]+canonical[2])
    return result

def min_support(body):
    n=len(body); best=n; arg=None
    for perm in PERMS:
        for rev in (False,True):
            ds=digits(body,perm)
            if rev: ds=ds[::-1]
            for period in range(1,n+1):
                for phase in range(period):
                    got=decode(ds,n,period,phase,perm,rev)
                    support=len(set(got))
                    if support<best: best,arg=support,(perm,rev,period,phase)
    return best,arg

def main():
    OUT.mkdir(exist_ok=False)
    save('STARTED.json', {'utc':datetime.now(timezone.utc).isoformat(),
      'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
      'scope':'synthetic controls only; no Eye input opened',
      'model':'For each body independently choose fixed period B and phase q in 0..B-1. q=0 means full B blocks from position zero; q>0 means an initial q-token block followed by B-token blocks; final block is short. For each block, split its 3w canonical base-5 digits into three consecutive width-w rows and zip columns. Try all six digit-slot permutations, whole-stream direction, B=1..n, q=0..B-1.',
      'bound':'Exact finite per-body minimum number of distinct decoded triples. A shared injective alphabet of size K requires every body minimum <=K; any minimum>K excludes this model. This is necessary only.',
      'candidate_count_eight_lengths':sum(12*sum(range(1,n+1)) for n in LENGTHS),
      'control_domain':'full 125-triple cube'})
    rng=random.Random(20261006); cases=0; phased=0; domain=set()
    for n in range(1,33):
      expected=[(37*i+11)%125 for i in range(n)]
      for period in range(1,n+1):
       for phase in range(period):
        for perm in PERMS:
         for rev in (False,True):
          cipher=encode(expected,period,phase,perm,rev)
          assert decode(digits(cipher),n,period,phase,perm,rev)==expected
          domain.update(expected); cases+=1; phased += phase!=0
    # Explicit full-space fixtures complement the shorter boundary sweep.
    full=list(range(125))
    for B,q,perm,rev in ((13,0,(0,1,2),False),(17,5,(2,0,1),True),
                         (125,64,(1,2,0),False),(125,0,(2,1,0),True)):
      assert decode(digits(encode(full,B,q,perm,rev)),len(full),B,q,perm,rev)==full
    assert set(full)==set(range(125))
    # Phase-specific plants are also checked at the support-bound level.
    plants=[]
    for n,B,q,size in ((29,7,3,27),(31,11,8,30),(32,5,1,27)):
      key=rng.sample(range(125),size); ids=[rng.randrange(size) for _ in range(n)]; ids[:size]=range(size)
      plain=[key[i] for i in ids]; body=encode(plain,B,q,(2,0,1),True)
      got=decode(digits(body),n,B,q,(2,0,1),True); assert got==plain
      bound,arg=min_support(body)
      assert bound<=size
      plants.append({'n':n,'period':B,'phase':q,'alphabet_size':size,'minimum_support':bound,'planted_setting_in_menu':True,'known_key_roundtrip':True})
    nulls=[]
    for i in range(1):
      n=60; size=27; key=rng.sample(range(125),size)
      ids=[rng.randrange(size) for _ in range(n)]; ids[:size]=range(size)
      source=encode([key[j] for j in ids],9,3,(0,1,2),False)
      shuffled=source[:]; rng.shuffle(shuffled)
      bound,arg=min_support(shuffled)
      nulls.append({'length':n,'alphabet_cap':size,'minimum_support':bound,
        'digit_counts_preserved':sorted(source)==sorted(shuffled),'rejects_cap':bound>size})
    result={'status':'PASS_SYNTHETIC','roundtrip_cases':cases,'nonzero_phase_cases':phased,
      'full_domain_roundtrips':4,
      'full125_domain_exercised':True,'phase_plants':plants,'digit_shuffle_nulls':nulls,
      'model_limit':'Fixed period after one initial partial block; does not allow later variable block lengths, state changes, or arbitrary transposition.',
      'discrimination_assessment':'This phase-only relaxation is still falsifiable by the exact support bound. Allowing every subsequent block length 1..B instead would admit arbitrary compositions and is materially more permissive; support minimization then becomes a set-valued segmentation problem and synthetic fits would be weak evidence.'}
    save('result.json',result)
    save('COMPLETION.json',{'status':'PASS_SYNTHETIC','result_sha256':hashlib.sha256((OUT/'result.json').read_bytes()).hexdigest()})
    print(json.dumps(result))

if __name__=='__main__': main()
