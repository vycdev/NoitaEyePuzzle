"""One framed public puzzle-packet import, permitted only after pushed freeze."""
from pg1178_common import *
import shutil
PACKET_SHA='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'
def import_once(stage,freeze_commit):
    receipt=R/'EYE_IMPORT1178.json';cached=G/'inputs/eye_once.json'
    if receipt.exists():
        x=read(cached);assert hashlib.sha256((json.dumps(dict(ciphertext=x['ct']),sort_keys=True,indent=2)+'\n').encode()).hexdigest()==PACKET_SHA
        return x['ct']
    candidate=ROOT/'data/derived/messages.json';raw=candidate.read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
    x=json.loads(raw)['messages'];names=['east1','west1','east2','west2','east3','west3','east4','west4','east5'];ct=[x[n]['values'][1:] for n in names]
    canonical=(json.dumps(dict(ciphertext=ct),sort_keys=True,indent=2)+'\n').encode();assert hashlib.sha256(canonical).hexdigest()==PACKET_SHA
    write(cached,dict(ct=ct));write(receipt,dict(original_source_reads=1,source=dict(path=str(candidate.relative_to(ROOT)),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()),framed_sha256=PACKET_SHA,stage=stage,freeze_commit=freeze_commit,utc=dt.datetime.now(dt.timezone.utc).isoformat()))
    return ct
def detector_ready():
    p=ROOT/'generated/np1174/independent.dylib';shutil.copy2(p,G/'independent.dylib')
    return dict(binary=pin(G/'independent.dylib'),source=pin(ROOT/'scripts/rt1065_native.cpp'),null_constructor=pin(ROOT/'scripts/np1174_nulls.py'),strict_null_def=pin(ROOT/'scripts/m86_1084_nulls.py'))
def strict_parents(ct,seeds,tag):
    out=[];receipts=[]
    for i,seed in enumerate(seeds):
        a,cert=nulls.strict_eye_null(ct,seed);b,cert2=nulls.strict_eye_null(ct,seed)
        assert a==b and cert==cert2
        p=G/f'inputs/{tag}_{i}.json';write(p,dict(ct=a,certificate=cert));out.append(a);receipts.append(dict(seed=seed,input=pin(p),certificate=cert))
    write(R/f'PARENT_NULLS_{tag.upper()}1178.json',receipts)
    return out
def returned_text(out,row,arm,tag):
    if out.get('status')!='SAT':return None
    ct=read(ROOT/row['input']['path'])['ct']
    assert independent.replay('POLEFIX17',out['key'],out['sigma'],out['plaintext'])==ct
    x=dict(arm=arm,tag=tag,text=[''.join(ABC[a] for a in body) for body in out['plaintext']],output=row['output'],independent_exact=True)
    with (G/'outputs/RETURNED_TEXT1178.jsonl').open('a') as f:f.write(json.dumps(x)+'\n')
    print('RETURNED_TEXT1178',json.dumps(x),flush=True)
    return x
