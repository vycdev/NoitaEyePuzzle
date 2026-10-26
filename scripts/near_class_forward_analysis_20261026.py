"""Analysis of this task's fresh synthetic packets and exact-path receipts only."""
import argparse
import json
import os
from pathlib import Path
import random
import subprocess
import sys

sys.dont_write_bytecode=True
import near_class_forward_solver_20261026 as f

def regeneration():
    f.functions();f.clock('Before independent input regeneration')
    protocol=f.read(f.OUT/'PROTOCOL.json');rng=random.Random(protocol['seed']);rows=[]
    for item in f.read(f.OUT/'INPUTS.json')['cases']:
        c=f.corpus(item['language']);pt=f.source(c,rng);k=f.key(rng,len(c['alphabet']));ct=f.physical(k,pt)
        ident=item['id'];truth=f.read(f.GEN/'evaluator'/f'{ident}.json')
        assert truth==dict(plaintext=pt,key=k,alphabet=c['alphabet'])
        ip=f.GEN/'solver'/f'{ident}.txt';it=iter(map(int,ip.read_text().split()));n=next(it);a=next(it);m=next(it)
        assert (n,a,m)==(83,len(c['alphabet']),9)
        for cp,pp in zip(ct,pt):
            assert (next(it),next(it))==(len(cp),len(pp))
            assert [next(it) for _ in cp]==cp
            assert [next(it) for _ in pp]==pp
        assert next(it,None) is None
        for mask in [0,1,2,3,7]:
            kp=f.GEN/'solver'/f'{ident}_{mask}.key';values=list(map(int,kp.read_text().split()));q=[0]*83
            for i,x in enumerate(k['S']):q[x]=i
            assert values[0]==mask
            assert values[1:84]==(q if mask&1 else list(range(83)))
            assert values[84:84+a]==(k['read'] if mask&2 else [0]*a)
            assert values[84+a:]==([x for pair in k['transpositions'] for x in pair] if mask&4 else [-1]*(2*a))
        used=set(x for p in pt for x in p)
        rows.append(dict(id=ident,language=item['language'],used_letters=len(used),alphabet=len(c['alphabet']),unused_letters=len(c['alphabet'])-len(used),active_swaps=sum(t[0]>=0 for t in k['transpositions']),characters=sum(map(len,pt)),truth=f.pin(f.GEN/'evaluator'/f'{ident}.json'),packet=f.pin(ip),status='PASS'))
    f.put(f.OUT/'INPUT_REGENERATION.json',dict(status='PASS',rows=rows,clock=f.clock('Independent input regeneration checkpoint')))

def summary():
    f.clock('Before final summary');rows=[]
    for spec in f.read(f.OUT/'PROTOCOL.json')['rungs']:
        v=f.read(f.OUT/f'LADDER_{spec["id"]}.json');rr=v['rows']
        rows.append(dict(rung=spec['id'],mode=spec['mode'],successes=v['successes'],cases=len(rr),awake_seconds=sum(r['awake_seconds'] for r in rr),min_seconds=min(r['awake_seconds'] for r in rr),max_seconds=max(r['awake_seconds'] for r in rr),nodes=sum(r['nodes'] for r in rr),leaf_keys=sum(r['leaf_keys'] for r in rr),unknown=sum(r['status']=='UNKNOWN' for r in rr),unsat=sum(r['status']=='UNSAT' for r in rr)))
    controls=f.read(f.OUT/'FINAL_CONTROLS.json');w=f.read(f.OUT/'WITNESSES.json')['rows'];diagnosis=f.read(f.OUT/'DIAGNOSIS.json')
    f.put(f.OUT/'SUMMARY.json',dict(rungs=rows,controls=dict(final_finite_rows=sum(isinstance(r['case'],int) for r in controls['rows']),unused_completion_rows=sum(str(r['case']).startswith('unused_') for r in controls['rows']),distinct_full_size_witnesses=10,full_witness_min_seconds=min(r['awake_seconds'] for r in w),full_witness_max_seconds=max(r['awake_seconds'] for r in w)),partial_cribs='Not reached: rung d is not reliable.' if rows[-1]['successes']<8 else 'Requires separately implemented and validated latent continuation.',gate_draft='Not prepared: reliable known-plaintext recovery prerequisite fails.' if rows[-1]['successes']<8 else 'Prerequisite reached; draft required.',gate_credit=0,eye_reads=0,diagnosis_checkpoint=diagnosis['clock'],clock=f.clock('Research completion checkpoint')))
    print(json.dumps(rows,indent=2))

