"""Independent count/physical replay and timed closeout of SHORTGAP receipts."""
from sg1328_common import *
from sg1328_run import verify,classify,unchecked

def child():
    clock('audit_before',launch=True);p=verify();hi=p['G'];w=p['weighted']
    centers=read(R/'CENTERS.json');s1=read(R/'STAGE1.json')
    counter_packets=physical_packets=seed_packets=0
    # Finite conditional-placement oracle for both weighted and unit variances.
    for weighted in (False,True):
        m=[2,2,2];measure=short_contrast([1,1,0],m,4,weighted)
        contrasts=[]
        for pair in itertools.combinations(range(6),2):
            c=[sum(x//2==g for x in pair) for g in range(3)]
            q=short_contrast(c,m,4,weighted)
            contrasts.append(np.array(q['expected'])-q['weighted_forbidden_returns'])
        assert np.max(np.abs(np.mean(contrasts,axis=0)))<1e-12
        assert np.max(np.abs(np.var(contrasts,axis=0)-np.array(measure['sd'])**2))<1e-12
    # All archived task packets: primary vectors are recreated, with explicit
    # reset histories, physical card paths, and seed replay on a fixed subset.
    for path in sorted((G/'packets').glob('*.json')):
        pp=read(path);vv=vector(pp['ciphertext']);counter_packets+=1
        if path.stem.endswith(('_0','_1')):
            independent_v=independent(pp['ciphertext'],24)
            assert vv['counts']==independent_v['counts']
            assert vv['opportunities']==independent_v['opportunities']
            assert physical(pp['plaintext'],pp['q'],pp['U'],pp['readers'])==pp['ciphertext']
            assert roundtrip(pp['ciphertext'],pp['q'],pp['U'],pp['readers'])==pp['plaintext']
            labels=random.Random(pp['seed']+31).sample(range(N),N)
            assert vector([[labels[g] for g in row] for row in pp['ciphertext']])==vv
            physical_packets+=1
            phase='dev' if path.stem.startswith(('diag_','1_','2_')) else 'fresh'
            regenerated=plant(pp['language'],pp['law'],pp['seed'],int(path.stem.rsplit('_',1)[1]),s=pp['spacing'],phase=phase)
            assert json.loads(json.dumps(regenerated))==pp
            seed_packets+=1
    for li,lang in enumerate(('en','fi')):
        for law in ('C0nd','GENERIC'):
            rows=read(G/'metrics'/f'diag_{lang}_{law}.json')
            for i,row in enumerate(rows['conditioned']):
                pp=read(G/'packets'/f'diag_{lang}_{law}_{i}.json')
                vv=vector(pp['ciphertext'])
                for k,v in vv.items():assert row[k]==v
                assert vector(unchecked(pp))==rows['unconditioned'][i]
            if law=='C0nd':
                for hh,ww in OPTIONS:
                    cc=np.mean([short_contrast(v['counts'],v['opportunities'],hh,ww)['raw_z'] for v in rows['conditioned']],axis=0).tolist()
                    assert cc==centers[lang][option_name(hh,ww)]
        devcal=dict(C0nd=read(G/'metrics'/f'1_{lang}_C0nd.json'))
        devplants=read(G/'metrics'/f'2_{lang}_L1249_G24.json')
        for option in read(R/'DEV.json')['options']:
            assert classify(devplants,devcal,option['G'],option['weighted'],centers,lang)==option['rates'][lang]
        cal={law:read(G/'metrics'/f'3_{lang}_{law}_G{hi}.json') for law in ('C0nd','GENERIC')}
        for phase,laws in ((1,('C0nd',)),(2,('L1249',)),(3,('C0nd','GENERIC')),(4,LAWS)):
            for law in laws:
                tag=f'{phase}_{lang}_{law}'+('_G24' if phase==2 else f'_G{hi}' if phase>=3 else '')
                rows=read(G/'metrics'/(tag+'.json'))
                for i,row in enumerate(rows):
                    pp=read(G/'packets'/(tag+f'_{i}.json'));vv=vector(pp['ciphertext'])
                    assert pp['seed']==row['seed'] and pp['book']==row['book'] and pp['spacing']==row['spacing']
                    for k,v in vv.items():assert row[k]==v
                if phase==4:
                    ref=next(x for x in s1['arms'] if x['law']==law and x['language']==lang)
                    assert dict(language=lang,law=law,**classify(rows,cal,hi,w,centers,lang))==ref
    if not s1['powered']:
        assert read(R/'STAGE2_SKIP.json')['raw_eye_reads']==0
        assert not (R/'EYE.json').exists()
    events=[json.loads(x) for x in (R/'CHILDREN.jsonl').read_text().splitlines()]
    active=set();peak=0;failures=[]
    for e in events:
        if e['event']=='launch':active.add(e['pid']);peak=max(peak,len(active))
        else:
            assert e['pid'] in active;active.remove(e['pid'])
            if e['returncode']:failures.append(e)
    assert peak==1 and len(active)==1
    assert [(e['stage'],e['returncode'],e['timed_out']) for e in failures]==[('stage0',1,False),('dev',1,False)]
    dump('AUDIT',dict(status='PASS',counter_packets_replayed=counter_packets,
        independent_signature_physical_glyph_packets=physical_packets,
        independent_physical_characters=physical_packets*sum(L),deterministic_seed_replays=seed_packets,
        finite_weighted_and_unit_variance_oracle=True,all_dev_and_pilot_ranks_replayed=True,
        all_conditioning_center_values_replayed=True,frozen_code_and_sources_unchanged=True,
        one_numerical_worker=True,peak_timed_children=peak,
        implementation_errors=[dict(preserved_log=pin(G/'stage0_implementation_error.log'),
            cause='A pre-run edit matched the legacy variance line instead of the new weighted line; NameError before diagnostic packets. Corrected before Stage0 rerun, dev or freeze.'),
            dict(preserved_log=pin(G/'dev_serialization_error.log'),cause='numpy boolean produced an int64 summary count that JSON rejected; cast unique-top flag to native bool, then serialize the identical saved dev packets and scores. No new draws, threshold or rank change; corrected before freeze or fresh generation.')],
        no_new_raw_eye_read=True,no_fitted_key_or_unknown_decode=True,owner_gate_credit=0))
    clock('audit_checkpoint',status='PASS')

def main():
    if len(sys.argv)>1 and sys.argv[1]=='child':child();return
    clock('launch_audit',launch=True)
    cap=min(900,LIMIT-(dt.datetime.now(dt.timezone.utc)-START).total_seconds()-120)
    assert cap>0
    with (G/'audit.log').open('w') as log:
        begin=time.monotonic()
        proc=subprocess.Popen([sys.executable,'-B',str(Path(__file__)),'child'],cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,env=os.environ.copy())
        with (R/'CHILDREN.jsonl').open('a') as f:f.write(json.dumps(dict(event='launch',stage='audit',pid=proc.pid,utc=utc(),timeout=cap))+'\n')
        timedout=False
        try:rc=proc.wait(timeout=cap)
        except subprocess.TimeoutExpired:
            timedout=True;proc.terminate()
            try:rc=proc.wait(timeout=5)
            except subprocess.TimeoutExpired:proc.kill();rc=proc.wait()
        with (R/'CHILDREN.jsonl').open('a') as f:f.write(json.dumps(dict(event='reaped',stage='audit',pid=proc.pid,utc=utc(),returncode=rc,timed_out=timedout,seconds=time.monotonic()-begin))+'\n')
    print((G/'audit.log').read_text()[-5000:]);assert rc==0 and not timedout
    clock('reaped_audit')

if __name__=='__main__':main()
