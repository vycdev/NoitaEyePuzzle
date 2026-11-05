"""Independent compact-count recount, receipts and side-lane handoff."""
from lf1046_io import *
from scipy.stats import binomtest

def recount():
 clock('closeout_recount_before');protocol=read(R/'CENSUS_PROTOCOL1046.json');rows=[];checks=[];anatomy=[];packets=words=raw=0
 for a in [27,30]:
  census=read(R/f'CENSUS_A{a}1046.json');assert census['status']=='COMPLETE'
  check=read(R/f'RECHECK_A{a}1046.json');assert check['status']=='PASS';checks+=check['frames'];anatomy+=read(R/f'ANATOMY_A{a}1046.json')['rows']
  for row in census['frames']:
   fr=row['frame'];h,mode=parameters(fr);e=[json.loads(s)for s in(R/f'COUNTS_A{a}_{fr}_EYE1046.jsonl').read_text().splitlines()];n=[json.loads(s)for s in(R/f'COUNTS_A{a}_{fr}_NULL1046.jsonl').read_text().splitlines()]
   assert len(e)==row['entries']and len(n)==4*len(e)
   eyes=[bool(z[1])for z in e];nulls=[[bool(n[4*j+i][2])for j in range(len(e))]for i in range(4)]
   E=sum(x and not y for x,y in zip(eyes,nulls[0]));N=sum(y and not x for x,y in zip(eyes,nulls[0]));p=float(binomtest(E,E+N,.5,alternative='greater').pvalue)if E+N else 1.
   assert sum(eyes)==row['Eye']and list(map(sum,nulls))==row['nulls']and E==row['eye_only']and N==row['null_only']and p==row['p']
   assert not row['SIGNAL']and not row['Eye'],'Stage4admission requires completing the fresh owner gate; do not close here.'
   expected_words=a*a if not mode else a*(2*a-1)*(a if h==2 else 1)
   expected_raw=a*a if not mode else a**(2+h)
   for kind in ['eye','null']:
    full=read(G/f'census_A{a}_{fr}_{kind}_full.json')
    for o in full:
     assert o['status']=='ROOT_CENSUS'and o['words']==expected_words and o['base_roots']==a*a and o['represented_roots']==expected_raw
     assert o['language_evaluations']==o['naming_branches']==o['key_outputs']==0
     def weight(id):
      if not mode:return 1
      rootcls=id//(a if h==2 else 1);root,cls=divmod(rootcls,2);x=root//a
      return a if x==0 else 1 if cls==0 else a-1
     assert sum(d[3]for d in o['death_histogram'])+sum(weight(id)for id in o['survivor_ids'])==expected_raw
     packets+=1;words+=o['words'];raw+=o['represented_roots']
   rows.append(dict(A=a,frame=fr,entries=len(e),Eye=sum(eyes),nulls=list(map(sum,nulls)),p=p,threshold=row['threshold'],SIGNAL=False,status='COMPLETE',expected_reduced_roots_per_entry=expected_words,raw_roots_per_entry=expected_raw))
 write(R/'RECOUNT1046.json',dict(status='PASS',rows=rows,complete_count_packets=packets,reduced_root_decisions=words,represented_raw_root_decisions=raw,unresolved=0,readable_text=False,language_calls=0,naming_branches=0,key_outputs=0))
 write(R/'RECHECK1046.json',dict(status='PASS',frames=checks,total_entry_rechecks=sum(c['comparisons']for c in checks),dead_Eye=sum(c['dead_eye']for c in checks),dead_null0=sum(c['dead_null0']for c in checks),survivors_rechecked=sum(c['all_survivors']for c in checks)))
 write(R/'ANATOMY1046.json',dict(status='COMPLETE',rows=anatomy,scope='Frozen suffix-first canonical order; framed zero-based positions; paired exact keyword-root comparisons to original offset0. Not chronological prefix-first first-death claims.'))
 write(R/'STAGE4_ADMISSION1046.json',dict(status='NOT_ADMITTED',reason='All8alphabet/framing tests have0Eye survivors andp=1; none reaches the frozenSIGNALthreshold. No owner-gate plants,8negative gate packets or survivor-onlyEye naming run generated.',owner_gate='>=98percent plus certified ciphertext equivalence and exact all-message physical re-encryption,>=3/4fresh plants; unchanged.',reserved_gate_books=[b['book']for b in read(R/'RESERVATIONS1046.json')['books']],gate_plants=0,negative_gate_packets=0,Eye_decode_runs=0,readability_judge='None adopted; no language/naming outputs produced.'))
 clock('closeout_recount_complete',packets=packets,reduced_root_decisions=words,represented_raw_root_decisions=raw,rechecks=sum(c['comparisons']for c in checks))
 return rows,checks,anatomy

