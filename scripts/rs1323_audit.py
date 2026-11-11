"""Replay with JSON-normalized key rows; preserve the original frozen audit."""
from rs1323_common import *
from rs1323_run import verify_freeze, classify

def audit():
    clock('audit_json_before',launch=True);verify_freeze();s1=read(R/'STAGE1.json')
    independent_packets=physical_chars=counter_packets=0
    for lang in ('en','fi'):
        cal={law:read(G/'metrics'/f'1_{lang}_{law}.json') for law in ('C0nd','GENERIC')}
        for phase,laws in ((1,('C0nd','GENERIC')),(2,('L1249','W4','W8','C0nd','GENERIC'))):
            for law in laws:
                rows=read(G/'metrics'/f'{phase}_{lang}_{law}.json')
                for r in rows:
                    p=read(G/'packets'/f'{phase}_{lang}_{law}_{r["index"]}.json')
                    assert r['seed']==p['seed'] and r['spacing']==p['spacing']
                    v=statistic(p['ciphertext']);counter_packets+=1
                    for k,value in v.items():assert r[k]==value,k
                    if r['index']<2:
                        assert physical(p['plaintext'],p['q'],p['U'],p['readers'])==p['ciphertext']
                        physical_chars+=sum(L);independent_packets+=1
                        iv=independent(p['ciphertext'])
                        for k in ('counts','opportunities','z'):assert v[k]==iv[k]
                        labels=random.Random(p['seed']+23).sample(range(N),N)
                        assert statistic([[labels[g] for g in row] for row in p['ciphertext']])==v
                        # The historical sampler's pulls() returns tuple rows;
                        # JSON necessarily stores lists. Compare in packet form.
                        regenerated=plant(lang,law,p['seed'],r['index'])
                        assert json.loads(json.dumps(regenerated))==p
                if phase==2:
                    ref=next(x for x in s1['arms'] if x['law']==law and x['language']==lang)
                    for k,value in classify(rows,cal).items():assert ref[k]==value,k
    if s1['powered']:
        eye=read(R/'EYE.json');ct=read(G/'eye_ciphertext_once.json')
        assert statistic(ct)['z']==eye['z']
        for ref in s1['references']:
            s=ref['spacing'];lang=ref['language']
            rows=read(G/'metrics'/f'3_{lang}_L1249_s{s}.json')
            assert np.quantile([r['forbidden_returns'][s-1] for r in rows],[.05,.95]).tolist()==ref['central90']
    else:
        assert not (R/'EYE.json').exists() and not (G/'eye_ciphertext_once.json').exists()
        assert read(R/'STAGE2_SKIP.json')['status']=='UNPOWERED_STOP'
    events=[json.loads(x) for x in (R/'CHILDREN.jsonl').read_text().splitlines()]
    active=set();peak=0;failures=[]
    for e in events:
        if e['event']=='launch':active.add(e['pid']);peak=max(peak,len(active))
        else:
            assert e['pid'] in active;active.remove(e['pid'])
            if e['returncode']:
                assert e['stage']=='audit' and e['returncode']==1 and not e['timed_out']
                failures.append(e)
    assert peak==1 and len(active)==1 and len(failures)==1
    files=sorted(p for p in G.rglob('*') if p.is_file() and not any(x in p.parts for x in ('cache','tmp')))
    ignored=subprocess.run(['git','check-ignore','--stdin'],cwd=ROOT,
                           input=''.join(str(p.relative_to(ROOT))+'\n' for p in files),
                           text=True,stdout=subprocess.PIPE,check=True,timeout=30).stdout.splitlines()
    assert set(ignored)=={str(p.relative_to(ROOT)) for p in files}
    dump('BULK_MANIFEST',dict(files=[pin(p) for p in files],
         regenerate=['/Users/vycdev/eyeloop/venv/bin/python -B scripts/rs1323_child.py '+s
                     for s in ('stage0','freeze','stage1','stage2')]+[
                     '/Users/vycdev/eyeloop/venv/bin/python -B scripts/rs1323_audit.py'],
         regeneration_note='Use a new task-local START to replay later, retaining frozen statistical functions and seeds. The original audit failure is preserved as a historical serialization-check receipt, not required for new scientific regeneration; its expected-failure assertion can be omitted in a clean replay. Finalization refreshes live-log pins after reaping.',
         dependencies='Python3.12,numpy; exact four1279 local book bodies, no installation/download.',
         seeds=read(R/'PROTOCOL.json')['seeds']))
    dump('AUDIT',dict(status='PASS',counter_packets_replayed=counter_packets,
        independent_signature_and_physical_packets=independent_packets,
        independently_reencrypted_characters=physical_chars,
        deterministic_packet_seed_replays=independent_packets,
        global_glyph_invariance=True,exact_pilot_rank_replay=True,
        frozen_sources_and_code_unchanged=True,one_worker=True,
        prior_children_reaped=True,current_audit_reaped_by_controller=True,
        serialization_check_correction='Normalize tuple rows to JSON lists before packet equality; frozen generation/statistic/pilot untouched.',
        preserved_failed_audit_children=failures,no_new_raw_eye_read=True,owner_gate_credit=0))
    clock('audit_json_checkpoint',status='PASS')

def main():
    if len(sys.argv)>1 and sys.argv[1]=='child':audit();return
    clock('launch_audit_json',launch=True)
    failures=[e for e in map(json.loads,(R/'CHILDREN.jsonl').read_text().splitlines())
              if e['event']=='reaped' and e['returncode']]
    assert len(failures)==1 and failures[0]['stage']=='audit'
    dump('AUDIT_CORRECTION',dict(utc=utc(),original_failure=failures[0],
        original_log=pin(G/'audit.log'),corrected_audit=pin(Path(__file__)),
        cause='Historical pulls returns tuples; JSON packet rows load as lists. Normalized values agree exactly. No scientific result, seed, sampler, score, threshold or frozen code changes.',
        original_frozen_files_preserved=True))
    cap=min(1200,LIMIT-(dt.datetime.now(dt.timezone.utc)-START).total_seconds()-120)
    assert cap>0
    with (G/'audit_json.log').open('w') as log:
        begin=time.monotonic()
        proc=subprocess.Popen([sys.executable,'-B',str(Path(__file__)),'child'],
                              cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,
                              env=os.environ.copy(),start_new_session=True)
        with (R/'CHILDREN.jsonl').open('a') as f:
            f.write(json.dumps(dict(event='launch',stage='audit_json',pid=proc.pid,utc=utc(),timeout=cap))+'\n')
        timedout=False
        try:rc=proc.wait(timeout=cap)
        except subprocess.TimeoutExpired:
            timedout=True;proc.terminate()
            try:rc=proc.wait(timeout=5)
            except subprocess.TimeoutExpired:proc.kill();rc=proc.wait()
        with (R/'CHILDREN.jsonl').open('a') as f:
            f.write(json.dumps(dict(event='reaped',stage='audit_json',pid=proc.pid,utc=utc(),
                       returncode=rc,timed_out=timedout,seconds=time.monotonic()-begin))+'\n')
    print((G/'audit_json.log').read_text()[-6000:]);assert rc==0 and not timedout
    clock('reaped_audit_json')

if __name__=='__main__':main()
