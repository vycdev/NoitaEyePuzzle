"""Stop receipts and delivery audit only: never imports/recomputes Eye statistics."""
from common import *
import subprocess

NEXT='Calibrate an opening-consistent return-removal statistic on saved UR and finite-m packets, matching controls to the positions actually removed.'

def receipts():
    clock('Closeout before STOP receipts');verify_freeze()
    rows=[json.loads(x) for x in read(GEN/'pilot_scores.jsonl').splitlines()]
    missing=[]
    for r in rows:
        if r['cohort']!='m8' or r['values']['status']=='OK':continue
        v=r['values'];short=[dict(message=i,R=n,N=v['N_sizes'][i],R_retained=v['R_retained'][i],R_in_shared_opening=v['R_in_shared_opening'][i]) for i,n in enumerate(v['R_sizes']) if n>v['N_sizes'][i]]
        missing.append(dict(trial=r['trial'],shortages=short))
    save('PILOT_MISSING.json',dict(status='EXACT_CONTROL_MASK_DOES_NOT_EXIST',cases=missing,scope='Audit existing pilot scores only.No replacement,subsampling,alternative masks or complete-case significance tests.'))
    save('FAILURE.json',dict(status='EYE_IDENTITY_STOP',utc='2026-10-29T13:24:07.802677+00:00',observed_b=110.90410958904113,required_b=110.9041095890411,observed_C6=32.509132420091284,required_C6=32.50913242009133,cause='Algebraically equivalent 83*sumSquares/N-N differs from unchanged card numerator (83*sumSquares-N*N)/N by floating-point rounding.',masked_statistics_computed=False,Eye_rho=None,Eye_rho_b=None,Eye_control_spread=None,Eye_masked_C6=None,raw_reads=1,raw_input_cached=True,requested_hazard_evaluation='position_classes and hazard were evaluated before the baseline assertion;results were unsealed and lost with the failed process.No second evaluation or release.',correction_executed=False,reason_not_resumed='Synthetic pilot subsequently reached its independent binding TOO WEAK stop.No cached or raw Eye recomputation after failure.',future_arithmetic_fix='Use (83*integerSumSquares-integerN*integerN)/integerN,as existing card-v2 flat(). Original frozen source and commitment preserved.'))
    save('STAGE_STATUS.json',dict(reading='TOO WEAK',Stage0='512 saved identity checks PASS;sole raw Eye attempt fails exact-b float assertion before masked calculations;no complete Eye output.',Stage1='STOP:3/64m8 have insufficient N,so both required64packet MW tests unavailable;no64case significance claim.',Stage2='NOT_RUN under binding stop;no cohort ranks,RETURN-CARRIED/OFF-RETURN/MIXED or FLAT classification.',Stage3='NOT_RUN numeric constraint table under binding stop;report includes conditional theory only,no inferred Eye fork count or fresh plant comparison.',readable_Eye_text=False,unknown_key_recovery=False,gate_credit=0,new_encoders=0,new_full_plants=0,derived_controls=64,workers=1,helpers_remaining=0))
    # Check the derived intervention without rescoring it or evaluating new hypotheses.
    derived=[json.loads(x)for x in read(GEN/'derived_control_packets.jsonl').splitlines()]
    checks=[]
    for r in derived:
        assert len(r['S'])==9
        assert all(0<=a<83 for s in r['S']for a in s)
        assert all(set(a).isdisjoint(b) for a,b in zip(r['original_classes']['R'],r['original_classes']['N']))
        checks.append(r['trial'])
    assert len(derived)==64
    save('VALIDATION.json',dict(saved_oracles=obj(OUT/'SAVED_ORACLES.json'),derived_schema_packets=len(checks),derived_range_and_disjoint_classes=True,freeze_unchanged=True,scope='Verification only after binding stop;no Eye re-read/recompute,no new scores,no masked-rank rescue.'))
    clock('Closeout STOP receipts checkpoint')

def fold():
    clock('Housekeeping before pending integration')
    files=sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md'));chunks=[];audit=[]
    for p in files:
        b=read(p);chunks.append(b.decode().rstrip());audit.append(dict(path=str(p.relative_to(ROOT)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest()))
    ledger=read(ROOT/'notes/IDEAS.md').decode()
    if chunks:
        ledger+='\n\n## Integrated lane handoffs at step108 delivery\n\n'+'\n\n'.join(chunks)+'\n'
        (ROOT/'notes/IDEAS.md').write_text(ledger)
        for p in files:p.unlink()
    prior=obj(OUT/'HOUSEKEEPING.json') if (OUT/'HOUSEKEEPING.json').exists() else {}
    allrows=prior.get('folded',[])+audit
    save('HOUSEKEEPING.json',dict(folded=allrows,step104105_present=[r for r in allrows if any(x in r['path'] for x in ['step104_','step105_'])],pending_at_check=[p.name for p in files],daily_summary_sentences=5,AGENTS_completed_sections_added=0,foreign_research_directories_read=False))
    clock('Housekeeping pending checkpoint')

def manifests():
    clock('Closeout before manifest')
    rows=[json.loads(x)for x in (GEN/'reads.jsonl').read_text().splitlines()]
    rows=list({(r['path'],r['sha256']):r for r in rows}.values())
    save('PROVENANCE.json',dict(scope='Audited executable data/code reads.Preflight named notes and source inspection separately listed;no broad research/results/scratch traversal.',files=rows,preflight=['AGENTS.md','notes/B_DECOMPOSITION_20261029.md','notes/RETURN_ONSET_20261029.md','notes/MARATHON11_20261029.md','notes/C6_CAUSE_20261029.md','notes/DISPLACED_TEXT_C6_20261029.md','notes/IDEAS.md','results/marathon11_20261029/run.py','results/marathon11_20261029/audit.py','results/marathon11_20261029/deliver.py','results/return_onset_20261029/onset.py','results/return_onset_20261029/common.py','results/return_onset_20261029/load_eye.py','results/return_onset_20261029/stage0.py','results/return_onset_20261029/compare.py','results/return_onset_20261029/validate.py','scripts/card_redteam_20261029.py','scripts/s2_full_rejection_20261029.cjs','scripts/mixing_dial_flatness_20261029.cjs','results/finite_m_card_s2_20261029/worker.cjs','results/return_onset_20261029/worker.cjs'],scope_note='One missing-path key-factory search tried a nonexistent lane2/scripts/finite_m_card_s2_20261029.cjs;zero content read;all actual other-clone data content reads stayed in named allowed result paths.104/105 result directories never read or written.'))
    items=[]
    for p in sorted(GEN.rglob('*')):
        if p.is_file():
            b=p.read_bytes();items.append(dict(path=str(p.relative_to(OUT)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest()))
    save('GENERATED_MANIFEST.json',dict(files=items,regeneration='See REPRODUCE.md;no retry of Eye stage under this protocol.'))
    clock('Closeout manifest checkpoint')

if __name__=='__main__':
    {'receipts':receipts,'fold':fold,'manifests':manifests}[sys.argv[1]]()
