"""Preserved commutator equations with independently checked row certificates.

An affine commutator has multiplier1. Two known paths under that word have
equal coordinate displacement. A certified row combination forcing two labels
equal contradicts injectivity. Otherwise use all-reference exact propagation/CP.
"""
from af1162_common import *
from itertools import combinations
from af1162_coord import verify
from af1162_coord_exact import solve as other_solve
defs(ROOT/'scripts/affine_algebra_probe.py',{'word_path','commutator_rows','rref','translation_audit','normalize','coefficients'},globals())

def certificate(records,pair,maps):
    target=[0]*83;target[pair[0]]=1;target[pair[1]]=82
    basis={}
    for j,record in enumerate(records):
        vec=[a%83 for a in record['row']];coeff={j:1}
        for pivot,(bv,bc) in sorted(basis.items()):
            f=vec[pivot]
            if not f:continue
            vec=[(a-f*b)%83 for a,b in zip(vec,bv)]
            for k,v in bc.items():coeff[k]=(coeff.get(k,0)-f*v)%83
        pivot=next((i for i,x in enumerate(vec) if x),None)
        if pivot is not None:
            inv=pow(vec[pivot],-1,83);basis[pivot]=([x*inv%83 for x in vec],{k:v*inv%83 for k,v in coeff.items() if v})
    vec=target.copy();coeff={}
    for pivot,(bv,bc) in sorted(basis.items()):
        f=vec[pivot]
        if not f:continue
        vec=[(a-f*b)%83 for a,b in zip(vec,bv)]
        for k,v in bc.items():coeff[k]=(coeff.get(k,0)+f*v)%83
    assert not any(vec)
    selected=[];total=[0]*83
    for k,f in coeff.items():
        if not f:continue
        record=records[k];word=record['word'];p0,p1=record['paths']
        assert word[2:]==[-word[0],-word[1]] and abs(word[0])!=abs(word[1])
        # Independent literal edge replay, not word_path or the row generator.
        for path in [p0,p1]:
            assert len(path)==5
            for action,u,v in zip(word,path,path[1:]):
                mapping=maps[abs(action)-1]
                assert mapping.get(u)==v if action>0 else mapping.get(v)==u
        rr=[0]*83;rr[p1[-1]]+=1;rr[p1[0]]-=1;rr[p0[-1]]-=1;rr[p0[0]]+=1
        assert [x%83 for x in rr]==[x%83 for x in record['row']]
        total=[(a+f*b)%83 for a,b in zip(total,rr)]
        selected.append(dict(coefficient=f,word=word,paths=[p0,p1],row=rr))
    assert total==target
    return dict(equal_labels=pair,target_row=target,selected_rows=selected,independent_edges_and_row_sum_verified=True)

def solve(spec):
    start=time.monotonic()
    if 'maps' in spec:maps=spec['maps'];hits=None
    else:
        from af1162_nulls import independent_detect
        hits=independent_detect(spec['ciphertext']);maps=[h['arrows'] for h in hits]
    md=[dict(e) for e in maps]
    assert all(len(d)==len(e) and len(set(d.values()))==len(d) for d,e in zip(md,maps))
    linear=translation_audit(md,83)
    summary={k:v for k,v in linear.items() if k not in ('rows_with_signed_path_provenance','candidate','forced_equal_label_pairs')}
    summary['forced_equal_label_pair_count']=len(linear['forced_equal_label_pairs'])
    if linear['conditional_exclusion']:
        cert=certificate(linear['rows_with_signed_path_provenance'],linear['forced_equal_label_pairs'][0],md)
        return dict(status='UNSAT',complete=True,encoding='COMMUTATOR_ROW_CERTIFICATE',linear=summary,proof=cert,detected_passages=len(hits) if hits is not None else None,seconds=time.monotonic()-start)
    candidate=linear['candidate']
    if candidate and candidate['all_original_maps_verified']:
        x=candidate['coordinates'];a=candidate['affine_coefficients'];assert verify(maps,x,a)
        return dict(status='SAT',complete=True,encoding='COMMUTATOR_COORDINATES',linear=summary,coordinates=x,actions=a,exact_replay=True,plaintext=None,detected_passages=len(hits) if hits is not None else None,seconds=time.monotonic()-start)
    o=other_solve(dict(spec,maps=maps,all_references=True,seconds=max(.01,spec.get('seconds',600)-(time.monotonic()-start))))
    o.update(linear=summary,detected_passages=len(hits) if hits is not None else None,seconds=time.monotonic()-start)
    return o

if __name__=='__main__':write(sys.argv[2],solve(read(sys.argv[1])))
