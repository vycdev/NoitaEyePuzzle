"""Post-seal accounting only: no solver, plaintext ranking, or new inputs."""
from fs1124_common import *
import statistics

def describe(v):
 v=[x for x in v if x is not None]
 return dict(n=len(v),minimum=min(v),median=statistics.median(v),maximum=max(v),total=sum(v)) if v else None

def main():
 pushed(R/'PILOT_OUTPUT_SEAL1124.json');calls=read(R/'PILOT_OUTPUT_SEAL1124.json')['calls'];rows=[]
 for c in calls:
  o=read(ROOT/c['result']['path']);label=Path(c['result']['path']).name.removesuffix('.result.json');pp=G/f'outputs/{label}.progress.json';progress=read(pp) if pp.exists() else {};build=o.get('build_seconds',progress.get('build_seconds'));total=o.get('outer_seconds',o.get('seconds'));search=progress.get('search_seconds',max(0,total-build) if build is not None else None)
  rows.append(dict(model=c['model'],rung=c['rung'],i=c['i'],kind=c['kind'],status=o['status'],keys=o.get('accepted_keys',0),build_seconds=build,search_or_remaining_seconds=search,total_seconds=total,hard_killed=o.get('hard_killed',False),last_phase=progress.get('phase'),reason=o.get('reason'),CP_status=o.get('cp_status'),constraints=progress.get('constraints'),variables=progress.get('variables')))
 groups=[]
 for rung in ['R1','R2','R3','R4']:
  rr=[r for r in rows if r['rung']==rung];groups.append(dict(rung=rung,calls=len(rr),statuses=dict(collections.Counter(r['status'] for r in rr)),hard_kills=sum(r['hard_killed'] for r in rr),keys_found=sum(r['keys'] for r in rr),build=describe([r['build_seconds'] for r in rr]),search_or_remaining=describe([r['search_or_remaining_seconds'] for r in rr]),total=describe([r['total_seconds'] for r in rr])))
 write(R/'ANATOMY1124.json',dict(status='COMPLETE',groups=groups,rows=rows,constraint_groups=dict(common='83glyph inverse coordinates plus reset and27distinct nonzero steps; inverse public-chart Element relations; each unique physical edge has a modular delta and Element membership in the same D.',R1='56ADD choices represented by one offset and27modular codebook equations. BroadR1 has no redundant fixed-pair support tables.',R2='One multiplier and offset;27modular affine equations; multipliercoprime83.4592legal ordered books.',R3='One joint70127x27allowed-codebook table; shared transition membership. Table expansion/presolve is inside the watchdog.',R4='27sorted distinct steps: a single representative per27!source-name orbit; no finite outer list. Source-name selection runs only after complete physical census.'),timing_rule='Build and search are taken from frozen per-call phase receipts. For killed searches, remaining wall time also includes import/controller overhead; no CPU-only attribution. Hard-killed builds have no completed build duration. Solver caps areUNKNOWN and no search/correctness claim is inferred from zero keys.'))
if __name__=='__main__':main()
