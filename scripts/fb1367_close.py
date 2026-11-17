"""Closeout only: summarize the failed1367 regression, never launch a refill."""
import fb1367_run as core
from fb1367_run import *

def audit():
    common();globals().update({name:getattr(core,name) for name in ('decrypt','certificate','asout','physical','legal','assess')});clock('stage0_stop_audit')
    p=read(OLD/'inputs/fi0.json');wrong=read(ROOT/'results/blankmax_1365_20261117/fi0_k27_0_WRONG_KEY.json')['key']
    text=decrypt(p['ciphertext'],wrong,29,27);assert certificate(p,wrong,text)
    family=read(G/'outputs/FAMILY.json');w=asout(family['certified_best']);assert w['plaintext']==text
    assert family['status']=='ALL' and family['prefix_completions']==family['certified_completions']==family['distinct_texts']==1
    assert physical(w['plaintext'],w['key'],29)==p['ciphertext'] and legal(w['key'],29,27)
    rule=assess(p,w,-2.46);assert abs(rule['suffix_mean']-(-2.730924))<.0000005 and not rule['accepted']
    frozen=ROOT/'results/portfolio_1360_20261117/FREEZE.json';assert pin(frozen)['sha256']=='4f4cc24f9833e34b7b02fb7bf4e2b0a7630eba97527bc2c3a692922fba01da56'
    assert pin(ROOT/'scripts/pf1360_common.py')['sha256']=='3748b17b41087c583fafd0b736f28ca59320ddf4ed95f56026848dfaa5af6294'
    assert pin(G/'unchanged/refill')['sha256']==pin(OLD/'refill')['sha256']=='11babad34fa3b06a5c864fb68d69b97616badeb5a99be44a47f5cbd11bcb697a'
    counts=read(ROOT/'results/blankmax_1365_20261117/UNUSED_ROW_FAMILY.json')['legal_rows_per_unused_letter']
    assert counts=={'2':756,'23':756,'25':756}
    # Earlier timed family_check independently re-enumerated all three legal
    # catalogues and checked first/last replacements before failing check(c).
    # Preserve that failure; no further search or regrading is authorized.
    fi=read(G/'outputs/FI0_CHECK.json');verified=read(G/'outputs/FI0_CHECK_VERIFIED.json')
    assert verified['distinct_texts']==fi['distinct_texts']==fi['certified_completions']==fi['prefix_completions']==24574
    assert verified['accepted_texts']==0 and verified['best_correct']==984 and verified['true_text_rank'] is None
    count=0;distribution=collections.Counter();fullmatches=0;best_rank=None;best_correct=-1;rows=[]
    rows_file=Path(verified['rows_path'])
    with rows_file.open() as f:
        for line in f:
            r=json.loads(line);count+=1;distribution[r['correct']]+=1
            if r['correct']>best_correct:best_correct=r['correct'];best_rank=r['rank']
            assert r['rank']==count and r['accept_rule']['legal'] and r['accept_rule']['certified'] and r['accept_rule']['exact_reencrypt'] and not r['accept_rule']['accepted']
            rows.append([0,r['rank'],r['correct'],r['accept_rule']['suffix_mean'],0])
    with (G/'outputs/FI0_CHECK.json.texts.jsonl').open() as f:
        for line in f:
            r=json.loads(line)
            if r['witness']['plaintext']==text:fullmatches+=1
    assert count==24574 and fullmatches==0
    # Compact exact per-text records fit the prospective1MiB artifact limit.
    # Full text, key, timing, fingerprints and expanded verdicts remain in bulk.
    rows.extend([[1,1,984,rule['suffix_mean'],0],[2,1,None,None,2],[3,1,None,None,2],[4,1,None,None,2]])
    runbytes=''.join(json.dumps(r,separators=(',',':'))+'\n' for r in rows).encode();assert len(runbytes)<1024**2
    oldruns=R/'RUNS.jsonl'
    if oldruns.exists():shutil.copyfile(oldruns,G/'RUNS_OBSERVER_INDEX_BEFORE_COMPACTION.jsonl')
    oldruns.write_bytes(runbytes)
    write(R/'RUNS_SCHEMA.json',dict(columns=['call_id','distinct_text_rank','characters_correct','suffix_mean','verdict'],verdicts={'0':'frozen1360 reject','1':'frozen1360 accept','2':'not applicable to3-letter toy'},calls={'0':dict(tag='FI0_CHECK',plant='fi0',enumerator='new',total=1027,cap=120,bulk=str(G/'outputs/FI0_CHECK.json.texts.jsonl'),expanded_rows=pin(rows_file)),'1':dict(tag='FAMILY',plant='fi0',enumerator='new',total=1027,cap=120,scope='Only unused c/x/z rows blank; all other rows and names saved1365 witness'),'2':dict(tag='TOY_NEW',enumerator='new',total=12),'3':dict(tag='TOY_LOGGED',enumerator='unchanged DFS observational logging',total=12),'4':dict(tag='TOY_ORIGINAL',enumerator='byte-identical unchanged binary',total=12)},lines=len(rows),bytes=len(runbytes),accuracy='characters_correct / call total; null for toy because its set equality is the test',all_full_size_records='Legal all-nine physical certificate, exact re-encryption, two legal ciphertext-equivalence witnesses. No accepted candidate.',bulk_rank='Native .texts.jsonl row rank locates the complete key/text witness; expanded rows contain timing and fingerprints.'))
    write(R/'FAMILY_CHECK.json',dict(status='PASS_FOR_B_AND_D_FAIL_FOR_C',b=dict(status='PASS',unused_rows=[2,23,25],legal_rows_per_row=756,cartesian_keys=756**3,representatives=1,nine_messages_reencrypt=True,native_seconds=family['elapsed_seconds']),c=dict(status='FAIL',fullblank_cap=120,reference_text_seen=False,distinct_other_texts=24574,reason='The changed suffix query order did not reach the saved1365 wrong text before this replay cap. This is a finite regression failure, not an impossibility or exclusion.'),d=dict(status='PASS',freeze_sha256=pin(frozen)['sha256'],accept_rule=rule)))
    clock_seconds=clock('checkpoint_STAGE0_STOP')
    write(R/'STAGE0.json',dict(status='STOP',utc=utc(),awake_seconds=clock_seconds,checks={'a':'PASS: exact toy physical-text sets,1new versus23original complete keys','b':'PASS:432081216same-text unused-row family to1legal representative','c':'FAIL:120s fullblankfi0 omitted saved1365 text','d':f"PASS:unchanged1360 rule reproduces {rule['suffix_mean']:.15f} and rejects"},stop_rule='User: Any check fails: STOP and report.',next_stages='Not run; required correctness regression forbids launchingStage1',toy=read(R/'TOY_CHECK.json'),fullblank=verified))
    write(R/'STAGE1.json',dict(status='NOT_RUN',reason='RequiredStage0(c)regression failed; user STOP rule forbids all decisive1200s calls.',cases=[dict(tag=t,seconds=0) for t in ('EN0_NEW','FI0_NEW','EN0_CONTROL')],requested_cap_each=1200,cap_shortening=False))
    for stage in ('STAGE2','STAGE3'):write(R/(stage+'.json'),dict(status='NOT_RUN',reason='Stage0STOP',fresh_handoff_written=False))
    write(R/'FINAL.json',dict(status='STOP_STAGE0_C',english_decode_from_nothing='NOT_TESTED',fullblank_fi0=dict(distinct_texts=24574,cap_seconds=120,correct_min=min(distribution),correct_max=max(distribution),accuracy_max=984/1027,accuracy_counts=dict(sorted(distribution.items())),best_accuracy_first_rank=best_rank,suffix_mean_min=verified['suffix_mean_min'],suffix_mean_max=verified['suffix_mean_max'],accepted=0,readable_by_frozen_check=0,accepted_wrong=0,exhausted=False,true_text_rank=None,reference_wrong_text_found=False,keys_per_second=24574/fi['elapsed_seconds'],texts_per_second=24574/fi['elapsed_seconds'],partial_text_revisits=fi['partial_text_revisits'],invalid_suffixes=fi['invalid_suffixes'],trace_queries=fi['trace_queries'],nodes=fi['nodes'],failures=fi['failures'],first_certificate_seconds=fi['first_certificate_seconds'],root_seconds=fi['root_seconds'],peak_rss_bytes=fi['peak_rss_bytes']),new_versus_unchanged='Toy only:1versus23complete keys, same1physical text. Full-size unchanged control not run.',tracked_number='UNCHANGED449/1027known; no new bilingual,fresh,83-card or Eye credit',fresh_handoff_written=False,actual_eye_access=False,closeout_awake_seconds=clock_seconds))
    pins=read(R/'PINS.json');pins['final_driver']=pin(ROOT/'scripts/fb1367_run.py');pins['closeout_source']=pin(Path(__file__));pins['tested_enumerator']=pin(G/'refill');pins['batch_verification']=verified['verification'];pins['batch_unchanged_assess_samples']=8;write(R/'PINS.json',pins)
    print(json.dumps(read(R/'FINAL.json')),flush=True)

def manifest():
    clock('closeout_manifest')
    children=[json.loads(line) for line in (R/'CHILDREN.jsonl').read_text().splitlines()]
    launch=collections.Counter(r['pid'] for r in children if r['event']=='launch');reap=collections.Counter(r['pid'] for r in children if r['event']=='reap');assert launch==reap
    pins=[]
    for p in sorted(G.rglob('*')):
        if p.is_file():pins.append(pin(p))
    write(R/'BULK_MANIFEST.json',dict(files=pins,regeneration=[f'{PY} -B scripts/fb1367_run.py setup',f'{PY} -B scripts/fb1367_run.py stage0 # stops at required(c)regression',f'{PY} -B scripts/fb1367_close.py audit',f'{PY} -B scripts/fb1367_close.py manifest'],source_and_inputs='PINS.json; all native serialized inputs and child commands retained',no_fresh_run=True,all_children_reaped_at_manifest=True,children=len(launch)))

if __name__=='__main__':globals()[sys.argv[1]]()