def preservation():
    pins=f.read(f.OUT/'SCOPE.json')['historical_pins']
    for p in pins:assert f.pin(f.ROOT/p['path'])==p,p['path']
    protocol=f.read(f.OUT/'PROTOCOL.json')
    for name in ['source','binary','controller']:assert f.pin(f.ROOT/protocol[name]['path'])==protocol[name],name
    f.put(f.OUT/'PRESERVATION.json',dict(status='PASS',historical_pins=len(pins),frozen_source_binary_controller='unchanged',clock=f.clock('Preservation checkpoint')))

def manifest():
    # Discovery is restricted to the generated directory exclusively owned by
    # this task. Historical answer storage and other result trees are excluded.
    rows=[f.pin(p) for p in sorted(f.GEN.rglob('*')) if p.is_file()]
    f.put(f.OUT/'GENERATED_MANIFEST.json',dict(files=rows,bytes=sum(p['bytes'] for p in rows),clock=f.clock('Generated manifest checkpoint')))

def publish_docs():
    v=f.read(f.OUT/'SUMMARY.json');assert all(r['successes']==0 and r['unknown']==8 for r in v['rungs']), 'Reassess narrative if a recovery succeeds'
    next_task='Test identity-versus-swap activity branching in the existing propagator on fresh synthetic cases with S and read sites supplied.'
    primary=[r for r in v['rungs'] if r['rung']!='a_lazy'];lazy=next(r for r in v['rungs'] if r['rung']=='a_lazy')
    table='| Rung / supplied knowledge | Exact search | Legal keys / exact plaintexts | Awake seconds per case | Total seconds | Nodes |\n| --- | --- | --- | --- | ---: | ---: |\n'
    names={'a':'(a) S and reads','b':'(b) S only','c':'(c) reads only','d':'(d) nothing'}
    for r in primary:
        table+=f'| {names[r["rung"]]} | {r["mode"]} | 0/8 / 0/8 | {r["min_seconds"]:.3f}–{r["max_seconds"]:.3f} | {r["awake_seconds"]:.3f} | {r["nodes"]:,} |\n'
    result=(table+f'\nThe paired lazy S/read alternative also recovers **0/8**, all UNKNOWN at '
            f'**{lazy["min_seconds"]:.3f}–{lazy["max_seconds"]:.3f}s** per case '
            f'(**{lazy["awake_seconds"]:.3f}s**, **{lazy["nodes"]:,} nodes**). '
            'Every primary and paired run times out before a complete-key leaf; none is UNSAT. '
            'There is no planted-key equality requirement, so equivalent-key ambiguity does not turn a successful witness into a failure. '
            'Six of the eight cases use every letter; two leave one letter unused.\n\n'
            'The rungs are paired across the same eight fresh draws. Eager/lazy node counts measure different operations and cannot support a numerical speedup claim. '
            'Faster exact replay and more visited branches do not establish successful recovery. '
            '[Rung a](../results/near_class_forward_solver_20261026/LADDER_a.json), '
            '[paired lazy](../results/near_class_forward_solver_20261026/LADDER_a_lazy.json), '
            '[rung b](../results/near_class_forward_solver_20261026/LADDER_b.json), '
            '[rung c](../results/near_class_forward_solver_20261026/LADDER_c.json), '
            '[rung d](../results/near_class_forward_solver_20261026/LADDER_d.json).\n')
    outcome=('**The forward rebuild does not make crib recovery viable.** Each knowledge rung recovers '
             '**0/8 legal complete keys and exact plaintexts at 120 awake seconds per case**, including '
             'supplied S plus reads. The paired lazy S/read search also recovers 0/8 at 30 seconds. '
             'All are UNKNOWN, with no complete-key leaf. Complete-key verification is now 1–3 milliseconds. '
             'The proposed next-output formula is correct only while all earlier swaps are known; its nonforcing case leaves thousands of swaps that can affect later outputs. '
             'No Eye input is read, hashed or fitted; this diagnostic earns zero exact-plaintext gate credit.\n')
    crib=('**A crib attack on the eyes remains undemonstrated and operationally unready.** '
          'Rung d does not work, so shared-opening/32/64/96 partial cribs and plausible wrong-opening rejection are **not reached**, '
          'and no new false-crib rejection rate is measured. The present full-plaintext solver cannot be used as a complete latent-suffix attack. '
          'The millisecond complete-key checks do not estimate the unknown-key attack rate.\n\n'
          'At the attempted 120-second complete-plaintext budget, 1,000 candidates cost **33.3 serial worker-hours**, '
          'and 100,000 cost **138.9 serial worker-days**, with no observed successful recovery at that budget. '
          'Those are charged-budget illustrations for fully supplied candidate texts, not estimates for opening-crib screening or time to a solution. '
          'The necessary crib length, language continuation cost and plausible-guess rejection yield remain unknown.\n\n'
          'Reliable full known-plaintext recovery is a prerequisite for the requested attack-gate draft and fails here; '
          '**no runnable frozen crib-attack gate is drafted or launched**. The standing owner rule remains exact complete '
          'plaintext in at least 3/4 fresh plants, matched unreadable nulls, frozen model/framing/solver/budget/inputs/success '
          'rule before plant generation, all selected outputs sealed before answer reveal, and independent complete replay '
          'and reserved predictions. Equivalent decrypting keys count. Any later gate must test the actual partial-crib '
          'information and continuation task, rather than substitute supplied plaintext or supplied-key verification. '
          'Even a later pass would not override this run\'s express synthetic-only restriction.\n')
    report=f.ROOT/'notes/NEAR_CLASS_FORWARD_SOLVER_20261026.md';text=report.read_text(encoding='utf8')
    for marker,replacement in [('<!-- FINAL_OUTCOME -->',outcome),('<!-- LADDER_RESULTS -->',result),('<!-- CRIB_CONCLUSION -->',crib),('<!-- NEXT_TASK -->','**NEXT:** '+next_task+' Requires new direction; do not start it in this run.')]:
        assert marker in text;text=text.replace(marker,replacement)
    text=text.replace('The research-map ledger remains unchanged for this Tier 1 diagnostic;',f'Research ends at **{v["clock"]["utc"]}**, after **{v["clock"]["active_seconds"]:.3f} awake seconds**; closeout remains inside the same four-hour cap.\n\nThe research-map ledger remains unchanged for this Tier 1 diagnostic;')
    report.write_text(text,encoding='utf8',newline='\n')
    daily=('On October 26, we rebuilt the solver in two ways that follow cards through fresh simulated English and Finnish messages.\n'
           'A swap can leave the next symbol unchanged while changing later symbols, so the proposed shortcut does not remove most choices.\n'
           'Every fresh recovery attempt timed out, even when the common shuffle and read positions were supplied, although complete supplied keys were checked in milliseconds.\n'
           'The earlier solvers succeeded when most letter swaps were supplied, which points to several unknown actions interacting rather than unused letters alone.\n'
           'No Eye input was read, and the next proposed task tests whether first choosing which letters swap cards helps the existing solver.')
    ledger=('## Near-class forward solver — October 26\n\n'
            f'Owner/orchestrator Tier 1; conservative start19:29:00UTC, cap14,400 measured awake seconds including closeout. '
            '[Report](NEAR_CLASS_FORWARD_SOLVER_20261026.md), [protocol](../results/near_class_forward_solver_20261026/PROTOCOL.json), '
            '[summary](../results/near_class_forward_solver_20261026/SUMMARY.json). One agent, no subagents; fresh synthetic inputs only. '
            'No Eye read/hash/fit, recovery-gate credit, new cipher SIGNAL or Tier 2 promotion. Frozen source/binary/controller and historical sources/receipts stay unchanged.\n\n'
            '| Tier 1 hypothesis | Expected observation / test | Verdict / numerical line |\n'
            '| --- | --- | --- |\n'
            '| Supplied S and reads make each new letter swap nearly determined. | Derive the next-output equation, replay first uses under true earlier decks, and give a legal finite counterexample. | **NOTHING for the claimed near-trivial inference:** only1/27EN and1/30FI first uses force a swap; the others retain3,296/3,293legal choices. A six-card pair agrees for two outputs then differs at the third. |\n'
            '| Earlier controls fail only because they insist on unused key entries. | Instrument both historical solvers on two new S/read controls, then release1/2/4/8active swaps with every other component supplied. | **UNCLEAR as the sole diagnosis:**4/4UNKNOWN at30s,0leaves,14.4–44.3million propagation calls; every letter used. Stronger release controls16/16SAT at the root in.105–1.546s. Coupled unknown actions plus representation cost dominate. |\n'
            '| Exact chronological branching enables full known-plaintext recovery with S supplied. | Eight fresh paired EN/FI cases, eager S+reads and S-only rungs,120s/case; paired lazy S/read alternative30s/case. | **NOTHING for these solvers; UNKNOWN for model exclusion:**0/8on both eager rungs;0/8paired lazy; all time out before a complete-key leaf. |\n'
            '| Lazy card trajectories recover unknown S. | Fill Q and swap queries only as needed, reads-only and nothing-supplied rungs,120s/case. | **NOTHING for this solver:**0/8keys/exact texts on each rung; all UNKNOWN. |\n'
            '| Unused key components can be completed without enumerating all entries. | Identity for unqueried swaps, exact Q matching, legal unused-read completion; finite all-key comparisons and independent physical replay. | **CALIBRATION PASS:**144/144final finite tests;32/32unused-entry controls;10distinct full-size supplied-key cases pass both modes, fresh-case verification.00104–.00310s. |\n'
            '| A practical crib attack and frozen gate can now be prepared. | Reach reliable rung d, then opening/32/64/96 cribs and plausible wrong openings. | **UNCLEAR / NOT REACHED:**prerequisite fails; no partial/wrong-crib run or runnable gate draft. No Eye access or gate credit. |\n\n'
            f'Numerical line: **32primary full-plaintext rung runs plus8paired alternatives;0recovered full-size keys or exact texts;0Eye reads/hashes/fits;0gate credit.** '
            f'Research ends {v["clock"]["utc"]} at {v["clock"]["active_seconds"]:.3f} awake seconds. '
            'At120s per complete candidate,1,000attempts cost33.3serial worker-hours /100,000cost138.9worker-days, with no established success rate; this is not measured opening-crib throughput. '
            'No download/install/private fixture/historical answer/game/saves/login/contact/external research post/other-process intervention/settings/power or event logs. '
            f'**NEXT:** {next_task} New direction required; do not start it here. The suppression counter stays retired.\n')
    lp=f.ROOT/'notes/IDEAS.md';old=lp.read_text(encoding='utf8');lp.write_text(daily+'\n\n'+ledger+'\n## Previous daily summary: composed actions\n\n'+old,encoding='utf8',newline='\n')
    rp=f.ROOT/'README.md';old=rp.read_text(encoding='utf8');parts=old.split('\n\n');assert parts[1].startswith('**Unsolved;')
    parts[1]='**Unsolved; chronological recovery still fails with the shuffle and read sites supplied.** The [synthetic report](notes/NEAR_CLASS_FORWARD_SOLVER_20261026.md) explains why unchanged next outputs leave thousands of swap choices. Two exact searches recover no key on any of four knowledge rungs, eight fresh English/Finnish cases each at two minutes; a paired lazy check also fails. Complete keys verify in 1–3 milliseconds, and finite exhaustive/completion controls pass. The older solvers solve sixteen stronger partial-key controls, pointing to coupled unknown actions rather than unused entries alone. Partial cribs and a runnable gate draft are not reached. No Eye input is read or hashed; the exact-plaintext gate is unchanged. Next proposed task: test whole-letter activity branching with supplied shuffle/read sites, after new direction.'
    rp.write_text('\n\n'.join(parts),encoding='utf8',newline='\n')
    ap=f.ROOT/'AGENTS.md';old=ap.read_text(encoding='utf8');marker='# Completed: near-class composed-action solver, October 26, 2026.';assert marker in old
    entry=('# Completed: near-class forward solver, October 26, 2026.\n\n'
           'Owner/orchestrator Tier1; conservative start19:29:00UTC, four-hour measured awake cap.\n'
           'The next-output formula is conditional on all earlier swaps being known; equal\n'
           'positions retain3,296EN/3,293FI legal swaps/identity at first use. Only1/27EN\n'
           'and1/30FI first uses force swaps. A legal six-card counterexample agrees for\n'
           'two outputs then differs. Both prior solvers cap before any leaf in4new\n'
           'S/read controls, with14.4–44.3million propagation calls; all letters are used.\n'
           'Stronger all-but1/2/4/8-active-swap controls solve16/16 at the root in.105–1.546s.\n'
           'New eager chronological decks and lazy bidirectional card paths add no new\n'
           'propagation machinery; unqueried swaps/Q use identity/exact matching completion.\n'
           'Four fresh EN/four FI cases: S+reads, S-only, reads-only, nothing each0/8\n'
           'keys/exact texts at120s/case; paired lazy S/read0/8 at30s. All UNKNOWN,0leaves.\n'
           '144final finite checks,32unused-entry controls and10distinct full-size supplied-key\n'
           'cases pass; fresh key verification.00104–.00310s. No partial/wrong-crib runs or\n'
           'runnable gate draft: known-plaintext recovery prerequisite fails. No gate credit.\n'
           f'Research ends {v["clock"]["utc"]} at {v["clock"]["active_seconds"]:.3f} awake seconds;\n'
           'closeout stays inside the same4hcap. All writes/temp/cache repository-local;\n'
           'historical/frozen pins and owner gate preserved. No Eye read/hash/fit, private\n'
           'fixture/historical answers/game/saves/login/download/install/contact/external\n'
           'research post/other-process intervention/settings/power or event logs. No SIGNAL.\n'
           'Report: notes/NEAR_CLASS_FORWARD_SOLVER_20261026.md; compact receipts under\n'
           'results/near_class_forward_solver_20261026/. Finish checks/artifact budget/commit/push.\n'
           f'Single proposed NEXT: {next_task}\n'
           'Requires new direction; do not start it here. Suppression counter stays retired.\n\n')
    ap.write_text(old.replace(marker,entry+marker,1),encoding='utf8',newline='\n')
    f.put(f.OUT/'DOCUMENTATION.json',dict(report=f.pin(report),ledger=f.pin(lp),brief=f.pin(rp),agent_instructions=f.pin(ap),next=next_task,clock=f.clock('Documentation checkpoint')))

