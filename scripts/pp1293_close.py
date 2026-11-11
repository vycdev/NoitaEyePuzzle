"""Final PHASEPOS rank replay, scope receipts and artifact inventory."""
from pp1293_common import *
import urllib.parse

def rank_replay():
    if not (R/'EYE.json').exists():return
    eye=read(R/'EYE.json');values=np.array(eye['values']);checks=0
    for lang,model in itertools.product(('en','fi'),('P','T')):
        tag=f'{lang}_{model}';a=next(x for x in eye['comparisons'] if x['arm']==tag)
        cal=np.load(G/(tag+'_cal.npy'));ref=np.load(G/(tag+'_ref.npy'))
        def pvalue(c,r,x):
            mu=c.mean(axis=0);sd=c.std(axis=0,ddof=1);z=max((x-mu)/sd)
            mx=[max((row-mu)/sd) for row in r]
            return (1+sum(v>=z for v in mx))/(len(r)+1)
        p=float(pvalue(cal,ref,values));assert p==a['omnibus_p'];checks+=1
        p2=float(pvalue(np.concatenate((cal,-cal),axis=1),np.concatenate((ref,-ref),axis=1),np.concatenate((values,-values))));assert p2==a['C0nd_two_sided_p'];checks+=1
        lc=np.load(G/(tag+'_Lcal.npy'));lr=np.load(G/(tag+'_Lref.npy'))
        pl=float(pvalue(-lc,-lr,-values));assert pl==a['L1249_lower_corrected_p'];checks+=1
    counts=np.load(G/'eye_time_profiles.npy');assert counts.shape==(N,max(L)) and counts.sum()==len(CELLS)
    assert np.array_equal(counts.sum(axis=0),np.bincount(TIMES,minlength=max(L)))
    dump('STAGE2_REPLAY',dict(passed=True,independent_rank_values=checks,stored_time_profile_nodes=int(counts.sum()),original_public_input_reopened=False,statistics_recomputed_from_public_input=False,outcome=eye['outcome']))

def alias_recheck():
    subprocess.run(['git','-c','pack.threads=1','fetch','origin','main'],check=True,timeout=60)
    src=read(R/'SOURCES.json');rev=subprocess.check_output(['git','rev-parse','origin/main'],text=True).strip()
    changed=subprocess.check_output(['git','diff','--name-only',src['audit_revision'],rev],text=True).splitlines()
    paths=[p for p in changed if not p.startswith(('scratch/','raw/','truth/','results/phasepos_1293_20261111/')) and '/generated/' not in p and re.search(r'(^|_)(?:RESERVATIONS?|SOURCES?|NOVELTY)(?=\d|_|\.|$)',Path(p).name,re.I) and Path(p).suffix in ('.json','.jsonl','.md')]
    def norm(v):return re.sub('[^a-z0-9]+',' ',unicodedata.normalize('NFKD',html.unescape(urllib.parse.unquote(str(v)))).lower().encode('ascii','ignore').decode()).strip()
    names={norm(b['title']):b['id'] for b in src['books']};ids={b['id'] for b in src['books']};hits=[];checked=[]
    for p in paths:
        proc=subprocess.run(['git','show',rev+':'+p],capture_output=True)
        if proc.returncode:continue
        checked.append(dict(path=p,sha256=hashlib.sha256(proc.stdout).hexdigest()))
        def walk(x):
            if isinstance(x,dict):
                for k,v in x.items():
                    if isinstance(v,str) and (v in ids or ('title' in k.lower() and norm(v) in names)):hits.append(dict(path=p,field=k,value=v))
                    walk(v)
            elif isinstance(x,list):
                for v in x:walk(v)
        try:
            if p.endswith('.json'):walk(json.loads(proc.stdout))
            elif p.endswith('.jsonl'):
                for line in proc.stdout.decode().splitlines():walk(json.loads(line))
            else:
                for name in names:
                    if name in norm(proc.stdout.decode()):hits.append(dict(path=p,title=name))
        except json.JSONDecodeError:raise
    dump('ALIAS_RECHECK',dict(original_audit_revision=src['audit_revision'],latest_revision=rev,new_or_modified_metadata=checked,collisions=hits,passed=not hits,scope='Incremental committed source/reservation/novelty metadata since the original full audit, excluding this task. Exact IDs and normalized whole title fields. Original full provider/link audit remains SOURCES.'))
    assert not hits,'CONCURRENT_SOURCE_COLLISION'

def run():
    clock('closeout_before');rank_replay();alias_recheck()
    for p in read(R/'PROTOCOL.json')['code_pins']:assert pin(ROOT/p['path'])==p
    files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file() and not any(x in p.parts for x in ('tmp','cache'))]
    dump('BULK_MANIFEST',dict(files=files,bytes=sum(x['bytes'] for x in files),regeneration='Restore exact SOURCES raw/body captures from recorded public URLs, enforcing hashes; use the frozen pp1293_common.plant/statistics and PROTOCOL seeds to rebuild synthetic arrays only. Preserve the original protocol and scientific receipts; ARM receipts are resume markers, so archive them in an isolated replay checkout before invoking pilot. Set a fresh bookkeeping START in memory for a later replay, preserving code/statistics. Stage2 synthetic Lcal/Lref seeds are separately frozen. Do not rerun the original Eye measurement; pp1293_close.rank_replay uses stored values only. Stage3 was not run under outcome C and no names implementation is claimed.'))
    stage1=read(R/'STAGE1.json');eye=read(R/'EYE.json') if (R/'EYE.json').exists() else None
    dump('CLOSEOUT',dict(start_utc=START.isoformat(),end_utc=dt.datetime.now(dt.timezone.utc).isoformat(),charged_awake_seconds=(dt.datetime.now(dt.timezone.utc)-START).total_seconds(),powered=stage1['powered'],outcome=eye['outcome'] if eye else 'unpowered at eye depth',max_numerical_workers=1,max_processes=2,helper_processes_remaining=0,public_eye_input_reads=1 if eye else 0,eye_key_fit=False,eye_decoder=False,recovery_gate_credit=False,private_fixture_access=False,shared_ledger_map_or_AGENTS_edited=False,bulk=pin(R/'BULK_MANIFEST.json'),replay_reporting_repair='Initial replay completed comparisons but JSON serialization rejected numpy.int64. Cast report scalars to Python int/float and rerun. No frozen code or scientific outputs changed.'))
    clock('closeout_complete')
if __name__=='__main__':run()
