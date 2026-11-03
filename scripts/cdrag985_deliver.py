"""Lane1 ledger/map upkeep and task-owned generated artifact manifest."""
from cdrag985_common import *
from cdrag985_finish import NEXT
def performance():
    calls=[json.loads(s) for s in (R/'CALLS.jsonl').read_text().splitlines()]
    reduced=[x for x in calls if x['name'].startswith('control_') and not x['name'].startswith('control_adapter')]
    machine_rows=[json.loads(s) for s in (R/'MACHINE.jsonl').read_text().splitlines()]
    reference=[x['seconds'] for x in machine_rows if x['name']=='reference972'][:12]
    letterchecks=sum(x['native'].get('letter_extensions',0) for x in reduced)
    native=sum(x['native']['seconds'] for x in reduced)
    write(R/'PERFORMANCE985.json',dict(reduced_native_seconds=native,reduced_letter_extensions=letterchecks,amortized_seconds_per_letter_extension=native/letterchecks,reference972_mean_complete_call_seconds=sum(reference)/len(reference),scope='Descriptive saved-control timing, including MRV, prefix and emit work in the native numerator. Incremental extension is in-memory path checking, not a new complete solver call. Complete word fanout can be very expensive. This is not a production search speedup estimate or an isolated microbenchmark.'))