def closeout_checks():
    rows=[]
    # AGENTS explicitly requires these again after the final ledger edits.
    commands=[[sys.executable,'scripts/build_research_map.py'],['node','tests/test_research_map.cjs'],[sys.executable,'scripts/build_research_map.py','--check']]
    for i,cmd in enumerate(commands):
        before=f.clock('Before final map check '+str(i));v=subprocess.run(cmd,cwd=f.ROOT,capture_output=True,text=True,encoding='utf8',errors='replace')
        dest=f.GEN/'solver'/f'final_map_check_{i}.log';assert not dest.exists();dest.write_text(v.stdout+v.stderr,encoding='utf8')
        assert v.returncode==0,(cmd,v.stdout,v.stderr)
        rows.append(dict(command=cmd,exit_code=v.returncode,log=f.pin(dest),before=before))
    for pin in f.read(f.OUT/'SCOPE.json')['historical_pins']:assert f.pin(f.ROOT/pin['path'])==pin
    protocol=f.read(f.OUT/'PROTOCOL.json')
    for name in ['source','binary','controller']:assert f.pin(f.ROOT/protocol[name]['path'])==protocol[name]
    def original(path):return subprocess.check_output(['git','show','HEAD:'+path],cwd=f.ROOT).decode('utf8')
    orig=original('AGENTS.md');now=(f.ROOT/'AGENTS.md').read_text(encoding='utf8');begin=now.index('# Completed: near-class forward solver, October 26, 2026.');end=now.index('# Completed: near-class composed-action solver, October 26, 2026.')
    assert now[:begin]+now[end:]==orig,'historical AGENTS text changed'
    assert (f.ROOT/'notes/IDEAS.md').read_text(encoding='utf8').endswith(original('notes/IDEAS.md')),'historical idea text changed'
    r0=original('README.md').split('\n\n');r1=(f.ROOT/'README.md').read_text(encoding='utf8').split('\n\n');assert r0[0]==r1[0] and r0[2:]==r1[2:],'README changed beyond its brief'
    f.put(f.OUT/'CLOSEOUT_CHECKS.json',dict(status='PASS',map_commands=rows,map_tests=11,historical_source_report_corpus_pins='unchanged',frozen_source_binary_controller='unchanged',owner_gate_and_all_historical_AGENTS_text='unchanged',historical_IDEAS_text='unchanged suffix',README_scope='current brief only',clock=f.clock('Final map/tests and preservation checkpoint')))

