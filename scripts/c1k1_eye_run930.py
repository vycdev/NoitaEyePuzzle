"""Frozen later Eye runner; no implicit Eye path. This step uses --stand-in only."""
from c1k1_keygate930_common import *
from c1k1_keygate930_run import solve,array,ptr
import ctypes as C
import argparse

class Hit(C.Structure):
    _fields_=[(x,C.c_int) for x in ['i','j','s','t','u','v','d','n','rich','literal']]+[('f',C.c_int*83)]

def pattern(body):
    seen={}
    return [seen.setdefault(x,len(seen)) for x in body]

def discover(cipher):
    flat=array(flatten(cipher));lib=C.CDLL(str(G/'eye_null904.dylib'))
    lib.discover881.argtypes=[C.c_void_p,C.POINTER(Hit),C.c_int]
    cap=128
    while True:
        hs=(Hit*cap)();count=lib.discover881(ptr(flat),hs,cap)
        if count>=0:return list(hs[:count])
        cap=max(cap*2,-count)
        assert cap<100000,'detector capacity guard'

def null904(parent,seed):
    """Byte-equivalent904 wrapper and copied native kernel; no imported runtime904."""
    import numpy as np
    flat=array(flatten(parent));hits=discover(parent);mask=[0]*1027;fixed=[0]*1027
    for b,o in enumerate(OPEN):
        for t in range(o+1):fixed[OFF[b]+t]=1
    for h in hits:
        for b,t in [(h.i,h.s-1),(h.i,h.t),(h.j,h.u-1),(h.j,h.v)]:
            if 0<=t<L[b]:fixed[OFF[b]+t]=1
        for t in range(h.n):mask[OFF[h.i]+h.s+t]=mask[OFF[h.j]+h.u+t]=1
    ma=array(mask);fi=array(fixed);starts=array(OFF);lengths=array(L)
    out=np.empty(1027,np.int32);perm=np.empty(83,np.int32);info=np.empty(11,np.int32)
    lib=C.CDLL(str(G/'eye_null904.dylib'));lib.null759.argtypes=[C.c_void_p]*5+[C.c_uint64]+[C.c_void_p]*3
    rc=lib.null759(ptr(flat),ptr(ma),ptr(fi),ptr(starts),ptr(lengths),seed,ptr(out),ptr(perm),ptr(info))
    if rc:return None,dict(label='NULL_BUILD_BLOCKED',seed=seed,kernel_return=rc)
    null=split(out.tolist());validate_framing(parent);validate_framing(null)
    permutation=perm.tolist();assert sorted(permutation)==list(range(83))
    assert all(not fixed[p] or out[p]==flat[p] for p in range(1027))
    assert all(not mask[p] or out[p]==permutation[int(flat[p])] for p in range(1027))
    rows=[]
    for b in range(9):
        a=parent[b];c=null[b]
        assert collections.Counter(a)==collections.Counter(c)
        assert a[:OPEN[b]+1]==c[:OPEN[b]+1]
        assert all(x!=y for x,y in zip(c,c[1:]))
        rows.append(dict(body=b,length=len(c),histogram_preserved=True,fixed_opening_and_fork=True,
            no_doubles=True,changed=sum(x!=y for x,y in zip(a,c))))
    witnesses=[]
    for h in hits:
        left=null[h.i][h.s:h.t];right=null[h.j][h.u:h.v]
        assert pattern(left)==pattern(right) and len(left)==h.n
        assert h.n-len(set(left))==h.rich and sum(a==b for a,b in zip(left,right))==h.literal
        witnesses.append(dict(body_pair=[h.i,h.j],starts=[h.s,h.u],length=h.n,
            repeat_strength=h.rich,literal=h.literal,nonzero_offset=h.d!=0))
    if not any(r['changed'] for r in rows):return None,dict(label='NULL_BUILD_BLOCKED',seed=seed,reason='Identity null; no new seed or modified kernel substituted.')
    return null,dict(label='NULL_CERTIFIED',seed=seed,kernel='Unchanged904/759',rows=rows,
        all_detected_parent_isomorphs_and_borders_protected=True,witnesses=witnesses,
        protected_spans=len(hits),permutation=permutation,info=info.tolist(),
        null_sha256=digest(null),parent_sha256=digest(parent))

def predictions(cipher,model):
    differences=sorted({(y-x)%83 for b in cipher for x,y in zip(b,b[1:])})
    from c1k1_keygate930_screen import flat
    result=dict(labels=len(set(flatten(cipher))),adjacent_doubles=sum(x==y for b in cipher for x,y in zip(b,b[1:])),
        flatness=flat(cipher),nonzero_offset_repeat_rich_spans=sum(h.d!=0 for h in discover(cipher)),
        recorded_eye_comparator='83labels;0doubles;body normalized IoC.872..1.043, pooled1.066, entropy6.273;18 late isomorphs25..34. No threshold added.')
    if model=='C1':
        result.update(consecutive_difference_support=len(differences),
            predicted_allowed_support=27,
            possible_affine_slopes=[m for m in range(1,83) if all((d*pow(m,-1,83))%83 in range(1,28) for d in differences)])
    else:result['prediction']='Every admitted key must pass every inverse skip/tag constraint; arbitrary distinct boards need not support a wire isomorph. Screen gave0/288 strong matches.'
    return result

