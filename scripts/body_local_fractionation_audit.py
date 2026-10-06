"""Independent direct-index audit of per-body input-axis, direction and reset-period framing."""
from datetime import datetime, timezone
import argparse
import hashlib
import importlib.util
import itertools
import json
from pathlib import Path
import re
import sys

ROOT=Path(__file__).resolve().parents[1]
GENERATOR=ROOT/'results/framing_next_rule_v1/attempt_02/roundtrip_controls.py'
INPUT='scratch/luna_first_eight_input_v1.json'
NAMES=['east1','west1','east2','west2','east3','west3','east4','west4']
LENGTHS=[98,102,117,101,136,123,118,119]
PERMS=list(itertools.permutations(range(3)))


def sha(raw): return hashlib.sha256(raw).hexdigest()


def save(out,name,obj):
    with (out/name).open('x',encoding='utf-8',newline='\n') as f:
        json.dump(obj,f,indent=2);f.write('\n')


def decode(body,perm,reverse,period):
    powers=(25,5,1)
    stream=[value//powers[coordinate]%5 for value in body for coordinate in perm]
    if reverse:stream=stream[::-1]
    result=[]
    for start in range(0,len(body),period):
        width=min(period,len(body)-start)
        base=3*start
        for j in range(width):
            result.append(25*stream[base+j]+5*stream[base+width+j]+stream[base+2*width+j])
    return result


def controls(out):
    out.mkdir(exist_ok=False)
    lengths=[1,2,3,5,29,31,98,136]
    save(out,'STARTED.json',{'utc':datetime.now(timezone.utc).isoformat(),
        'source_sha256':sha(Path(__file__).read_bytes()),'encoder_sha256':sha(GENERATOR.read_bytes()),
        'lengths':lengths,'menu':'All6 permutations, both directions, periods1..n; expected plaintext value at j is (37*j+11)%125.',
        'scope':'Synthetic only, full125 carrier domain. Producer encoder imported only to construct vectors; independent direct-index decoding.'})
    spec=importlib.util.spec_from_file_location('synthetic_framing_encoder',GENERATOR)
    gen=importlib.util.module_from_spec(spec);spec.loader.exec_module(gen)
    total=partial=0
    domain=set()
    for n in lengths:
        expected=[(37*j+11)%125 for j in range(n)]
        triples=[(x//25,x//5%5,x%5) for x in expected]
        for perm in PERMS:
            for reverse in (False,True):
                for period in range(1,n+1):
                    cipher=gen.encode_vector(triples,perm,reverse,period)
                    got=decode(cipher,perm,reverse,period)
                    assert got==expected
                    domain.update(got)
                    total+=1;partial+=bool(n%period)
    assert domain==set(range(125))
    r={'status':'PASS_SYNTHETIC','full_vector_cases':total,'partial_final_block_cases':partial,
       'all125_plaintext_triples_exercised':True,'no_actual_input_access':True,
       'scope':'Transformation correctness only; not a comparable83-label language recovery plant.'}
    save(out,'result.json',r)
    save(out,'COMPLETION.json',{'status':'PASS','result_sha256':sha((out/'result.json').read_bytes())})
    print(json.dumps(r))


def freeze(out):
    brief=(ROOT/'scratch/luna_breadth_brief_v3.md').read_text(encoding='utf-8-sig')
    matches=re.findall(r'^SHA256:\s*([a-f0-9]{64})\s*$',brief,re.M)
    assert len(matches)==1
    cp=ROOT/'results/framing_body_local_root_controls_v1/COMPLETION.json'
    assert json.loads(cp.read_bytes())['status']=='PASS'
    out.mkdir(exist_ok=False)
    save(out,'STARTED.json',{'utc':datetime.now(timezone.utc).isoformat(),
        'source_sha256':sha(Path(__file__).read_bytes()),'control_receipt_sha256':sha(cp.read_bytes()),
        'input_path':INPUT,'input_sha256_from_brief':matches[0],'names':NAMES,'lengths':LENGTHS,
        'model':'Each body independently chooses one fixed permutation of canonical input-trigram digit slots, whole-digit direction, and reset-aligned block period. Deinterleave each actual-width block into triples. A shared injective <=30-triple plaintext codebook is proposed; per-body minima are a necessary relaxation.',
        'menu':{'permutations':[list(p) for p in PERMS],'reverse':[False,True],'periods':'1..body_length','settings':sum(LENGTHS)*12,'support_limit':30},
        'larger_periods':'Any period>=body_length decodes the same whole-body block.',
        'decision':'A minimum >30 for any body rules out a shared<=30 codebook. All minima<=30 gives no pooled-feasibility claim. Record full vector hashes/supports for every setting, no search cap.',
        'scope':'Reused first8 canonical914tokens, markers omitted. No actualninth/raw/private/corpus. Fixed reset phase0 only; body-specific axes are an extension beyond common-axis studies.'})
    print('FROZEN before actual input access')


def actual(out):
    p=json.loads((out/'STARTED.json').read_bytes())
    assert p['source_sha256']==sha(Path(__file__).read_bytes())
    assert p['input_path']==INPUT and p['names']==NAMES and p['lengths']==LENGTHS
    save(out,'EXECUTION_STARTED.json',{'utc':datetime.now(timezone.utc).isoformat(),'protocol_sha256':sha((out/'STARTED.json').read_bytes())})
    raw=(ROOT/INPUT).read_bytes()
    assert sha(raw)==p['input_sha256_from_brief']
    inputrows=json.loads(raw.decode('utf-8-sig'))['body_rows']
    assert [name for name,_ in inputrows]==NAMES and [len(row) for _,row in inputrows]==LENGTHS
    assert all(type(x) is int and 0<=x<83 for _,row in inputrows for x in row)
    results=[]
    for name,body in inputrows:
        settings=[]
        for perm in PERMS:
            for reverse in (False,True):
                for period in range(1,len(body)+1):
                    vector=decode(body,perm,reverse,period)
                    settings.append({'permutation':list(perm),'reverse':reverse,'period':period,
                        'support':len(set(vector)),'vector_sha256':sha(bytes(vector))})
        best=min(settings,key=lambda x:x['support'])
        results.append({'name':name,'length':len(body),'minimum':best,
                        'support_le30_count':sum(row['support']<=30 for row in settings),'settings':settings})
    result={'status':'COMPLETE_FINITE_MENU','input_sha256':sha(raw),'body_names':NAMES,
        'body_lengths':LENGTHS,'settings_checked':sum(len(r['settings']) for r in results),'bodies':results,
        'shared_support_lower_bound':max(r['minimum']['support'] for r in results),
        'all_bodies_require_more_than30':all(r['minimum']['support']>30 for r in results),
        'some_body_requires_more_than30':any(r['minimum']['support']>30 for r in results),'scope':p['scope']}
    assert result['settings_checked']==p['menu']['settings']
    save(out,'result.json',result)
    save(out,'COMPLETION.json',{'status':'COMPLETE','result_sha256':sha((out/'result.json').read_bytes()),
        'settings_checked':result['settings_checked'],'minima':[r['minimum']['support'] for r in results],
        'shared_support_lower_bound':result['shared_support_lower_bound'],'key_or_plaintext':False})
    print(json.dumps(json.loads((out/'COMPLETION.json').read_bytes())))


if __name__=='__main__':
    assert sys.flags.optimize==0
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode',choices=['controls','freeze','actual']);parser.add_argument('--out',required=True)
    args=parser.parse_args();out=(ROOT/args.out).resolve()
    assert out.is_relative_to(ROOT/'results')
    {'controls':controls,'freeze':freeze,'actual':actual}[args.mode](out)
