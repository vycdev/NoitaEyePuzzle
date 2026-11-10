"""Independent finite key-set audit and compact task-artifact manifests."""
from mk1239_models import *
def finite():
    setup();clock('finite_unknown_key_sets');pushed('ADMISSION1239');rows=[]
    for d in designs():
        for j in range(4):
            r=random.Random(1239004000000+100*d['index']+j);key=r.randrange(256);sig=sigma(d,key);p=[[r.randrange(27) for _ in range(4)] for _ in L];ct=encode(d,sig,p)
            if j%2:ct[3][2]=(ct[3][2]+1)%83
            meta=scan(d,ct,'finite_'+d['name']+'_'+str(j),count=256);native={int(line.split()[0]):list(map(int,line.split()[1:])) for line in (ROOT/meta['output']['path']).read_text().splitlines()};exact={}
            # Independent forward-deck enumeration has no native inverse state.
            for k in range(256):
                dec=independent_decode(d,sigma(d,k),ct)
                if dec is not None:exact[k]=sum(render(d,dec,True),[])
            assert native==exact,(d['name'],j);rows.append(dict(name=d['name'],case=j,complete_keys=256,legal_keys=len(exact),match=True))
    dump('FINITE1239',dict(utc=utc(),rows=rows,packets=len(rows),complete_key_trials=256*len(rows),status='PASS'));checkpoint('verify exhaustive key and plaintext sets against independent forward decks')
def manifest():
    setup();clock('artifact_manifest');files=[];total=0
    for p in sorted(G.rglob('*')):
        if p.is_file():q=pin(p);files.append(q);total+=q['bytes']
    assert total<3*1024**3,'BULK_CAP';dump('GENERATED_MANIFEST1239',dict(utc=utc(),files=files,bytes=total,cap_bytes=3*1024**3,regenerate='Use the declared Python interpreter and mk1239_common.setup/task environment before compilation. Run original stage0 reservations/pins/sources and native compilation under TMPDIR=generated/mk1239/tmp. Original mixed-source receipts are historical. Corrected validation: mk1239_prose.py prepare,freeze,gates,grade,finish_round1; then mk1239_tail_prose.py. Prospective pushes are required at every freeze/seal. Never overwrite historical cohorts or rerun completed Eye cells. For a new replay, use new output labels and omit all actual calls.'))
def controls():
    from mk1239_campaign import noise
    setup();clock('independent_legal_control_replay');rows=[]
    for r in read(R/'EYE1239.json')['rows']:
        if not r['packet'].startswith('legal_wrong'):continue
        d=next(d for d in designs() if d['name']==r['name']);j=int(r['packet'].removeprefix('legal_wrong'));q=noise(d,1239007100000+d['index']*10000+j*1000);pt=[''.join(ABC[v] for v in x) for x in q['plaintext']];assert any(c['text']==pt and q['key'] in c['key_aliases'] for c in r['candidates']);rows.append(dict(name=d['name'],case=j,key_present=True,text_exact=True))
    if (R/'TAIL_SUMMARY1239.json').exists():
        for t in read(R/'TAIL_SUMMARY1239.json')['rows']:
            if not t['passed']:continue
            d=t['design'];seed=1239008000000+t['round']*10000
            for r in read(R/('TAIL_EYE1239_'+str(t['round'])+'.json'))['rows']:
                if not r['packet'].startswith('legal_wrong') or r['legal_keys'] is None:continue
                j=int(r['packet'].removeprefix('legal_wrong'));q=noise(d,str(seed)+':actualwrong:'+str(j));pt=[''.join(ABC[v] for v in x) for x in q['plaintext']];assert any(c['text']==pt and q['key'] in c['aliases'] for c in r['details']);rows.append(dict(name=d['name'],case=j,key_present=True,text_exact=True))
    dump('CONTROL_REPLAY1239',dict(utc=utc(),rows=rows,count=len(rows),status='PASS',Eye_reads=0,scope='Regenerate only the fresh legal-key synthetic contrasts; check the planted parameter key and exact plaintext occur in the already sealed exhaustive outputs. No actual-input search or read.'))
