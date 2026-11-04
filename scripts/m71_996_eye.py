"""Single authenticated packet access, four certified nulls, one call per gate."""
from m71_996_common import *
import m71_996_models as M
import m71_996_reference as V
from m71_996_native import Native
from m71_996_nulls import null904
from m71_996_nullcert import certificate
def passed(): return [r['proposal'] for r in read(R/'GATE996.json')['rows'] if r['label']=='GATE_PASS']
def frame():
    assert passed() and (R/'PUSHED_GATE_RESULTS996.json').exists()
    freeze=read(R/'EYE_FREEZE996.json')
    assert all(sha(ROOT/p)==h for p,h in freeze['files'].items()), 'FROZEN_SOURCE_CHANGED'
    assert all(sha(ROOT/p)==v['sha256'] for p,v in freeze['binaries'].items()), 'FROZEN_BINARY_CHANGED'
    assert not (R/'EYE_READ_STARTED996.json').exists(), 'NO_SECOND_EYE_READ'
    write(R/'EYE_READ_STARTED996.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),gate_sha256=sha(R/'GATE996.json'),freeze_sha256=sha(R/'EYE_FREEZE996.json'),source='data/derived/messages.json',raw_reads=1))
    raw=(ROOT/'data/derived/messages.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest()==read(R/'EYE_FREEZE996.json')['raw_sha256']
    values=json.loads(raw)['messages']; names=['east1','west1','east2','west2','east3','west3','east4','west4','east5']
    ct=[values[n]['values'][1:] for n in names]
    validate_framing(ct)
    assert set(flatten(ct))==set(range(83)) and all(x!=y for row in ct for x,y in zip(row,row[1:]))
    write(G/'EYE_INPUT.json',dict(ciphertext=ct)); assert sha(G/'EYE_INPUT.json')==PACKET_SHA
    write(R/'EYE_INPUT_RECEIPT996.json',dict(raw_reads=1,source_sha256=hashlib.sha256(raw).hexdigest(),packet_sha256=sha(G/'EYE_INPUT.json'),packet_bytes=(G/'EYE_INPUT.json').stat().st_size,total=1027,labels=83,lengths=L,opening_forks=36,no_adjacent_doubles=True))
def run():
    assert not (R/'EYE_RESULTS996.json').exists(), 'NO_EYE_CAMPAIGN_RETRY'
    freeze=read(R/'EYE_FREEZE996.json')
    assert all(sha(ROOT/p)==h for p,h in freeze['files'].items()), 'FROZEN_SOURCE_CHANGED'
    assert sha(G/'EYE_INPUT.json')==PACKET_SHA
    ct=read(G/'EYE_INPUT.json')['ciphertext']; eng=Native(); results=[]; calls=[]; allcert=[]; seals=[]
    for j in passed():
        if (datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()>=12900:
            write(R/'REQUEST_DRAFT_996.json',dict(submitted=False,reason='Stage4 latest-start cutoff',proposals=[k for k in passed() if k>=j],nominal_keys=M.DOMAIN,forecast_source='Full-domain pilot call timings; no request made.')); break
        boundary('stage4_before_'+M.IDS[j]); nullcalls=[]
        for i in range(4):
            seed=996900000+4*j+i; name=f'eye_null_{j:02d}_{i}'
            path=G/'outputs'/f'{name}.json'; assert not path.exists(), ('NO_REPEATED_CALL',name)
            null,prod=null904(ct,seed); assert null is not None, ('NULL_BUILD_FEASIBILITY_BLOCK',j,i,prod)
            ind=certificate(ct,null,prod['permutation']); assert ind['label']=='NULL_CERTIFIED'
            write(G/'inputs'/f'{name}.json',dict(ciphertext=null,proposal=j,ranges=[[0,M.DOMAIN]]))
            z=eng.run(j,null,[[0,M.DOMAIN]],path,seconds=1200)
            assert z['complete'], ('TIME_LIMIT',name)
            calls.append(dict(name=name,proposal=j,kind='eye_parent_null',keys=len(z['hits']),seed_count=sum(x['seed_count'] for x in z['rows']),seconds=z['seconds'],complete=z['complete'],input_sha256=sha(G/'inputs'/f'{name}.json'),output_sha256=sha(path)))
            nullcalls.append(calls[-1]); seals.append(dict(path=str(path.relative_to(ROOT)),sha256=sha(path)))
            allcert.append(dict(name=name,proposal=j,seed=seed,production=prod,independent=ind))
        write(R/f'EYE_NULL_SEAL_{j:02d}996.json',dict(rows=seals[-4:],before_actual_search=True,all_complete=True))
        write(R/'EYE_NULL_CERTIFICATES996.json',dict(rows=allcert))
        if any(c['keys'] for c in nullcalls):
            results.append(dict(proposal=j,id=M.IDS[j],label='LEGALITY_LOOSE',nulls=nullcalls,eye_calls=0)); continue
        marker=R/f'EYE_STARTED_{j:02d}996.json'; assert not marker.exists(), 'ONE_EYE_CALL_ONLY'
        write(marker,dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),proposal=j,domain=[0,M.DOMAIN],null_seal_sha256=sha(R/f'EYE_NULL_SEAL_{j:02d}996.json'),input_sha256=PACKET_SHA))
        name=f'eye_{j:02d}'; path=G/'outputs'/f'{name}.json'; assert not path.exists()
        z=eng.run(j,ct,[[0,M.DOMAIN]],path,seconds=1200); assert z['complete'], ('TIME_LIMIT',name)
        calls.append(dict(name=name,proposal=j,kind='eye',keys=len(z['hits']),seed_count=sum(x['seed_count'] for x in z['rows']),seconds=z['seconds'],complete=z['complete'],input_sha256=PACKET_SHA,output_sha256=sha(path)))
        seals.append(dict(path=str(path.relative_to(ROOT)),sha256=sha(path)))
        witnesses=[]
        for key in z['hits']:
            text=V.decode(j,key,ct); assert text is not None and V.encode(j,key,text)==ct
            rendered=[''.join(ALPH['A'+str(M.AA[j])][a] for a in row) for row in text]
            witnesses.append(dict(key=key,plaintext=rendered,independent_reencryption=True))
        result=dict(proposal=j,id=M.IDS[j],label='EYE_EMPTY' if not witnesses else 'EYE_LEGAL_REVIEW_REQUIRED',domain=[0,M.DOMAIN],nominal_keys=M.DOMAIN,keys=len(z['hits']),nulls=nullcalls,seconds=z['seconds'],eye_calls=1,complete=z['complete'],witnesses=witnesses)
        results.append(result)
        write(R/'EYE_RESULTS996.json',dict(rows=results,readable_text=False if not witnesses else None))
        write(R/'EYE_CALLS996.json',dict(calls=calls))
        write(R/'EYE_OUTPUT_SEAL996.json',dict(rows=seals,all_complete=True))
        clock('stage4_mechanism_checkpoint',id=M.IDS[j],label=result['label'],keys=result['keys'])
        if witnesses:
            write(R/'EYE_LEGAL_REVIEW996.json',dict(proposal=j,witnesses=witnesses,remaining_work_stopped=True))
            return
    if not (R/'REQUEST_DRAFT_996.json').exists(): write(R/'REQUEST_DRAFT_996.json',dict(submitted=False,requests=[],reason='Every gate-passing whole domain completed locally; no deferred search.'))
if __name__=='__main__': stage('stage4_'+sys.argv[1],{'frame':frame,'run':run}[sys.argv[1]])
