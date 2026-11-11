"""Verify the portable job package; optionally replay its frozen input hashes.

Historical regeneration uses the original reserved bodies and seeds. It is
not a new fresh cohort and never reads an answer file or reports plaintext.
"""
from tt1298_job_build import *
def restore():
    protocol=read(R/'JOB_PROTOCOL.json');books=read(R/'LONGJOB_RESERVATIONS.json')['books'];expected={x['tag']:x for x in read(R/'LONGJOB_INPUTS.json')['rows']}
    for b in books:
        path=ROOT/b['body']['path']
        if not path.exists():
            req=urllib.request.Request(b['url'],headers={'User-Agent':'Mozilla/5.0 (public puzzle corpus restoration)'})
            s=urllib.request.urlopen(req,timeout=40).read().decode('utf-8-sig')
            if b['id'].startswith('PG:'):
                lo=re.search(r'\*\*\* START OF .*?\*\*\*',s);hi=re.search(r'\*\*\* END OF .*?\*\*\*',s);assert lo and hi;body=s[lo.end():hi.start()]
            else:
                ps=[html.unescape(re.sub('<[^>]+>','',v)).strip() for v in re.findall(r'<p\b[^>]*>(.*?)</p>',s,re.S)];body='\n\n'.join(v for v in ps if len(v)>160 and len(v.split())>25)+'\n'
            assert hashlib.sha256(body.encode()).hexdigest()==b['body']['sha256'];path.parent.mkdir(parents=True,exist_ok=True);path.write_text(body)
        assert pin(path)==b['body']
    for s in protocol['cases']:
        b=next(b for b in books if b['id']==s['book']);pt,draws=source((ROOT/b['body']['path']).read_text(),s['source_seed'],s['kind']=='shuffled');law='C0nd' if s['kind']=='free' else 'L1249';key,tries=keygen(s['source_seed']+10**13,29,law=law)
        p=dict(n=29,a=27,readers=readers(29),language=s['language'],ciphertext=encrypt(pt,key,29),crib=[[x if t<len(rr)//2 else None for t,x in enumerate(rr)] for rr in pt]);ans=dict(plaintext=pt,key=key,seed=s['source_seed'],book=s['book'],draw_offsets=draws,rejection_attempts=tries,law=law)
        blob=(json.dumps(ans,indent=2,sort_keys=True,ensure_ascii=False,allow_nan=False)+'\n').encode();assert hashlib.sha256(blob).hexdigest()==expected[s['tag']]['answer_sha256']
        path=JG/'inputs'/(s['tag']+'.json')
        if path.exists():assert read(path)==p
        else:write(path,p)
        assert pin(path)==expected[s['tag']]['input']
    print(json.dumps(dict(status='PASS',frozen_inputs_regenerated=6,answer_hashes_replayed_without_opening_answer_files=6,new_fresh_claim=False)))
def verify():
    clock('stage3_package_verify_before');protocol=read(R/'JOB_PROTOCOL.json');inputs=read(R/'LONGJOB_INPUTS.json');plan=read(JG/'JOB_PLAN.json')
    assert pin(JG/'JOB_PLAN.json')==inputs['plan']
    for p in protocol['pins']:assert pin(ROOT/p['path'])==p
    assert pin(JG/'search')['sha256']==read(R/'PROTOCOL.json')['binary']['sha256']
    rows=[]
    for s in plan['cases']:
        p=read(JG/s['input']);assert p['n']==29 and p['a']==27 and list(map(len,p['ciphertext']))==L
        assert sum(x is not None for rr in p['crib'] for x in rr)==511
        rows.append(dict(tag=s['tag'],language=s['language'],kind=s['kind'],input=pin(JG/s['input']),known_letters=511))
    assert sum(s['kind']=='plant' for s in plan['cases'])==4 and len(rows)==6
    assert not list((JG/'state').glob('*.json')) and not list((JG/'outputs').glob('*')),'FRESH_JOB_MUST_REMAIN_UNRUN_BEFORE_REQUEST'
    files=[pin(JG/n) for n in ('search','lm_en.bin','lm_fi.bin','JOB_PLAN.json')]+[r['input'] for r in rows]
    dump('JOB_MATERIALS',dict(status='PASS',rows=rows,files=files,fresh_job_unrun=True,answers_opened_by_verifier=False,regenerate_frozen_inputs=[f'{PY} -B scripts/tt1298_job_materials.py restore'],run_command=[PY,'-B','scripts/tt1298_longjob.py'],source_restoration='Public URLs and exact body hashes in LONGJOB_RESERVATIONS; restore aborts on changed bodies.',compiled_binary='Byte-identical copy of the pilot binary; source and binary pins in JOB_PROTOCOL.',dependencies='Python3.12, numpy, scipy, Apple Silicon/macOS; no runtime downloads.',case_worker_seconds=50400,workers=2,max_hours=48))
    clock('stage3_package_verify_after');checkpoint('verify portable sealed synthetic job package')
if __name__=='__main__':globals()[sys.argv[1] if len(sys.argv)>1 else 'verify']()
