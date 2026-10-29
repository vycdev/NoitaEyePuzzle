from common import *
import ast

def main():
    clock('closeout before syntax/preservation/manifest')
    checks=[]
    for p in sorted(OUT.glob('*.py')):ast.parse(p.read_text(),filename=str(p));checks.append(str(p.relative_to(ROOT)))
    for p in sorted(OUT.glob('*.cjs')):
        subprocess.run(['node','--check',str(p)],check=True,env=env(),stdout=subprocess.DEVNULL)
    subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(OUT/'prior.cjs')],check=True,env=env(),cwd=ROOT)
    for z in read('STUDY_SEAL.json')['pins']:assert pin(z['path'])==z
    for z in read('SCREEN_CLOSED_SEAL.json')['pins']:assert pin(z['path'])==z
    initial=read('THEORY_FREEZE_AMENDED.json')['original_code_pin'];assert pin(GEN/'theory_check_initial.cjs')['sha256']==initial['sha256']
    witnesses=[w for row in rows(GEN/'theory_diagnostics.jsonl') for w in row['run_witnesses']]
    save('RUN_WITNESSES.json',dict(status='PASS',witnesses=witnesses,all_long_spans=len(witnesses),equal_deck_spans=sum(w['deck_equal_throughout'] for w in witnesses),unequal_deck_spans=sum(not w['deck_equal_throughout'] for w in witnesses),scope='All aligned13-runs from direct candidate screen arms; supplied-key diagnostic, not inferred hidden state.'))
    cs=read('SCREEN.json')['cells'];candidates=[a for a in ARMS if a not in ['LF4','K0']]
    save('FRONTIER_LIMITS.json',dict(n=16,arms_with_at_least2runs=[a for a in candidates if cs[a]['run13']>=2],minimum_S2_among_at_least2run_arms=min(cs[a]['S2']['median'] for a in candidates if cs[a]['run13']>=2),maximum_run_packets_among_S2_at_most132=max(cs[a]['run13'] for a in candidates if cs[a]['S2']['median']<=132),all_original_doubles=sum(cs[a]['doubles'] for a in ARMS),all_null_run_packets=sum(cs[a+'_NULL']['run13'] for a in ARMS),all_masks=sum(c['mask'] for c in cs.values()),floor_minimum_over_candidates=min(min(cs[a]['six_floors'].values()) for a in candidates),strict_frontier_universal_proof=False))
    files=[pin(p) for p in sorted(GEN.rglob('*')) if p.is_file()]
    save('GENERATED_MANIFEST.json',dict(files=files,total_bytes=sum(p['bytes'] for p in files),generated_only=True,regeneration='REPRODUCE.md',no_generated_outputs_staged=True))
    save('CHECKS_PRE_STAGE.json',dict(status='PASS',python_AST=checks,node_syntax_files=len(list(OUT.glob('*.cjs'))),public_source_prior_exact_replay=True,production_frozen_pins_unchanged=True,closed_screen_pins_unchanged=True,initial_failed_driver_preserved=True,no_pilot_or_main_generated=not any('pilot' in p.name or 'main' in p.name for p in GEN.iterdir())))
    clock('closeout verification checkpoint')

def rows(p):return [json.loads(s) for s in Path(p).open() if s.strip()]

if __name__=='__main__':main()
