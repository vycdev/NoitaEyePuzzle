"""Read-only1220collection with the unchanged1232replay and prefix rules."""
from cr1235_common import *
JOB=Path('/Users/vycdev/code/NoitaEyePuzzle-longjob-cribmenu_job_1220')
OUT=JOB/'results/cribmenu_job_1220/generated'
defs(ROOT/'scripts/cf1232_job.py',{'summary','replay'},globals())

def precheck():
    setup();clock('stage2_collection_precheck')
    old=read(ROOT/'results/copyfree_1232_20261109/JOBCOLLECT_FREEZE1232.json')
    assert old['collector']==pin(ROOT/'scripts/cf1232_job.py')
    assert read(ROOT/'results/copyfree_1232_20261109/JOBCOLLECT_REPLAY_CONTROLS1232.json')['status']=='PASS'
    tests=[]
    for n,real,decoy,cap,expected in [(4,'SAT','UNSAT',None,'MENU_EXCESS'),(3,'SAT','UNSAT',None,'NO_MENU_EXCESS'),(4,'SAT','UNSAT',2,'NO_MENU_EXCESS')]:
        rows={f'{k}{i}':dict(kind=k,index=i,status=real if k=='real'else'CAPPED'if i==cap else decoy)for i in range(n)for k in('real','decoy')}
        ss=summary(rows);assert ss['MENU_EXCESS']==expected;tests.append(ss)
    dump('JOBCOLLECT_FREEZE1235',dict(utc=utc(),inherited_freeze=pin(ROOT/'results/copyfree_1232_20261109/JOBCOLLECT_FREEZE1232.json'),inherited_replay_controls=pin(ROOT/'results/copyfree_1232_20261109/JOBCOLLECT_REPLAY_CONTROLS1232.json'),unchanged_summary_and_physical_replay_source=old['collector'],collector=pin(Path(__file__)),prefix_checks=tests,rules=old['rules'],required_job_calls=old['required_job_calls'],only_adaptation='Storage/receipt names; any ciphertext needed for SAT replay is taken only from the finished job emitted cache/parent artifacts, never the executor original Eye packet. Stop on any exactly re-encrypting realSAT as task directs, regardless of A27.',Eye_parent_payloads_read=0))
    checkpoint('stage2 reuse unchanged1232collection freeze and replay controls')