def verify_freeze():
    freeze=read(R/'GATE_FREEZE.json')
    assert sha(R/'GATE_C1K1_A27.md')==freeze['document_sha256']
    for p,h in freeze['pins'].items():assert sha(ROOT/p)==h,('gate_pin_changed',p)
    package=read(R/'EYE_PACKAGE_FREEZE.json')
    assert sha(R/'EYE_RUN_C1K1.md')==package['document_sha256']
    for p,h in package['pins'].items():assert sha(ROOT/p)==h,('eye_package_pin_changed',p)

def execute(parent,models,folder):
    """All four nulls certify before any search; all outputs seal before labels."""
    validate_framing(parent)
    assert all(isinstance(x,int) and 0<=x<83 for b in parent for x in b)
    folder.mkdir(parents=True,exist_ok=False)
    nulls=[];certificates=[]
    for i in range(4):
        try:null,cert=null904(parent,930900000+i)
        except Exception as exc:null=None;cert=dict(label='NULL_BUILD_BLOCKED',seed=930900000+i,reason=str(exc))
        certificates.append(cert)
        if null is None:
            write(folder/'RESULT.json',dict(label='NULL_BUILD_BLOCKED',certificates=certificates,searches_run=0))
            return read(folder/'RESULT.json')
        nulls.append(null)
    write(folder/'NULL_CERTIFICATES.json',dict(certified_before_any_search=True,rows=certificates))
    write(folder/'INPUT_COMMITMENT.json',dict(parent_sha256=digest(parent),nulls=[digest(n) for n in nulls],
        null_certificates_sha256=sha(folder/'NULL_CERTIFICATES.json'),utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
    seals=[];outputs={}
    for model in models:
        for i,cipher in enumerate([parent]+nulls):
            label=f'{model}_'+('PARENT' if i==0 else f'NULL{i-1}')
            out=solve(dict(model=model,ciphertext=cipher),120)
            write(folder/f'{label}.json',out);outputs[label]=out
            seals.append(dict(label=label,sha256=sha(folder/f'{label}.json'),status=out['status'],seconds=out['seconds']))
    write(folder/'OUTPUT_SEAL.json',dict(rows=seals,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
    # Independent physical replay for every admitted key; standalone checker imports no solver.
    from c1k1_keygate930_verify import encode as physical_encode
    summaries={}
    for model in models:
        own=[outputs[f'{model}_PARENT']]+[outputs[f'{model}_NULL{i}'] for i in range(4)]
        for out,cipher in zip(own,[parent]+nulls):
            for j in out['accepted_indices']:
                c=out['candidates'][j]
                assert physical_encode(model,c['key'],c['plaintext'])==cipher
        label=('INCOMPLETE' if any(o['status']!='EXHAUSTIVE' for o in own) else
            'NULL_ACCEPTS' if any(o['accepted_indices'] for o in own[1:]) else
            'EYE_CANDIDATE' if own[0]['accepted_indices'] else 'EYE_EMPTY')
        summaries[model]=dict(label=label,parent_candidates=len(own[0]['accepted_indices']),
            null_readable=[len(o['accepted_indices']) for o in own[1:]],caps=sum(o['status']!='EXHAUSTIVE' for o in own),
            predictions=predictions(parent,model))
    result=dict(summaries=summaries,sealed_before_labeling=True,all_admitted_keys_independently_reencrypted=True,
        null_certificates_sha256=sha(folder/'NULL_CERTIFICATES.json'))
    write(folder/'RESULT.json',result)
    return result

def main():
    parser=argparse.ArgumentParser();mode=parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--stand-in',action='store_true');mode.add_argument('--input',type=Path)
    parser.add_argument('--models',nargs='+',choices=['C1','K1']);args=parser.parse_args()
    # The original step930 deadline applies to this step's stand-in. A later
    # authorized task has its own clock; it must not inherit an expired baseline.
    if args.stand_in:checkpoint('stage4_before_standin_v2')
    else:print(canon(dict(stage='later_eye_run_before_inputs',utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),monotonic=time.monotonic())),flush=True)
    start=time.monotonic();verify_freeze()
    passed=[m for m,r in read(R/'GATE_RESULT.json')['summaries'].items() if r['label']=='GATE_PASSES']
    models=args.models or passed;assert models and all(m in passed for m in models)
    summaries={}
    if args.stand_in:
        from c1k1_keygate930_screen import screen_packet
        from c1k1_keygate930_encoder import encode,draw_key
        pt,_,_=screen_packet(101)
        for mi,model in enumerate(models):
            key=draw_key(model,random.Random(930800100+mi));cipher=encode(model,key,pt)
            result=execute(cipher,[model],G/f'standin_v2_{model}')
            if result.get('label')=='NULL_BUILD_BLOCKED':summaries[model]=result;continue
            own=read(G/f'standin_v2_{model}'/f'{model}_PARENT.json');selected=own['selected']
            correct=sum(a==b for x,y in zip(pt,own['candidates'][selected]['plaintext']) for a,b in zip(x,y)) if selected is not None else 0
            summaries[model]=dict(**result['summaries'][model],standin_correct=correct,total=1027,actual_eye_read=False)
        write(R/'STANDIN_TEST.json',dict(summaries=summaries,seconds=time.monotonic()-start,actual_eye_read=False,
            four_904_nulls_certified_before_search=True,standin_contains_two_shifted_repeated_passages=True))
        charge('stage4_standin_build_certify_search_replay',time.monotonic()-start)
        checkpoint('stage4_standin_complete',summaries=summaries)
    else:
        # No default filename, discovery or raw-input adapter: an explicitly authorized
        # later task supplies already framed integer arrays at --input.
        packet=read(args.input)
        result=execute(packet['ciphertext'],models,G/'later_eye_run')
        print(canon(result),flush=True)

if __name__=='__main__':main()
