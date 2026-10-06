#!/usr/bin/env python3
"""Standalone return-gap census for complement eligibility and equality closure."""
import hashlib, itertools, json, sys, time
from pathlib import Path

ROOT=Path(__file__).resolve().parents[3]
INPUT_REL='scratch/luna_first_eight_input_v1.json'
EXPECTED_SHA='f53291ab7cb87338f99a9e7c7e53cb1f5b05b6c41fa726fe187287cc8c90d8aa'
N=83
EXPECTED_NAMES=['east1','west1','east2','west2','east3','west3','east4','west4']
EXPECTED_LENGTHS=[98,102,117,101,136,123,118,119]
CAP_SECONDS=55.0
MENU_COUNT=95367


def direct_legal(pool, bodies):
    s=set(pool)
    for body in bodies:
        q=[x for x in body if x in s]
        if any(x==y for x,y in zip(q,q[1:])): return False
    return True


def gap_events(bodies):
    out=[]
    for bi,body in enumerate(bodies):
        positions={}
        for i,x in enumerate(body): positions.setdefault(x,[]).append(i)
        for x,locs in positions.items():
            for left,right in zip(locs,locs[1:]):
                interior=sorted(set(body[left+1:right]))
                out.append((bi,x,left,right,tuple(interior)))
    return out


def event_masks(events):
    return [(1<<x, sum(1<<y for y in inside)) for _,x,_,_,inside in events]


def legal_mask(poolmask, masks):
    return all(not (poolmask & xb) or (poolmask & gap) for xb,gap in masks)


def complement_legal_mask(poolmask, fullmask, masks):
    outside=fullmask ^ poolmask
    return all(not (outside & xb) or (outside & gap) for xb,gap in masks)


def eligible_mask(poolmask, fullmask, masks):
    return legal_mask(poolmask,masks) and complement_legal_mask(poolmask,fullmask,masks)


def synthetic_controls():
    checks=0; gap_count=0; partition_checks=0
    def parts(xs):
        if not xs:
            yield (); return
        h,*tail=xs
        for p in parts(tail):
            yield ((h,),)+p
            for i,b in enumerate(p): yield p[:i]+((h,)+b,)+p[i+1:]
    for n in range(1,6):
        alphabet=tuple(range(n))
        for k in range(6):
            for body in itertools.product(alphabet,repeat=k):
                events=gap_events((body,)); gap_count+=len(events)
                for m in range(1<<n):
                    pool={x for x in alphabet if m>>x&1}
                    direct=direct_legal(pool,(body,))
                masks=event_masks(events)
                poolmask=sum(1<<x for x in pool)
                gap=legal_mask(poolmask,masks)
                comp=direct_legal(set(alphabet)-pool,(body,))
                cgap=complement_legal_mask(poolmask,(1<<n)-1,masks)
                assert direct==gap and comp==cgap
                assert (direct and comp)==eligible_mask(poolmask,(1<<n)-1,masks)
                    checks+=1
                # Every legal full partition has all blocks and complements legal.
                for part in parts(list(alphabet)):
                    if all(direct_legal(b,(body,)) for b in part):
                        for b in part:
                            assert direct_legal(set(alphabet)-set(b),(body,))
                        partition_checks+=1
    # Robust body reset control: process body constraints separately but conjunctively.
    bodies=((0,1,0),(2,3,2))
    events=gap_events(bodies); masks=event_masks(events)
    for pool in [set(),{0},{1},{0,1},{2,3},{0,2},{0,1,2,3}]:
        pm=sum(1<<x for x in pool)
        assert legal_mask(pm,masks)==direct_legal(pool,bodies)
        assert eligible_mask(pm,(1<<4)-1,masks)==(direct_legal(pool,bodies) and direct_legal(set(range(4))-pool,bodies))
    return {'status':'PASS','actual_data_read':False,'source_executed':'standalone gap-event and bitset-independent integer-set checks','alphabet_range':[1,5],'body_length_range':[0,5],'subset_projection_vs_gap_checks':checks,'synthetic_return_events':gap_count,'legal_full_partition_complement_checks':partition_checks,'reset_body_control':'two independent bodies checked conjunctively'}


def extract_bodies(d):
    # Accommodate the frozen input's list-of-records envelope without imposing a
    # producer-specific parser assumption before the gated read.
    records=None
    if isinstance(d,dict) and isinstance(d.get('body_rows'),list):
        records=[{'name':row[0],'labels':row[1]} for row in d['body_rows'] if isinstance(row,list) and len(row)==2]
    for key in ('bodies','body_records','sequences','records','outputs'):
        val=d.get(key) if isinstance(d,dict) else None
        if isinstance(val,list) and val and all(isinstance(x,dict) for x in val):
            if all(('name' in x) for x in val): records=val; break
    if records is None and isinstance(d,list) and all(isinstance(x,dict) for x in d): records=d
    if records is None: raise ValueError('unrecognized body-record envelope')
    bodies=[]; names=[]
    for r in records:
        name=r.get('name')
        seq=None
        for k in ('labels','sequence','values','trigrams','body','output'):
            if isinstance(r.get(k),list): seq=r[k]; break
        if seq is None: raise ValueError('body sequence field not found')
        names.append(name); bodies.append(tuple(seq))
    return names,bodies