def collect():
    setup();clock('stage2_collect_start');status=job_status('stage2_collect_start')
    assert ' running,'not in status and ' starting,'not in status,'JOB_NOT_ENDED'
    pushed('JOBCOLLECT_FREEZE1235')
    checkpoint_data=read(OUT/'CHECKPOINT.json');rows=checkpoint_data['rows'];result=read(OUT/'RESULT.json');ss=summary(rows)
    assert result['phase']=='FINISHED'and result['completed']==1146 and ss['completed']==1146
    for k in('completed','complete_equal_prefix','MENU_EXCESS','prefix_real_SAT','prefix_decoy_SAT'):assert result[k]==ss[k],k
    expected={f'{kind}_{i}'for i in range(317)for kind in('real','decoy')}|{f'parent_{p}_{i}'for i in range(64)for p in range(8)}
    assert set(rows)==expected
    oldfreeze=read(ROOT/'results/cribjob2_1220_20261109/FREEZE_JOB1220.json')
    for label in('ranked_real','ranked_decoy'):assert pin(ROOT/oldfreeze[label]['path'])==oldfreeze[label]
    bank=read(ROOT/oldfreeze['ranked_real']['path']);decoy=read(ROOT/oldfreeze['ranked_decoy']['path'])
    sat=[];eye=None;parents=None
    for id,r in rows.items():
        assert r['status']in('SAT','UNSAT','CAPPED')
        if r['status']!='SAT':continue
        p=JOB/r['output']['path'];raw=p.read_bytes();assert sha(raw)==r['output']['sha256']and len(raw)==r['output']['bytes'];o=json.loads(raw)
        assert o['status']=='SAT'
        if r['kind']in('real','decoy'):
            if eye is None:
                raw=(JOB/'generated/cj1220/jobrun/eye_packet.json').read_bytes();assert sha(raw)==read(ROOT/'results/cribjob2_1220_20261109/FREEZE_JOB1220.json')['packet_sha256'];x=json.loads(raw);eye=x.get('ct',x.get('ciphertext'))
            ct=eye
        else:
            if parents is None:parents=read(JOB/'generated/cj1220/jobrun/parents.json')
            ct=parents[r['parent']]['ct']
        assert replay(o)==ct,(id,'PHYSICAL_REENCRYPTION')
        opening=(decoy if r['kind']=='decoy'else bank)[r['index']]['letters']
        assert all(row[:12]==[ABC.index(c)for c in text]for row,text in zip(o['plaintext'],opening)),(id,'C12_OPENING')
        from cr1235_readability import score
        sf=score(o['plaintext']);s=dict(id=id,kind=r['kind'],index=r['index'],output=r['output'],independent_reencryption=True,characters=1027,A27_v3=sf,readable=bool(sf['accepted_v3']));sat.append(s)
        if r['kind']=='real' or sf['accepted_v3']:
            dump('ALERT1235_'+id,dict(utc=utc(),id=id,kind=r['kind'],plaintext=[''.join(ABC[a]for a in row)for row in o['plaintext']],key=o['key'],tau=o['tau'],sigma=o['sigma'],independent_reencryption=True,A27_v3=sf,rule='Pinned1220 M1-6 C12'))
            print('VERIFIED_REAL_SAT_STOP'if r['kind']=='real'else'READABLE_CONTROL',id,flush=True)
    bank=read(ROOT/'generated/m104_1193/ranked_real.json');decoy=read(ROOT/'generated/m104_1193/ranked_decoy.json')
    decisions=[];caps=[];pairs=[]
    for i in range(317):
        real=rows[f'real_{i}'];d=rows[f'decoy_{i}'];qual=real['status']=='UNSAT'and d['status']in('SAT','UNSAT')
        pairs.append(dict(index=i,real=real['status'],decoy=d['status'],exactly_excluded_with_decoy_decided=qual))
        if qual:decisions.append(dict(rank=i,entry_id=bank[i]['id'],real_status=real['status'],decoy_status=d['status'],opening_SHA=sha(json.dumps(bank[i]['letters'],separators=(',',':')).encode())))
        if real['status']=='CAPPED' or d['status']=='CAPPED':
            caps.extend(dict(id=f'{kind}_{i}',kind=kind,index=i,previous_status='CAPPED',letters=(bank if kind=='real'else decoy)[i]['letters'])for kind in('real','decoy')if rows[f'{kind}_{i}']['status']=='CAPPED')
    caps.extend(dict(id=id,kind='parent',index=r['index'],parent=r['parent'],previous_status='CAPPED',letters=bank[r['index']]['letters'])for id,r in sorted(rows.items(),key=lambda it:(it[1]['index'],it[1].get('parent',-1)))if r['kind']=='parent'and r['status']=='CAPPED')
    write(G/'inputs/recap_calls.json',caps)
    matched={kind:dict(collections.Counter(r['status']for r in rows.values()if r['kind']==kind and r['index']<64))for kind in('real','decoy','parent')}
    matched['per_parent']={str(p):dict(collections.Counter(r['status']for r in rows.values()if r['kind']=='parent'and r['parent']==p))for p in range(8)}
    matched['scope']='Same first64openings onEye and each of8structuralparent packets;512parentcalls are not512independent packets. LaterEye menu ranks have no parent comparison.'
    dump('PARENT_COMPARISON1235',dict(utc=utc(),matched_window=matched,all_menu_paired_statuses=dict(collections.Counter(real['status']+'/'+rows['decoy_'+str(real['index'])]['status']for real in rows.values()if real['kind']=='real')),SAT_counts={kind:ss['by_kind'][kind].get('SAT',0)for kind in('real','decoy','parent')},no_population_rate_claim=True))
    dump('EXCLUSIONS1235',dict(utc=utc(),scope='Only frozenBANK1193 M1-6C12 openings; exactUNSAT real AND paireddecoy decided. Other model families not excluded. Caps UNKNOWN.',count=len(decisions),entries=decisions,pairs=pairs))
    dump('JOBCOLLECT1235',dict(utc=utc(),status='COLLECTED',runner=status,progress=result,summary=ss,SAT_verifications=sat,all_SAT_independently_verified=True,verified_real_SAT=[r['id']for r in sat if r['kind']=='real'],readable_real=[r['id']for r in sat if r['kind']=='real'and r['readable']],readable_decoy=[r['id']for r in sat if r['kind']=='decoy'and r['readable']],readable_parent=[r['id']for r in sat if r['kind']=='parent'and r['readable']],checkpoint_pin=pin(OUT/'CHECKPOINT.json'),result_pin=pin(OUT/'RESULT.json'),complete_checkpoint_output=pin(OUT/'CHECKPOINT.json'),recap_calls=pin(G/'inputs/recap_calls.json'),recap_pair_policy='Capped members only, each real followed by its paired capped decoy in original rank order. Previously decided companions carry unchanged, with no repeated solver work. Capped parents follow in rank,parent order.',caps=[dict(id=id,kind=r['kind'],index=r['index'],parent=r.get('parent'))for id,r in rows.items()if r['status']=='CAPPED'],no_job_writes=True,no_solver_calls=True,exactly_excluded_openings=len(decisions),Eye_vs_parents='No positive SAT contrast'if not sat else'See exact independently checked SAT comparison',caps_are_UNKNOWN=True))
    collected=read(R/'JOBCOLLECT1235.json');collected['matched_parent_comparison']=matched
    collected['Eye_vs_parents']='Matched first64openings: Eye real '+json.dumps(matched['real'],sort_keys=True)+'; Eye decoy '+json.dumps(matched['decoy'],sort_keys=True)+'; 8parents x64 '+json.dumps(matched['parent'],sort_keys=True)+'. '+('No positive SAT contrast.'if not sat else'See independently checked SAT comparison.')
    dump('JOBCOLLECT1235',collected)
    checkpoint('stage2 final1220counts everySAT verified completeprefix menu comparison')
    if any(r['kind']=='real'for r in sat):return 42
    return 0

def snapshot():
    clock('stage2_not_collected_cutoff');status=job_status('stage2_cutoff');p=read(OUT/'PROGRESS.json');p.pop('prefix_labels',None)
    dump('JOBCOLLECT1235',dict(utc=utc(),status='NOT_COLLECTED',runner=status,progress=p,reason='1220notended at3h10 elapsed; skip allStage4submission and retain draft only',caps_are_UNKNOWN=True))
    checkpoint('stage2 NOT_COLLECTED external runningjob cutoff')

if __name__=='__main__':
    if sys.argv[1]=='precheck':precheck()
    elif sys.argv[1]=='collect':sys.exit(collect())
    elif sys.argv[1]=='snapshot':snapshot()
