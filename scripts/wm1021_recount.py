"""Saved-output parser and independent physical puzzle witness recount."""
from wm1021_common import *
from wm1021_controls import reduced,physical_decode,encode

def parse(path,consumer):
    z=iter(Path(path).read_text().split())
    N,A,B=[int(next(z))for _ in range(3)]
    if consumer in ['tolerant','gated']:
        head=[next(z)for _ in range(8)];e=int(head[6]);orth=bool(int(head[7]))
    elif consumer=='relation':
        head=[next(z)for _ in range(7)];e=0;orth=False
    else:
        head=[next(z)for _ in range(6)];e=0;orth=False
    domains=[]
    for _ in range(4):domains.append([int(next(z))for _ in range(int(next(z)))])
    fixed=[int(next(z))for _ in range(N)];ct=[];crib=[]
    for _ in range(B):
        n,k=int(next(z)),int(next(z))
        ct.append([int(next(z))for _ in range(n)]);crib.append([int(next(z))for _ in range(k)])
    assert not list(z)
    return dict(N=N,A=A,B=B,domains=domains,fixed=fixed,ct=ct,crib=crib,e=e,orth=orth)

def error_count(text,crib,A,orth):
    groups=['vw','ck']+(['aäå','oö']if A==30 else[])
    out=[]
    for row,known in zip(text,crib):
        errors=0
        for t,a in enumerate(known):
            if a<0:continue
            b=row[t];free=orth and any(ABC[A][a]in g and ABC[A][b]in g for g in groups)
            errors+=int(a!=b and not free)
        out.append(errors)
    return out

def main():
    assert (R/'PILOT_OUTPUT_SEAL1021.json').exists(),'No evaluator read before pilot output seal'
    clock('stage5_recount_before')
    from wm1021_physical import decode,encrypt
    actions,_=reduced();calls=[json.loads(s)for s in(G/'calls1021.jsonl').read_text().splitlines()]
    assert len({r['tag']for r in calls})==len(calls),'A completed native call was repeated'
    main_tags={z['tag']for z in read(R/'PILOT_OUTPUT_SEAL1021.json')['outputs']}
    witnesses=characters=0;by_consumer=collections.Counter();by_status=collections.Counter();families=collections.Counter()
    for row in calls:
        tag=row['tag'];ip=G/'inputs'/(tag+'.in');op=G/'outputs'/(tag+'.jsonl')
        assert sha(ip)==row['input_sha256']and sha(op)==row['output_sha256'],tag
        p=parse(ip,row['consumer']);raw=[json.loads(s)for s in op.read_text().splitlines()]
        hs=[h for h in raw[:-1]if 'q'in h]
        assert len(hs)==row['witnesses']
        if 'hits'in raw[-1]:assert raw[-1]['hits']==len(hs)
        if 'keys'in raw[-1]:assert raw[-1]['keys']==len(hs)
        by_consumer[row['consumer']]+=1;by_status[row['status']]+=1
        family='pilot'if tag.startswith(('REV_p','COL3_forward_p','RAIL2_p','BLK4_reverse_p'))else'controls'
        if tag.startswith('WHOLE_')and not tag.startswith(('WHOLE_FINITE','WHOLE_FULL')):family='whole_power'
        if tag.startswith('GATE_'):family='owner_gate'
        if tag.startswith('EYE_NULL'):family='Eye_parent_null'
        if tag.startswith('EYE_PARENT'):family='Eye_parent'
        if family=='pilot'and tag not in main_tags:family='legacy1001_development'
        families[family]+=1
        for h in hs:
            w=h.get('w',h.get('keyword'));q=h['q']
            assert sorted(q)==list(range(p['N']))and len(w)==4
            assert all(a in d for a,d in zip(w,p['domains']))
            assert all(x<0 or q[y]==x for y,x in enumerate(p['fixed']))
            if p['N']==83:
                text=decode('M61_A4',w,q,p['ct'],p['A'])
                assert text is not None and encrypt('M61_A4',w,q,text,p['A'])==p['ct']
            else:
                text=physical_decode(w,q,p['ct'],actions,p['A'])
                assert text is not None and encode(w,q,text,actions)==p['ct']
            assert 'text'not in h or h['text']==text
            errors=error_count(text,p['crib'],p['A'],p['orth'])
            assert max(errors,default=0)<=p['e'],(tag,errors)
            if 'errors'in h:assert h['errors']==errors
            witnesses+=1;characters+=sum(map(len,text))
    seal=read(R/'PILOT_OUTPUT_SEAL1021.json')
    assert sha(G/'pilot_results_sealed.json')==seal['results_sha256']
    for item in seal['outputs']:assert sha(G/'outputs'/(item['tag']+'.jsonl'))==item['sha256']
    if (R/'WHOLE_OUTPUT_SEAL1021.json').exists():
        whole=read(R/'WHOLE_OUTPUT_SEAL1021.json')
        assert sha(G/'whole_results_sealed.json')==whole['results_sha256']
        for item in whole['outputs']:assert sha(G/'outputs'/(item['tag']+'.jsonl'))==item['sha256']
    if (R/'GATE_OUTPUT_SEAL1021.json').exists():
        gate=read(R/'GATE_OUTPUT_SEAL1021.json')
        assert sha(G/'gate_results_sealed.json')==gate['results_sha256']
        for item in gate['outputs']:assert sha(G/'outputs'/(item['tag']+'.jsonl'))==item['sha256']
    if (R/'EYE_OUTPUT_SEAL1021.json').exists():
        for item in read(R/'EYE_OUTPUT_SEAL1021.json')['outputs']:
            assert sha(G/'outputs'/(item['tag']+'.jsonl'))==item['sha256']
    input_seal=read(R/'PILOT_INPUT_SEAL1021.json')
    for item in input_seal['plants']:
        assert sha(G/'inputs'/(item['tag']+'.json'))==item['packet_sha256']
        assert sha(G/'answers'/(item['tag']+'.json'))==item['answer_sha256']
    pin_results=[]
    for name,item in read(R/'PINS1021.json')['pins'].items():
        assert sha(item['path'])==item['sha256'],name
        pin_results.append(name)
    write(R/'RECOUNT1021.json',dict(passed=True,native_subprocess_calls=len(calls),native_witnesses=witnesses,
        reencrypted_characters=characters,by_consumer=dict(by_consumer),by_status=dict(by_status),call_families=dict(families),
        separate_B2_FFI_evaluations=12*64,B2_complete_sets=12,
        separate_B2_witnesses=sum(z['keys']for z in read(R/'CONTROLS1021.json')['B2']),
        separate_B2_reencrypted_characters=1027*sum(z['keys']for z in read(R/'CONTROLS1021.json')['B2']),pins_preserved=len(pin_results),
        main_pilot_older1001_exhaustive_front_baselines=sum(r['tag']in main_tags and r['consumer']=='tolerant'for r in calls),
        distinct_matched_null_arrays=dict(power=16,gate=8,Eye_parent=4,whole_power_reuses_power=4),
        no_completed_call_repeated=True,weak_null_calls=sum(r['tag'].endswith('_null')and r['tag'].startswith('REV_p')for r in calls),
        weak_null_matched_credit=0,Eye_calls=families['Eye_parent'],Eye_parent_null_calls=families['Eye_parent_null'],
        qualification='B2FFI calls are counted separately from subprocess invocations. Projected whole-body objective text has no witness or recovery credit.'))
    clock('stage5_recount_checkpoint',calls=len(calls),witnesses=witnesses,characters=characters)

if __name__=='__main__':main()
