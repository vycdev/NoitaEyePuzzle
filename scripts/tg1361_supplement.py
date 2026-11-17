"""Additional frozen-check receipts for the synthetic 29-card job; no search."""
from tg1361_grade import *

def run():
    clock('supplement_before')
    restore=read(PRIOR/'RESTORED.json')
    verified=[]
    for name in ('inputs_seal','protocol'):
        rec=restore[name]
        assert pin(ROOT/rec['path'])==rec
        verified.append(rec)
    seal=read(R/'SEAL.json')
    for row in seal['rows']:
        for field in ('input','output'):
            rec=row[field]['copy']
            assert pin(ROOT/rec['path'])==rec
    segments=read(R/'SEGMENT_MANIFEST.json')['rows']
    for row in segments:
        for field in ('best','endpoint'):
            if row[field]:
                rec=row[field]['copy']
                assert pin(ROOT/rec['path'])==rec
    rr=readability()
    rows=[]
    # An endpoint can lose incumbent selection; check it too, without treating
    # this extra diagnostic as a different output-selection or success rule.
    for row in segments:
        if row['tag']==NEG[0] or not row['endpoint']:
            continue
        out=read(ROOT/row['endpoint']['copy']['path'])
        f=rr['features'](out['plaintext'])
        ind=rr['independent_features'](out['plaintext'])
        assert all(abs(f[k]-ind[k])<1e-7 for k in f)
        rows.append(dict(tag=row['tag'],segment=row['segment'],certificate=out['certificate'],
                         A27v3=f,check_1298_failure=bool(out['certificate'] or f['accepted_v3'])))
    write(R/'SUPPLEMENT.json',dict(prior_1326_commitments=verified,
        selected_and_segment_copy_hashes_rechecked=True,
        available_null_raw_endpoints=len(rows),rows=rows,
        raw_endpoint_failures=sum(x['check_1298_failure'] for x in rows),
        missing_raw_endpoints=[dict(tag=x['tag'],segment=x['segment']) for x in segments if not x['endpoint']],
        caveat='Null incumbent checks are in NULL_READABILITY.json; this also checks every available raw released endpoint with the same frozen criterion. Finnish A27v3 remains diagnostic.',
        checkpoint=clock('supplement_checkpoint')))

if __name__=='__main__':
    if sys.argv[1:] == ['--run']:
        run()
    else:
        clock('supplement_launch')
        start=time.clock_gettime(time.CLOCK_UPTIME_RAW)
        proc=None
        try:
            with (G/'tmp/supplement.log').open('w') as fd:
                proc=subprocess.Popen([PY,'-B',str(Path(__file__)),'--run'],stdout=fd,stderr=subprocess.STDOUT)
                with (R/'CHILDREN.jsonl').open('a') as f:
                    f.write(json.dumps(dict(utc=utc(),event='launch',stage='supplement',pid=proc.pid,cap=300))+'\n')
                proc.wait(timeout=300)
        finally:
            if proc is not None:
                if proc.poll() is None:proc.kill()
                proc.wait()
                with (R/'CHILDREN.jsonl').open('a') as f:
                    f.write(json.dumps(dict(utc=utc(),event='reap',stage='supplement',pid=proc.pid,
                        returncode=proc.returncode,seconds=time.clock_gettime(time.CLOCK_UPTIME_RAW)-start))+'\n')
        assert proc.returncode==0,(G/'tmp/supplement.log').read_text()[-5000:]
        print(json.dumps(dict(stage='supplement',status='PASS',clock=clock('supplement_reaped'))))
