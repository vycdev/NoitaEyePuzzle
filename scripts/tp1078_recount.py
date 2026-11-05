"""Independent JSON/input recount; no numerical puzzle search is invoked."""
from tp1078_common import *
def pilot():
    clock('stage5_pilot_recount_before');from lj1050_canonical import semantic_output
    seal=read(R/'SHARD1078.json');jobs=read(G/'PLAN1078.json');assert len(jobs)==21004 and sha(G/'PLAN1078.json')==seal['plan']['sha256']
    known={x['name']:x for x in jobs};assert len(known)==21004;rows=[];seen=set();totals=collections.defaultdict(lambda:dict(calls=0,keys=0,caps=0,seconds=0.))
    for p in sorted((G/'pilot').glob('batch_*/calls/*.json')):
        r=read(p);r['receipt_path']=str(p.relative_to(ROOT));j=known[r['name']];assert r['name']not in seen;seen.add(r['name']);work=p.parents[1];out=work/r['output_path'];assert sha(out)==r['output_sha256']
        assert hashlib.sha256(j['raw_input'].encode()).hexdigest()==r['input_sha256'];assert len(list((work/'attempts').glob(p.stem+'_*.start.json')))==1,'NO_COMPLETED_RETRY'
        starts=list((work/'attempts').glob(p.stem+'_*.start.json'));stem=starts[0].name.removesuffix('.start.json');ip=work/'attempts'/(stem+'.in');assert ip.read_text()==j['raw_input']
        raw=[json.loads(line)for line in out.read_text().splitlines()];s=raw[-1];hh=[x for x in raw if 'q'in x];assert s['summary']and s['hits']==r['hits']==len(hh)
        assert r['exhaustive']==s['exhaustive']and r['status']==s['status'];assert digest(hh)==r['raw_witnesses_sha256']and digest(semantic_output(raw))==r['semantic_output_sha256']
        assert r['wall_seconds']>=0;key=r['phase']+'_'+r['source_kind'];v=totals[key];v['calls']+=1;v['keys']+=r['hits'];v['caps']+=not r['exhaustive'];v['seconds']+=r['wall_seconds'];rows.append(r)
    cp=read(R/'PILOT_CHECKPOINT1078.json');assert len(rows)==cp['completed'];assert cp['unrun']==21004-len(rows)
    unrun=read(G/'UNRUN1078.json');assert {r['name']for r in unrun}==set(known)-seen
    assert digest({r['name']:r['output_sha256']for r in rows})==cp['output_digest']
    entries=read(G/'ENTRIES1078.json');rng=random.Random(1078000001);real=rng.sample(range(1003,486721),2000);d2=set(rng.sample(range(1,48573),200))
    assert [r['rank']for r in entries if r['kind']=='real']==real and [r['rank']for r in entries if r['kind']=='D1']==real and {r['rank']for r in entries if r['kind']=='D2'}==d2
    assert len({digest(e['prefixes'])for e in entries})==4200
    assert len({r['input_sha256']for r in rows})==len(rows),'duplicate physical input within shard'
    controls=[r for r in rows if r['phase']=='control'];assert len(controls)==4 and all(r['hits']==1 and all(h['characters']==1027 and h['reencrypted_all_nine']for h in r['emitted'])for r in controls)
    price=read(R/'PRICE1078.json')
    for k in ['real','D1','D2']:
        t=totals['parent_'+k];assert t['calls']==price['classes'][k]['calls']and t['keys']==price['classes'][k]['legal_keys']and t['caps']==price['classes'][k]['caps']
    before=read(G/'maintenance/BEFORE_RESUME_INDEX1078.json')
    for p,h in before.items():assert sha(ROOT/p)==h,p
    bybatch=collections.defaultdict(list)
    for row in rows:bybatch[int(Path(row['receipt_path']).parts[-3].split('_')[1])].append(row)
    effective={}
    for batch in read(G/'BATCHES1078.json'):
        rr=bybatch[batch['batch']];extra=max(0.,batch['wall_seconds']-sum(r['wall_seconds']for r in rr))/len(rr)
        for row in rr:effective[row['name']]=row['wall_seconds']+extra
    weighted=0.
    for phase in ['parent','null0','null1','null2','null3']:
        for kind,n in [('real',485718),('D1',485718),('D2',48572)]:
            rr=[r for r in rows if r['phase']==phase and r['source_kind']==kind]
            weighted+=n*sum(effective[r['name']]for r in rr)/len(rr)
    assert abs(weighted/3600-price['worker_hours'])<1e-9
    assert price['two_worker_hours']==price['worker_hours']/2
    write(R/'RECOUNT_PILOT1078.json',dict(status='PASS',calls=len(rows),unrun=len(unrun),controls=4,control_exact_reencrypted_characters=4108,total_calls_with_keys=sum(r['hits']>0 for r in rows),eye_or_null_calls_with_keys=sum(r['hits']>0 for r in rows if r['phase']!='control'),totals=dict(totals),uniform_rank_sample_replayed=True,one_to_one_D1_verified=True,all_native_summaries_and_hashes_checked=True,no_completed_calls_repeated=True,sealed_outputs_match=True))
    clock('stage5_pilot_recount_checkpoint',calls=len(rows),unrun=len(unrun))