def tail_smoke():
    from mk1239_count import base_python
    from mk1239_tail import batch
    from mk1239_campaign import noise
    setup();clock('factoradic_independent_smoke');d=dict(designs()[0],name='SMOKE_FACTORADIC',recipe=12,index=12,count=4096,cap_seconds=180);base=base_python(12);path=G/'outputs/factoradic_smoke.bin';subprocess.run([str(G/'decoder'),'table','12','0','4096',str(path)],check=True);data=path.read_bytes();seen=set()
    for key in range(4096):
        k=key;pool=base.copy();s=[]
        while k:j=k%len(pool);k//=len(pool);s.append(pool.pop(j))
        s+=pool;value=bytes(s);assert value==data[83*key:83*(key+1)];seen.add(value)
    assert len(seen)==4096;jobs=[];answers=[]
    for j,key in enumerate((7,233)):
        p,_=natural('development','EN',str(j)+':tail_smoke');ct=encode(d,sigma(d,key),p);jobs.append(('tail_smoke_'+str(j),ct));answers.append((key,p))
    metas=batch(d,jobs)
    for meta,(key,p) in zip(metas,answers):
        cs=candidates(d,meta);assert meta['status']=='COMPLETE' and any(key in c['keys'] and c['plaintext']==p for c in cs)
    q=noise(d,'tail-smoke-string-seed');assert encode(d,q['sigma'],q['plaintext'])==q['ct'];dump('TAIL_SMOKE1239',dict(utc=utc(),independent_factoradic_permutations=4096,distinct=4096,full_packet_plants=2,string_seed_noise=True,searches=metas,status='PASS',Eye_reads=0))
def preservation():
    setup();clock('preservation_audit');spec=read(R/'MARATHON1239.json');checks=[]
    for p in spec['code']+[spec['binary']]:assert pin(ROOT/p['path'])==p;checks.append(p)
    for fn in ('PROSE_RECOVERY_FREEZE1239','TAIL_PLAN1239','TAIL_PLAN_PROSE1239'):
        p=read(R/(fn+'.json'))['code'];assert pin(ROOT/p['path'])==p;checks.append(p)
    original=read(R/'RESERVED_SET1239.json')['through_commit'];deps=['scripts/m111_1233_models.py','scripts/m111_1233_round3_models.py','scripts/m111_1233_bridge_models.py','scripts/m111_1233_late_models.py','scripts/m111_1233_root.py','scripts/s3c1230_base_root.py','scripts/m111_1233_late_roots.py','scripts/m111_1233_bridge_admission.py','scripts/fs1076_readability.py','scripts/m74g_1014_v3.py']
    for path in deps:
        raw=subprocess.check_output(['git','show',original+':'+path]);assert (ROOT/path).read_bytes()==raw;checks.append(pin(ROOT/path))
    agent=next(p for p in read(R/'PINS1239.json')['pins'] if p['path']=='AGENTS.md');assert pin(ROOT/'AGENTS.md')==agent
    count=0
    for r in read(R/'GATE_SEAL1239.json')['rows']+read(R/'EYE1239.json')['rows']:
        meta=r['scan'];assert pin(ROOT/meta['output']['path'])==meta['output'];count+=1
    for path in sorted(R.glob('TAIL_SEAL1239_*.json')):
        for meta in read(path)['rows']:assert pin(ROOT/meta['output']['path'])==meta['output'];count+=1
    for path in sorted(R.glob('TAIL_EYE1239_*.json')):
        for r in read(path)['rows']:assert pin(ROOT/r['scan']['output']['path'])==r['scan']['output'];count+=1
    if (R/'PROSE_SEAL1239.json').exists():
        for r in read(R/'PROSE_SEAL1239.json')['rows']:assert pin(ROOT/r['scan']['output']['path'])==r['scan']['output'];count+=1
    assert pin(G/'lm27.npy')==read(R/'A27V3_1239.json')['table'];dump('PRESERVATION1239',dict(utc=utc(),status='PASS',main_frozen_code_and_binary_unchanged=True,historical_dependencies_unchanged=checks,sealed_outputs_verified=count,AGENTS_unchanged=True,A27_table_unchanged=True,additional_Eye_reads=0))
if __name__=='__main__':globals()[sys.argv[1]]()
