"""Post-freeze diagnostics and explicit unrun-stage receipts; no new scoring."""
from finnish_v4_929_common import *
def run():
    checkpoint('closeout_before');t=time.monotonic()
    cal=read(R/'CALIBRATION.json');recount=read(R/'RECOUNT.json')
    assert cal['label']=='READABILITY_FAILS' and recount['label']=='PASS'
    grid=read(G/'grid.json');closest=cal['closest']['rule']
    # These inspect already-frozen grid points only. No threshold is added.
    same=[z for z in grid if all(z['rule'][k]==closest[k] for k in ['mode','a','b','beta','q'])]
    strictest=min(grid,key=lambda z:(max(z['C_accepted'].values()),sum(z['C_accepted'].values()),max(z['lobo_rejected'].values())))
    from finnish_v4_929_model import reasons,order
    rows=[json.loads(x) for x in (G/'calibration_v4.jsonl').open()]
    nat={bid:[z['features'] for z in rows if z.get('book')==bid] for bid in POOL}
    def fold_rule(rule,bid):
        other=[k for k in POOL if k!=bid];q=rule['q'];m=rule['margin']
        return {**rule,'character_floor':min(sorted(f['character'] for f in nat[k])[int(q*255)] for k in other)-m,
                'word_ceiling':max(sorted(f['word_cost'] for f in nat[k])[int((1-q)*255)] for k in other)+100*m,
                'order_floor':min(sorted(order(f,rule) for f in nat[k])[int(q*255)] for k in other)-m}
    def terms(z):
        result={}
        for bid,fs in nat.items():
            folded=fold_rule(z['rule'],bid)
            result[str(bid)]=dict(collections.Counter(why for f in fs for why in reasons(f,folded)))
        return result
    write(R/'DIAGNOSTICS.json',dict(post_freeze=True,no_new_grid_or_scores=True,
          same_family_margin_tradeoff=[dict(**z,lobo_term_counts=terms(z)) for z in same],
          best_grid_ignoring_natural={**strictest,'lobo_term_counts':terms(strictest)},
          all_eligible_acceptance_vectors_identical=len({canon(z['C_accepted']) for z in grid if z['lobo_eligible']})==1,
          scope='Finite grid diagnostics only, not an unrestricted Finnish impossibility result.'))
    stop='NOT_RUN: frozen DESIGN_V4 C power pilot has zero reachable grid points; H is forbidden after this result.'
    write(R/'HELDOUT.json',dict(status='NOT_RUN',reason=stop,packets_scored=0,
          classes={k:dict(evaluated=0,accepted=None,rejected=None,limit=('natural rejected <=10/512' if k=='NATURAL' else 'Gibbs accepted 0/512' if k=='NONE' else 'report-only' if k=='MARKOV' else 'accepted <=1/512')) for k in KINDS},
          natural_per_book={str(b):dict(evaluated=0,rejected=None,planned=128) for b in HBOOKS},
          seeds='929800000+10000*class_index+i',H_sources_downloaded_but_unscored=True))
    write(R/'VALIDATION.json',dict(status='NOT_RUN',reason=stop,evaluated=0,retained=None,planned=64,required_retained=63,
          source_books=[10492,13173],seed='904300000+i',physical_witness_checks=0))
    write(R/'STAGE_STATUS.json',dict(label='READABILITY_FAILS',stage0='PASS',stage1='READABILITY_FAILS',
          stage2='NOT_RUN_BY_FROZEN_STOP_RULE',stage3='PASS: 5120 C features/decisions and1134 grid counts',
          stage4='NOT_RUN_BY_FROZEN_STOP_RULE',pilot=None,resume=None,two_worker_hours=None,request_draft_written=False,
          no_external_blocker=True,synthetic_only=True,unknown_key_recovery_credit=0,readable_recovery=False))
    pins=read(R/'PINS.json')['files'];failures=[]
    for p,h in pins.items():
        path=Path(p) if Path(p).is_absolute() else ROOT/p
        if sha(path)!=h:failures.append(p)
    for p,h in read(R/'FEATURE_FREEZE.json')['files'].items():
        if sha(ROOT/p)!=h:failures.append(p)
    assert not failures
    write(R/'PRESERVATION.json',dict(passed=True,pins_checked=len(pins)+len(read(R/'FEATURE_FREEZE.json')['files']),changed=[],AGENTS_unchanged=True,
          step927_step928_and_active_job_untouched=True,private_or_Eye_reads=0))
    charge('post_freeze_diagnostics_and_preservation',time.monotonic()-t)
    checkpoint('stage2_and_stage4_not_run',reason='C reachability stop; no H/P scoring or gate construction permitted')
    checkpoint('research_complete',label='READABILITY_FAILS')
    manifest=[]
    for p in sorted(G.rglob('*')):
        if p.is_file():manifest.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p)))
    write(R/'GENERATED_MANIFEST.json',dict(files=manifest,regeneration_commands=[
          '/Users/vycdev/eyeloop/venv/bin/python scripts/finnish_v4_929_setup.py',
          '/Users/vycdev/eyeloop/venv/bin/python scripts/finnish_v4_929_books.py',
          '/Users/vycdev/eyeloop/venv/bin/python scripts/finnish_v4_929_calibrate.py',
          '/Users/vycdev/eyeloop/venv/bin/python scripts/finnish_v4_929_recount.py',
          '/Users/vycdev/eyeloop/venv/bin/python scripts/finnish_v4_929_close.py'],
          dependencies='Python3.12, numpy; public books/serialized C inputs in read-only lane2 paths pinned by PINS.json. Historical C seeds925100000+10000*book_index+i and925300000+10000*class_index+i. Source algorithms are task-local copies of925/918/917.',
          historical_clock_note='Clocks retain the original owner-directed window; later archival replay must explicitly reset the common START in memory and use a separate output checkout. Never overwrite historical receipts.'))
if __name__=='__main__':run()