def ranges(rows,begin,end):
    cursor=begin;total=0;seconds=0.
    for z in rows:
        assert z['begin']==cursor and cursor<z['end']<=min(z['requested_end'],cursor+2**24)
        assert z['seed_count']==z['end']-z['begin']==sum(z['depth_histogram'].values())
        assert z['complete']==(z['end']==z['requested_end']);assert z['seconds']>=0
        cursor=z['end'];total+=z['seed_count'];seconds+=z['seconds']
    assert cursor==end and total==end-begin;return dict(chunks=len(rows),seeds=total,native_seconds=seconds,range=[begin,end])
def census():
    clock('stage5_census_recount_before');now=read(R/'EYE1078_M69-09.json');old=read(CP/'EYE1072_M69-09.json');p=read(old['output']['path']);z=read(G/'eye09/eye.json')
    assert sha(old['output']['path'])==old['output']['sha256']and sha(G/'eye09/eye.json')==now['output']['sha256']
    ct=read(G/'inputs/EYE_INPUT1078.json')['ciphertext']
    assert list(map(len,ct))==L and p['input_sha256']==z['input_sha256']==digest(ct)
    before=ranges(p['rows'],0,1739980800);after=ranges(z['rows'],1739980800,now['combined_range'][1]);assert sum([r['hits']for r in z['rows']],[])==z['hits']==now['legal_keys']
    assert now['new_seeds']==after['seeds']and now['native_seconds']==after['native_seconds']
    assert read(G/'eye09/SEAL.json')['sha256']==sha(G/'eye09/eye.json')
    assert now['resume_range']==(None if now['combined_range'][1]==2**32 or now['legal_keys']else[now['combined_range'][1],2**32])
    n=read(CP/'NULLS1072_M69-09.json');nc=0
    for r in n['rows']:
        for k in ['input','output']:assert sha(r[k]['path'])==r[k]['sha256']
        o=read(r['output']['path']);assert not o['hits']and o['complete'];assert sum(v['seed_count']for v in o['rows'])==8388608
        for v in o['rows']:assert v['seed_count']==v['end']-v['begin']==sum(v['depth_histogram'].values())
        nc+=sum(v['seed_count']for v in o['rows'])
    write(R/'RECOUNT_CENSUS1078.json',dict(status='PASS',previous=before,new=after,combined_range=now['combined_range'],combined_seeds=before['seeds']+after['seeds'],resume_range=now['resume_range'],legal_keys=len(now['legal_keys']),nulls=4,null_seeds=nc,new_null_calls=0,authenticated_nulls=pin(R/'NULLS1078.json'),label=now['label'],no_overlap_or_gap=True))
    clock('stage5_census_recount_checkpoint',combined_seeds=before['seeds']+after['seeds'],label=now['label'])
def manifest():
    clock('stage5_manifest_before');files=[]
    for p in sorted(G.rglob('*')):
        if p.is_file():files.append(pin(p))
    full=G/'GENERATED_MANIFEST_FULL1078.json';files=[x for x in files if x['path']!=str(full.relative_to(ROOT))];write(full,dict(files=files,self_excluded=True))
    write(R/'GENERATED_MANIFEST1078.json',dict(status='SEALED',files=len(files),bytes=sum(x['bytes']for x in files),full_manifest=pin(full),dependencies='Python3.12stdlib,numpy for bootstrap; frozen1059nativeengine and989dylib; one numerical worker, no install.',sources=[pin(TAIL/'REQUEST_DRAFT_1059_READY.json'),pin(CP/'NULLS1072_M69-09.json'),pin(OLD/'FREEZE989.json')],reproduction='Seed1078000001uniform sample, original1059Runner and packet/engine atSHARD1078pins. Historical Eye attempts must not rerun automatically. Recount only:python-Bscripts/tp1078_recount.py pilot/census. Frozen1072enumerate_once resumes only exact untouched range fromEYE1078_M69-09.',seeds=['1078000001sample','1078000002bootstrap'],fresh_book_ids=[],protected1009_touched=False))
    clock('stage5_manifest_checkpoint',files=len(files),bytes=sum(x['bytes']for x in files))
if __name__=='__main__':{'pilot':pilot,'census':census,'manifest':manifest}[sys.argv[1]]()
