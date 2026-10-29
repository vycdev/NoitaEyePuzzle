"""Controlling pre-draw freeze and serial pilot/main run."""
from census import *

def freeze():
 clock('controlling freeze before')
 for n in ['PREFLIGHT249.json','BOUNDARY_TEST.json','EXTRA_PREFLIGHT.json','REPORT_REHEARSAL.json','SOURCE_REPLAY.json','TINY_CHECK.json','FIXTURE_CHECK.json','FINAL_PREFLIGHT.json']:
  assert read(n)['status']=='PASS',n
 io=[json.loads((GEN/x).read_text()) for x in ['source_saved_bases_v2.jsonl.io.json','fixture249_annotated.jsonl.io.json']]
 paths={Path(p).resolve() for z in io for k in ['reads','modules'] for p in z[k] if not str(p).startswith(str(GEN)+os.sep)}
 paths.update(OUT.glob('*.py'));paths.update(OUT.glob('*.cjs'))
 paths.update(ROOT/x for x in ['scripts/marathon8b_card_20261029.py','scripts/redteam_detector_20261029.py','scripts/card_redteam_20261029.py','results/marathon8b_20261029/FINGERPRINT_CARD_V2.json','results/marathon14_20261029/independent.py','results/lag_shape_redteam_20261029/counter.py'])
 paths.update(OUT/x for x in ['PREFLIGHT249.json','BOUNDARY_TEST.json','EXTRA_PREFLIGHT.json','REPORT_REHEARSAL.json','SOURCE_REPLAY.json','TINY_CHECK.json','FIXTURE_CHECK.json','FINAL_PREFLIGHT.json','PROXY_RAW.json','PLANNING_VARIANCE.json'])
 paths.update(ROOT/'results/marathon17_20261029'/x for x in ['CATALOG.json','theory.md','protocol.json','REPRODUCE.md','SAVED_PINS.json','encoders.cjs'])
 paths.update(Path(x['path']) for x in read('INPUT_PINS.json')['files'])
 paths={p.resolve() for p in paths};assert all(p.is_file() and '/scratch/' not in str(p) for p in paths)
 save('ALLOWLIST249.json',dict(paths=sorted(map(str,paths)),scope='Node runtime reads: observed complete saved source replay/annotation dependencies, nine historical books, study code and named pinned saved inputs; generated task directory additionally allowed.'))
 pins=[pin(p) for p in sorted(paths)];pilot=balanced(249000000,8);main=balanced(249100000,32)
 assert set(pilot).isdisjoint(main)
 selectors=[t for l in ['en','fi'] for t in [x for x in main if ('en' if x%9<3 else 'fi')==l][:4]]
 protocol=dict(allowlist_sha256=pin(OUT/'ALLOWLIST249.json')['sha256'],task='step249 BC4 LR4 descriptive physical census',namespace=249000000,historical_salts={'source':121000000,'base_key':109000000},source='121 TB3-S0: arm A plus BE3, m16 level3 cross .015673386',candidate_core='eight legal conditioned swaps per letter; shared by BC4 and LR4 within each trial',context='four semantic letters, sentinel alphabet size; BC4 U_core o V, LR4 physical alias; 238 finite PRF and draw order with namespace 249',control='joint permutation pi with same context semantics, shared seed per trial; assignment controls preserve copy structure',study='descriptive only; no binding test or arm selection',trial_lists={'pilot':pilot,'main':main},independent_full_structure_and_replay=selectors,workers=1,pools=1,cap_utc='2026-10-29T21:40:08Z',packet_identity=['trial','id','control'],inputs=pins,preflight=['PREFLIGHT249.json','BOUNDARY_TEST.json','EXTRA_PREFLIGHT.json','REPORT_REHEARSAL.json','SOURCE_REPLAY.json','TINY_CHECK.json','FIXTURE_CHECK.json','FINAL_PREFLIGHT.json'],summary_rule='n-1 paired variance; nearest rank endpoints; E8 undefined missing; literal .227 onset using integer counts; exact b/C6 fraction boundaries',no_outcome_replacement=True)
 save('PROTOCOL249.json',protocol);(OUT/'PROTOCOL249.sha256').write_text(pin(OUT/'PROTOCOL249.json')['sha256']+'\n');clock('controlling freeze checkpoint')
def verify():
 p=read('PROTOCOL249.json');assert pin(OUT/'PROTOCOL249.json')['sha256']==(OUT/'PROTOCOL249.sha256').read_text().strip()
 assert pin(OUT/'ALLOWLIST249.json')['sha256']==p['allowlist_sha256']
 for x in p['inputs']:assert pin(x['path'])==x,x['path']
 return p
def io_check(stage):
 allowed=set(read('ALLOWLIST249.json')['paths'])
 for fn in [f'{stage}_bases.jsonl.io.json',f'{stage}_annotated.jsonl.io.json']:
  x=json.loads((GEN/fn).read_text())
  assert all(p in allowed or p.startswith(str(GEN)+os.sep) for p in x['reads']+x['modules']),fn

def pilot():
 p=verify();start=time.monotonic();q,s=generate('pilot',p['trial_lists']['pilot']);io_check('pilot');elapsed=time.monotonic()-start
 remaining=CAP-clock('pilot forecast check');forecast=elapsed*6+900
 assert forecast<remaining,('forecast does not fit',forecast,remaining)
 save('PILOT249.json',dict(status='PASS',groups=8,EN=4,FI=4,packets=len(q),elapsed_seconds=elapsed,conservative_remaining_seconds_forecast=forecast,remaining_at_check=remaining,criterion='source, opening, key sharing, codec, no-double, measurement, writer/export all pass and forecast fits; floors and effects are outcomes only'))
 save('MAIN_FREEZE249.json',dict(status='FROZEN',protocol_sha256=pin(OUT/'PROTOCOL249.json')['sha256'],pilot_receipt_sha256=pin(OUT/'PILOT249.json')['sha256'],trial_ids=p['trial_lists']['main'],both_arms=True,source_and_settings_unchanged=True))
 clock('mechanical pilot and main freeze checkpoint')
def main():
 p=verify();m=read('MAIN_FREEZE249.json');assert m['protocol_sha256']==pin(OUT/'PROTOCOL249.json')['sha256'] and m['pilot_receipt_sha256']==pin(OUT/'PILOT249.json')['sha256'] and m['trial_ids']==p['trial_lists']['main'];q,s=generate('main',m['trial_ids']);io_check('main')
 files=[GEN/'main_trials.json',GEN/'main_bases.jsonl',GEN/'main_raw.jsonl',GEN/'main_annotated.jsonl',GEN/'main_packets.jsonl',GEN/'main_scores.jsonl',OUT/'MAIN_SUMMARY.json'];save('MAIN_SEAL249.json',dict(status='CLOSED',groups=32,packets=len(q),identities=len(identities(m['trial_ids'])),files=[pin(f) for f in files],protocol_sha256=pin(OUT/'PROTOCOL249.json')['sha256']))
 clock('main identities inputs packets scores summaries closed and sealed')
if __name__=='__main__':
 import sys
 {'freeze':freeze,'pilot':pilot,'main':main}[sys.argv[1]]()