def ledger():
    clock('stage5_ledger_before')
    handoffs=[(p,p.read_text()) for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md'))]
    fold('CLOSE')
    table=read(R/'CELL_TABLE985.json');summary=read(R/'SUMMARY985.json');rc=read(R/'RECOUNT.json')
    daily='''## Daily summary — November 3, 2026 (UTC), step 985

We tested whether guessing whole words can fill the missing opening text for six puzzle rules in English and Finnish.
The program matched both earlier programs on complete small examples and correctly replayed full examples when the text or key was supplied.
None of the twenty-four test puzzles was solved from either starting point, and every rule and language combination filled the allowed queue when starting without an opening.
The largest dictionaries covered about sixty percent of the English continuation words and twenty-nine percent of the Finnish words, so a wide fallback kept all other words possible.
No Eye text was read or decoded, and the next task is to test whether later ciphertext can reject word guesses before they fill the queue.

## Step 985 — Exact word-level crib dragging

|Date / tier / ID|Hypothesis and expected observation|Test|Outcome and numbers|Limits|
|---|---|---|---|---|
|2026-11-03 / Tier1 /985-vocab|Frequency-ordered whole words cover at least90% of the missing crib.|Pinned977 books; frozen2k/8k/32k dictionaries, token coverage through980 S*.|UNCLEAR;32k English177/294=60.20%, Finnish60/209=28.71%; all missing words retained by a geometry-bounded136-letter escape.|Coverage includes seams and clipped body tokens; not an Eye plaintext prior. [Report](CRIB_DRAG_20261103.md).|
|2026-11-03 / Tier1 /985-controls|Incremental whole-word legality preserves complete puzzle key/text sets.|12 exhaustive reduced cases against972 and976;24 full-size supplied paths;3 faults; corrected-crib projection guard.|NOTHING for cipher inference / PASS;13 exact set cases including the guard,24 supplied paths,3/3 faults caught.|Original engine binary remains frozen;12 legacy wrong-adapter calls and1 overlapped timing preserved with0control credit.|
'''
    for c in table['cells']:
        daily+=f"|2026-11-03 / Tier1 /985-{c['rule']}-A{c['A']}|Exact word dragging extends a1x opening or starts at0x with a bounded frontier.|Two inherited plants per rung;60s,65536 states,32k dictionary plus complete escape; primary944 wrong opening and one structural null at both rungs.|UNCLEAR / {c['label']};0x{c['exact']['0x']}/2,1x{c['exact']['1x']}/2 exact;0full decodes.|0/2 cannot attain the frozen3/4 rule even with two supplementary successes; caps remain UNKNOWN, not family exclusions.|\n"
    daily+=f"|2026-11-03 / Tier1 /985-gate-Eye|A passing word-drag cell earns a fresh owner gate and one frozen Eye menu.|Explicit no-pass stop branch.|NOTHING /0gates,0passes,0failures,0Eye runs,0Eye-parent nulls,0readable recovered texts;{rc['total_solver_calls']} saved solver calls independently recounted.|No new source-freshness claim, runnable gate/Eye freeze, priced eligible request, cipherSIGNAL or Tier2 promotion;19-second audit overlap disclosed and affected control replayed serially.|\n\nNEXT: {NEXT}\n\n"
    p=ROOT/'notes/IDEAS.md';old=p.read_text();assert '/985-vocab' not in old,'avoid duplicate ledger rows'
    fixes=[]
    for source,text in handoffs:
        revised=text
        for target in re.findall(r'\]\(([^)]+)\)',text):
            if '://' in target or target.startswith(('#','/')):continue
            path,sep,anchor=target.partition('#');resolved=(source.parent/path).resolve()
            if resolved.is_relative_to(ROOT) and resolved.is_file():
                new=os.path.relpath(resolved,p.parent)+(sep+anchor if sep else '')
                if new!=target:
                    revised=revised.replace(']('+target+')',']('+new+')')
                    fixes.append(dict(handoff=str(source.relative_to(ROOT)),old=target,new=new))
        old=old.replace(text.rstrip(),revised.rstrip())
    write(R/'FOLD_LINK_ADJUSTMENTS985.json',fixes)
    p.write_text(daily+old)
    p=ROOT/'data/research-map.json';data=read(p);node=next(x for x in data['nodes'] if x['id']=='short-rule-free-naming-crib')
    node['observed']+=' Step985:12 initial exhaustive set controls plus1 corrected-crib guard agree with972/976,24 supplied paths,3 faults;84 primary word-drag calls plus12 preserved non-credit legacy controls and1 resource-invalid timing;0 full decodes;all12 DRAG_EXPLODES via0x,1x also has PhaseA/time caps;0gates/0Eye access.'
    node['limits']+=' Step985 stops rather than prunes at65536 frontier states; partial word-wave counts are lower bounds. Dictionary coverage is60.20%EN/28.71%FI at32k with seams/fragments; complete escape retains truth. No2-plant result substitutes for the frozen3/4 rule. Legacy unprojected944 control calls earn0credit; corrected1x inputs and a separate exact guard are preserved.'
    node['rule']+=' Step985 requires3/4 exact development completions and exhaustive empty controls before a fresh owner gate;0/2 cannot reach3/4 even with two additional successes.'
    node['next']=NEXT
    node['revisitWhen']='A separately directed exact later-ciphertext constraint or symbolic word-frontier method succeeds on fresh synthetic controls; increasing a word-list size or frontier cap alone does not reopen Eye fitting.'
    node['evidence'] += [dict(label='Step985 exact word-drag report and qualified growth curves',path='notes/CRIB_DRAG_20261103.md'),dict(label='Step985 twelve-cell labels and frontier census',path='results/crib_drag_985_20261103/CELL_TABLE985.json'),dict(label='Step985 independent call/key/text/null recount',path='results/crib_drag_985_20261103/RECOUNT.json')]
    p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    (ROOT/'README.md').write_text('''# Noita Eye Messages

**Step985: word dragging recovered no complete text; no Eye input was accessed.**

All twelve short-rule and alphabet cells are DRAG_EXPLODES at the frozen settings. Starting without an opening, the first dictionary word fills a65,536-state frontier; true openings also encounter frontier or time caps. The program passes complete small-case comparisons against both earlier engines, supplied-component checks and planted faults. No fresh owner gate or Eye run is earned. The [report](notes/CRIB_DRAG_20261103.md), [cell table](results/crib_drag_985_20261103/CELL_TABLE985.json) and [independent recount](results/crib_drag_985_20261103/RECOUNT.json) retain vocabulary coverage, growth curves and the corrected wrong-control adapter with preserved legacy calls.

These are bounded synthetic results; the broader cipher families remain open. The owner98% plus proven-equivalence recovery gate is unchanged. Step982’s [published handoff](notes/pending/step982_IDEAS_ROWS.md) is folded into the ledger when present, retaining its own limits. Step964’s [published report](notes/B2EYE_JOINTLONG_20261103.md) describes the separate synthetic long-job request; its live job and numerical copy are untouched.

[Ledger](notes/IDEAS.md), [research map](research-map.html).

NEXT: Develop exact later-ciphertext look-ahead on fresh synthetic word-drag controls before another gate.
'''.replace('Step982’s [published handoff](notes/pending/step982_IDEAS_ROWS.md) is folded into the ledger when present, retaining its own limits. ','Pending handoffs are folded into the ledger with their original limits. '))
    clock('stage5_ledger_checkpoint')
def manifest():
    files=[dict(path=str(p.relative_to(R)),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(G.rglob('*')) if p.is_file()]
    write(R/'GENERATED_MANIFEST.json',dict(files=files,total_bytes=sum(x['bytes'] for x in files),regeneration='See notes/CRIB_DRAG_20261103.md and frozen ENGINE_SPEC985/PILOT_FREEZE985 plus CONTROL_ADAPTER_CORRECTION985. One worker, owner venv, clang++21; seeds985010000+10*rule_index+rep,985015000. Predecessor972 development seeds stay historical. No gate/Eye seeds consumed.'))
    clock('stage5_manifest_checkpoint',files=len(files),bytes=sum(x['bytes'] for x in files))
if __name__=='__main__':globals()[sys.argv[1]]()