def close_equalities(n, events):
    comps=[{i} for i in range(n)]; witnesses=[]
    changed=True
    while changed:
        changed=False
        for bi,x,left,right,inside in events:
            if not inside: continue
            containing=[c for c in comps if any(y in c for y in inside)]
            if len(containing)!=1 or not all(y in containing[0] for y in inside): continue
            c=containing[0]
            if x in c: continue
            xc=next(c0 for c0 in comps if x in c0)
            merged=set(c)|set(xc)
            witnesses.append({'body_index':bi,'body_name':EXPECTED_NAMES[bi] if bi<len(EXPECTED_NAMES) else str(bi),'left':left,'right':right,'repeated_label':x,'interior_distinct_labels':list(inside),'forced_component_before':sorted(c),'merged_component':sorted(merged)})
            comps[:]=[c0 for c0 in comps if not (c0 & merged)]
            comps.append(merged); changed=True
    return sorted((sorted(c) for c in comps),key=lambda c:c[0]),witnesses


def enumerate_actual():
    started=time.monotonic(); deadline=started+CAP_SECONDS
    p=ROOT/INPUT_REL; raw=p.read_bytes(); digest=hashlib.sha256(raw).hexdigest()
    if digest!=EXPECTED_SHA: raise RuntimeError('input SHA256 mismatch')
    d=json.loads(raw); names,bodies=extract_bodies(d)
    if names!=EXPECTED_NAMES or [len(b) for b in bodies]!=EXPECTED_LENGTHS: raise RuntimeError('body names/lengths mismatch')
    ev=gap_events(bodies)
    masks=event_masks(ev)
    if len(ev)!=419: raise RuntimeError(f'return-event count {len(ev)} != 419')
    if any(not inside for _,_,_,_,inside in ev): raise RuntimeError('empty return gap: no full legal partition possible')
    legal_counts={1:0,2:0,3:0}; eligible_counts={1:0,2:0,3:0}; L=[0]*N
    eligible=[]; stream=hashlib.sha256(); tested=0
    fullmask=(1<<N)-1
    for size in (1,2,3):
        for pool in itertools.combinations(range(N),size):
            if time.monotonic()>deadline: raise TimeoutError('55-second total cap')
            poolmask=sum(1<<x for x in pool)
            legal=legal_mask(poolmask,masks)
            comp_legal=complement_legal_mask(poolmask,fullmask,masks)
            full=legal and comp_legal
            stream.update(bytes((size,*pool,int(legal),int(full))))
            tested+=1
            if legal: legal_counts[size]+=1
            if full:
                eligible_counts[size]+=1; eligible.append(pool)
                for x in pool: L[x]+=1
    if tested!=MENU_COUNT: raise AssertionError(tested)
    comps,witnesses=close_equalities(N,ev)
    recips=[(1,L[x] if L[x] else 4) for x in range(N)]
    numerator=sum((1 if den in (1,2,4) else 1) for den in [])
    from fractions import Fraction
    exact=sum((Fraction(1,(L[x] or 4)) for x in range(N)),Fraction(0))
    return {'schema':'recency-complement-actual-result-v1','status':'COMPLETE','actual_data_read':True,'input_path':INPUT_REL,'input_sha256':digest,'body_names':names,'body_lengths':[len(b) for b in bodies],'return_event_count':len(ev),'candidate_count':tested,'candidate_stream_sha256':stream.hexdigest(),'candidate_byte_encoding':'bytes([size,*sorted_subset_labels,int(legal(S)),int(legal(S) and legal(A\\S))]) in size then lexicographic order; label indices zero based','original_legal_counts_by_size':{str(k):v for k,v in legal_counts.items()},'eligible_full_pool_counts_by_size':{str(k):v for k,v in eligible_counts.items()},'L_per_label_eligible':L,'L_small_size_else_4':sum(1 if x else 0 for x in L),'L_histogram':{str(k):L.count(k) for k in sorted(set(L))},'exact_fraction_sum_reciprocal_L':str(exact),'forced_equality_components':comps,'forced_equality_component_count':len(comps),'forced_equality_merge_witnesses':witnesses,'empty_return_gap_count':sum(1 for *_,inside in ev if not inside),'runtime_seconds':round(time.monotonic()-started,6),'process_cap_seconds':CAP_SECONDS}


def main():
    mode=sys.argv[1] if len(sys.argv)>1 else '--synthetic-only'
    if mode=='--synthetic-only':
        Path(__file__).with_name('synthetic_result.json').write_text(json.dumps(synthetic_controls(),indent=2)+'\n',encoding='utf-8')
    elif mode=='--actual':
        r=enumerate_actual(); Path(__file__).with_name('result.json').write_text(json.dumps(r,indent=2)+'\n',encoding='utf-8')
    else: raise SystemExit('expected --synthetic-only or --actual')
if __name__=='__main__': main()