def finish(reuse=False):
 if reuse:
  saved=read(R/'RECOUNT1046.json');assert saved['status']=='PASS' and not saved['unresolved']
  rows=saved['rows'];checks=read(R/'RECHECK1046.json')['frames'];anatomy=read(R/'ANATOMY1046.json')['rows']
  clock('closeout_resume_after_pending_directory_repair')
 else:rows,checks,anatomy=recount()
 from lf1046_report import report
 report()
 pending=[
  'The old opening menus stay empty after removing or enciphering a common one- or two-symbol leader. Both alphabets match all four null controls with p = 1, so no readable text or recovery gate is admitted.',
  '', '| Tier | ID | Hypothesis | Test | Result | Numerical evidence | Report |',
  '|---|---|---|---|---|---|---|']
 for r in rows:
  ar=next(z for z in anatomy if z['A']==r['A'] and z['frame']==r['frame'] and z['kind']=='Eye')
  pending.append(f"| 1 | step1046_A{r['A']}_{r['frame']} | The transported frozen crib is legal after a common {r['frame'][-1]}-symbol leader. | 12 complete tiny sets per framing; four-parent power pilot; nulls first; independent 50+50 rechecks. | NOTHING / LEGALITY_EMPTY; no SIGNAL or recovery credit. | Eye 0/{r['entries']}; null 0/0/0/0; p=1; {ar['verdict']}; no caps. | [Leader report](../LEADER_FRAME_20261105.md) |")
 (ROOT/'notes/pending').mkdir(parents=True,exist_ok=True)
 (ROOT/'notes/pending/step1046_IDEAS_ROWS.md').write_text('\n'.join(pending)+'\n')
 calls=[json.loads(line)for line in (G/'CALLS1046.jsonl').read_text().splitlines()]
 elapsed=(dt.datetime.now(dt.timezone.utc)-START).total_seconds()
 write(R/'ACCOUNTING1046.json',dict(start_utc=START.isoformat(),end_utc=dt.datetime.now(dt.timezone.utc).isoformat(),conservative_awake_machine_seconds=elapsed,recorded_numerical_child_cpu_seconds=sum(c['cpu_seconds']for c in calls),numerical_call_wall_seconds=sum(c['wall_seconds']for c in calls),max_numerical_workers=1,threads_per_library=1,budget_machine_minutes=220,closeout_reserve_minutes=20,hard_awake_minutes=240,accounting='All elapsed time is charged; source preparation, compilation, Git waits and metadata checks are included in the conservative elapsed charge. Numerical calls are sequential, so their child CPU subtotal is descriptive, not a replacement charge.',helpers='Every own numerical child is synchronous and has exited. No unrelated process inspection or intervention.'))
 manifest=[pin(p)for p in sorted(G.rglob('*'))if p.is_file()and not any(s in p.parts for s in ['tmp','cache'])]
 write(R/'GENERATED_MANIFEST1046.json',dict(status='COMPLETE',files=manifest,total_bytes=sum(p['bytes']for p in manifest),regeneration='See notes/LEADER_FRAME_20261105.md and scripts/lf1046_*. Exact inputs, seeds and per-call input/output hashes are retained.',scope='Task-owned ignored output artifacts only; no new scientific payload analysis, private fixture or protected job scan.'))
 clock('closeout_complete',awake_minutes=(dt.datetime.now(dt.timezone.utc)-START).total_seconds()/60)
 checkpoint('complete both leader-frame arms, rechecks and no-admission closeout')
if __name__=='__main__':finish('--resume-closeout' in sys.argv)
