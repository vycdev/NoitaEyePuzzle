"""Delivery-only compact receipts and owned generated SHA-256/size manifest."""
import datetime,hashlib,json,time
from pathlib import Path
from core507 import ROOT,digest,dump
from run507 import check_freeze,check_seal,clock,START

def main():
    clock('delivery_before');check_freeze();seal=check_seal()
    assert json.loads((ROOT/'REBUILD.json').read_text())['status']=='PASS'
    assert json.loads((ROOT/'COMPARISON.json').read_text())['scientific']['matching_cases']==12
    assert json.loads((ROOT/'HISTORICAL_LINKAGE.json').read_text())['status']=='PASS'
    assert json.loads((ROOT/'generated/empty_rebuild/linkage/HISTORICAL_LINKAGE.json').read_text())['status']=='PASS'
    rows=[]
    for tag in range(463000000,463000012):
        cat=json.loads((ROOT/f'generated/census/case{tag}.catalogue.json').read_text());stats=cat['stats']
        assert stats['legal_keys']==sum(stats[k] for k in ['survivors','read_rejections','canonical_rejections','unused_rejections'])
        rows.append(dict(tag=tag,N=6 if tag<463000010 else 7,null=tag in (463000008,463000009),physical_classes=cat['physical_classes'],positive_classes=cat['positive_classes'],effective_keys=cat['physical_replay_keys'],maximizing_primary_centres=len(cat['primary_centres']),bases=stats['bases'],legal_action_tuples=stats['legal_keys'],all_mass_source_posterior_centres_match=True,all_physical_replays=True,empty_rebuild=True,catalogue_sha256=digest(ROOT/f'generated/census/case{tag}.catalogue.json')))
    total={name:sum(r[name] for r in rows) for name in ['physical_classes','positive_classes','effective_keys','maximizing_primary_centres','bases','legal_action_tuples']}
    summary=dict(verdict='COMPLETE_EXACT_REPLICATION',completed='12/12',rows=rows,totals=total,empty_physical_nulls=2,comparisons='12/12 complete physical sets/masses, positive sets/weights, Fraction posteriors, all primary centres and selected centre; original463/476 reference byte seals and saved476 solver/fibre objects match',empty_rebuild='12/12 identical key streams, catalogues, comparisons, original-receipt linkage and numerical prose',unknown_readable_text=False,eye_input_access=False,recovery_gate_credit=0,primary_domain='positive posterior classes; ambient fixture is a different decision problem',shared_components='Pinned synthetic factory and source_probability, with owned narrow import adapter; independent directed-path prior/named-key oracle and finite source latent checks',qualifications=['Before seal a native-input extraction accidentally displayed static463 HARNESS code; no results/answers. The independently authored loop does not use it. This is not a fully blind source inspection.','After seal the isolated historical reference loader required an owned stateless canon/split/solver270 import adapter. Frozen scientific files and comparator stayed unchanged.','An explicit py_compile precheck briefly created an owned __pycache__ outside generated; removed immediately. All retained temp/cache/bulk outputs are under owned ignored generated.'],research_start_utc='2026-10-30T05:24:08Z',independent_seal_utc=seal['utc'],delivery_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),elapsed_awake_seconds=time.time()-START,one_worker=True,numerical_threads=1)
    dump(ROOT/'SUMMARY.json',summary)
    files=[]
    for p in sorted((ROOT/'generated').rglob('*')):
        if p.is_file():files.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=digest(p)))
    dump(ROOT/'GENERATED_MANIFEST.json',dict(files=files,total_files=len(files),total_bytes=sum(x['bytes'] for x in files),scope='Only this task owned generated directory; includes pre-freeze development/fault artifacts, pinned source copies, native packets, catalogues, binaries, reference copies, empty reconstruction and logs.'))
    clock('delivery_receipts_checkpoint',True)
    print(json.dumps(dict(verdict=summary['verdict'],totals=total,generated_files=len(files),generated_bytes=sum(x['bytes'] for x in files),elapsed_awake_seconds=summary['elapsed_awake_seconds']),indent=2))
if __name__=='__main__':main()