def bundle():
    # Only new task-owned receipt directories; never scan other result trees.
    rows=[]
    for directory in ['seals','evaluations']:
        for path in sorted((f.OUT/directory).glob('*.json')):
            rows.append(dict(original=f.pin(path),receipt=f.read(path)))
    dest=f.OUT/'RECEIPTS.jsonl'
    with dest.open('x',encoding='utf8',newline='\n') as output:
        for row in rows:output.write(json.dumps(row,separators=(',',':'),ensure_ascii=False)+'\n')
    assert dest.stat().st_size<1024*1024
    f.put(f.OUT/'RECEIPT_BUNDLE.json',dict(bundle=f.pin(dest),receipts=len(rows),originals='Original task-owned seals/evaluations remain byte-for-byte at their existing local paths; task-scoped ignore rules avoid hundreds of separate tracked files. Every original is represented by path/size/hash and complete parsed content.',regeneration='The frozen controller recreates individual files. To restore from the bundle, serialize each receipt with compact separators, ensure_ascii=False and a trailing newline, to its original path, only in a fresh task-owned destination; verify the original SHA-256.',clock=f.clock('Receipt consolidation checkpoint')))

def main():
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['regeneration','summary','preservation','manifest','publish_docs','closeout_checks','bundle']);args=p.parse_args();globals()[args.stage]()
if __name__=='__main__':main()
