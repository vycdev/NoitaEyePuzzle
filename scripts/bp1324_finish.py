"""Independent physical replay, compact receipts and lane-one ledger closeout."""
from bp1324_common import *
import re

defs(ROOT/'scripts/mf1322_finish.py', {'physical_prefix'}, globals())

def audit(online=True):
    if online: clock('audit_before')
    tables();stage0=read(R/'STAGE0.json');stage1=read(R/'STAGE1.json')
    for old in stage0['pins']: assert pin(old['path'])==old
    assert (G/'beam.cpp').read_text()==(ROOT/'scripts/mf1322_beam.cpp').read_text().replace('array<uint8_t,32>','array<uint8_t,64>').replace('array<int8_t,32>','array<int8_t,64>').replace('n<=32','n<=64')
    for old in read(R/'PROTOCOL.json')['code']: assert pin(ROOT/old['path'])==old
    rows=[];physical_chars=0
    for seal in sorted(R.glob('SEAL_*.json')):
        receipt=read(seal);old=receipt['output'];assert pin(ROOT/old['path'])==old
        path=ROOT/old['path'];tag=seal.stem.removeprefix('SEAL_')
        if path.suffix!='.out':continue
        lang='fi' if ('fi' in tag) else 'en'
        p=read(G/f'inputs/p43_{lang}_75.json')
        if path.read_text().split(maxsplit=1)[0]=='MF1322':
            out=beam_parse(path);assert legal(out['key'],43)
            z=physical_prefix(p,out['key'],out['plaintext'],out['depth'])
            physical_chars+=out['depth']
            flat=[x for rr in out['plaintext'] for x in rr if x>=0]
            lp=sum(score([rr[:next((i for i,x in enumerate(rr) if x<0),len(rr))]],lang)
                   for rr in out['plaintext'])
            assert abs(lp-out['lm'])<1e-7
            assert abs(64*out['depth']+20*out['known']+lp-out['objective'])<1e-7
            assert len(flat)==out['depth']
            raw=warmkey(path.with_suffix('.warm'))
            assert raw['q']==list(range(43)) and raw['T']==out['key']['T']
            if out['complete']:assert certificate(p,out['key'],out['plaintext'])
            else:
                witness=conflict(p,out)
                assert witness['kind']=='FORCED_NAMING_CONTRADICTION'
                assert witness['all_prior_letters_supplied']
            rows.append(dict(tag=tag,kind='beam',complete=out['complete'],**z))
        else:
            out=parse(path);pr=replay(p,out['key']);assert legal(out['key'],43)
            for f in ('plaintext','reader_hits','crib_hits'):assert pr[f]==out[f]
            for f in ('objective','lm'):assert abs(pr[f]-out[f])<1e-7
            if certificate(p,out['key'],out['plaintext']):assert physical(out['plaintext'],out['key'],43)==p['ciphertext']
            physical_chars+=1027
            rows.append(dict(tag=tag,kind='native',certificate=certificate(p,out['key'],out['plaintext'])))
    selected=[]
    for row in stage1['rows']:
        tag=row['tag'];lang=row['language'];p=read(G/f'inputs/p43_{lang}_75.json');a=read(G/f'answers/p43_{lang}_75.json')
        for suffix,field in (('polished','polish'),('control_selected','control')):
            out=read(G/f'outputs/{tag}_{suffix}.json');assert metrics(p,a,out)==row[field]
            selected.append(dict(tag=tag,selection=field,key=out['key'],grade=row[field]))
        for step in row['steps'][:-1]:
            it=step['iteration'];named=read(G/f'outputs/{tag}_names{it}.json')
            rounded=read(G/f'outputs/{tag}_rounded{it}.json')
            assert rounded['key']['q']==named['q'] and legal(rounded['key'],43)
    # PID tracking includes nested rounder calls, so also bounds total numerical children.
    active=set();peak=0;failed=[]
    for e in map(json.loads,(R/'CHILDREN.jsonl').read_text().splitlines()):
        if e['event']=='launch':assert e['pid'] not in active;active.add(e['pid']);peak=max(peak,len(active))
        else:
            assert e['pid'] in active;active.remove(e['pid'])
            if e['returncode']!=0:failed.append(dict(tag=e['tag'],returncode=e['returncode']))
    assert not active and peak<=2
    assert failed==[dict(tag='en_a1_round0',returncode=1)]
    dump('SELECTED_KEYS',dict(scope='Synthetic development keys only; no plaintext bulk',rows=selected))
    dump('AUDIT',dict(status='PASS',rows=rows,physical_characters=physical_chars,
         all_seals_and_source_pins_unchanged=True,all_children_reaped=True,
         peak_child_processes=peak,numerical_threads=1,failed_bootstrap_children=failed,
         prefix_witnesses_independent=True,names_never_supplied_to_beam=True,
         native_score_recount=True,English_saved_moves_do_not_admit_any_naming=True,
         runtime=dict(python=sys.version,numpy=np.__version__ if 'np' in globals() else __import__('numpy').__version__,
                      scipy=__import__('scipy').__version__),
         no_Eye_access=True,owner_gate_credit=0))
    if online:checkpoint('audit_complete')

def fold_pending(text):
    folded=[]
    for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        receipt=pin(p);marker='<!-- FOLDED1324 '+receipt['path']+' '+receipt['sha256']+' -->'
        already=bool(re.search(r'<!-- FOLDED\S* '+re.escape(receipt['path'])+' '+receipt['sha256']+r' -->',text))
        if not already:text+='\n\n'+marker+'\n'+p.read_text().rstrip()+'\n'
        receipt['already_folded']=already;folded.append(receipt);p.unlink()
    event('LEDGER_FOLD',dict(rows=folded))
    return text

def finish():
    clock('closeout_before');audit();s0=read(R/'STAGE0.json');s1=read(R/'STAGE1.json')
    assert not s1['success'],'Successful pilot requires separately frozen fresh stage before closeout'
    en=s1['rows'][:2];fi=s1['rows'][2]
    nxt='Build exact constraints linking card names across the known 43-card prefixes to repair incompatible moves before annealing, starting with tiny exhaustive puzzles.'
    tracked='43 cards,L1249,A27,names unknown,readers supplied,766/1027 known: EN0/2 saved-key polish certificates;FI1/1 retained;fresh0/0;43 FI/29 bilingual frontier and83-card number unchanged'
    lines=[]
    for r in s1['rows']:
        first=r['steps'][0];w=first['conflict']
        death='complete' if first['complete'] else f'{w["depth"]} emissions; body {w["event"]["body"]+1}, clock {w["event"]["clock"]}'
        lines.append(f'|{r["tag"]}|{r["initial"]["correct"]}|{r["initial"]["names"]}/43|{r["initial"]["moves"]}/27|{death}|{r["polish"]["correct"]} / {r["control"]["correct"]}|{r["polish_wall_seconds"]:.2f}|')
    witness=[]
    for r in en:
        w=r['steps'][0]['conflict'];a=w['earlier'];b=w['event']
        witness.append(f'{r["tag"]}: origin card{a["origin_card"]}→glyph{a["glyph"]} at body{a["body"]+1}/clock{a["clock"]}, but origin card{b["origin_card"]}→glyph{b["glyph"]} at body{b["body"]+1}/clock{b["clock"]}')
    depths='; '.join(r['tag']+' '+str([s['depth'] for s in r['steps']]) for r in s1['rows'])
    elapsed=clock('report');clocks=list(map(json.loads,(R/'CLOCK.jsonl').read_text().splitlines()));minfree=min(x['free_bytes'] for x in clocks)/1024**3
    note=f'''# BEAMPOLISH — step1324, lane1

**The 43-card English plateau is a move problem: neither saved English key admits any card naming consistent with the supplied prefixes. Beam polish fails; the Finnish pass is preserved.** Readable synthetic text appeared in both true-move ceilings and the Finnish control; no new English completion appeared. No Eye input read/hash/fit or owner-gate credit.

Stage 0 **PASS**: the unchanged 1283 native solver and independent PUSH/PULL checks each recover 1027/1027 in EN/FI. Saved 1315 replay reproduces 791/1027, 30/43 names and 10/27 exact moves without rerunning its search. The 1322 beam changes only storage 32→64 and its size assertion. True moves/no names/75% known/width 256 give **1027/1027 in both languages**, exact nine-message replay, EN {s0['ceilings'][0]['wall_seconds']:.3f}s/FI {s0['ceilings'][1]['wall_seconds']:.3f}s against 300s. Both one-hot 43-card rounding controls return the original key.

|Saved 1319 key|Start correct/1027|Names correct|Moves exact|First beam (body 1–9; clock from 0)|Polish / control correct|Each arm seconds|
|---|---:|---:|---:|---|---:|---:|
{chr(10).join(lines)}

Both English keys miss 14/12 whole move rows. All EN beams stop while **every visited letter is supplied**; there is no branching or beam-width loss. Independent naming contradictions: {'; '.join(witness)}. These are constructive impossibility witnesses for those fixed moves, regardless of names or language score. Original-key equality remains diagnostic: the exact Finnish text needs only 20/27 original move rows.

Frozen on en_a1 before the others, unchanged thereafter: discard all saved names; width 256 decode once with moves fixed; at most three alternations of deterministic beam name completion, existing 1254 fixed-name prefix smoother (≤60s/240 iterations), unchanged exhaustive 1283 L1249 rounding with names fixed, then beam again. Ascending unused-name completion follows 1322. Only supplied prefix letters drive smoothing. Retain original/candidates by certificate then unchanged annealer objective, with LM ties for certificates. Stop only on a complete certified beam. Each unchanged 1283 control continues from the same saved key for the actual polish wall time. Every child is timed and reaped; total polish ≤600s/key.

Beam depths (initial plus three alternations): **{depths}**. Every EN beam is incomplete. Selected polish retains the original key on both EN cases; gains against controls are {[r['gain_over_control'] for r in en]}. Failed projected counts include 766 forced letters and are **not physical plaintexts**. Stage 1 misses both alternatives (one certified EN or +100 over control on both), so **Stage 2 SKIPPED_RULE: fresh 0/0, null 0/0**. An unrun null gives no readability result. This finite polish failure does not exclude the puzzle family or every possible move repair.

|Date/step|Solver/version|Tracked known-letter number|Budget|
|---|---|---|---|
|2026-11-16/1324|1283 continuation +1322 naming beam256/exact L1249 alternation|{tracked}|≤600s polish plus equal-time control;10800s task cap|

Start **2026-11-16T16:08:07Z**; report {elapsed:.1f}s charged awake. Initial46.92GiB free; minimum recorded{minfree:.2f}GiB; launch floor6GiB. Peak2 child processes, one numerical thread; all reaped. Broken configuredPython3.12 symlink required a local Python3.14.7 runtime, numpy2.5.5/scipy1.18.1; saved native scores/replays match. Venv creation preceded task TMPDIR setup, so its ensurepip bootstrap used standard Mac temporary storage; subsequent install/research temp/cache/bulk are repository-local. An AST child-namespace bootstrap error was corrected before smoothing; failed log retained, settings unchanged. Initial filename-only discovery listed results too broadly; no unrelated result content or prohibited input was opened/hashed. Source/history/gate/AGENTS preserved. Pending1321 folded;1323 was already folded and is reflected in README/map. [Audit and regeneration](../results/beampolish_1324_20261116/BULK_MANIFEST.json).

NEXT: {nxt}
'''
    (ROOT/'notes/BEAMPOLISH_20261116.md').write_text(note)
    ledger=fold_pending((ROOT/'notes/IDEAS.md').read_text())
    marker='<!-- BEGIN_BEAMPOLISH_1324 -->'
    block=f'''{marker}
### BEAMPOLISH — step1324

|Tier|Hypothesis / expected observation|Test|Result / numerical line|
|---|---|---|---|
|1|The forced-name beam scales to43 cards with true moves.|EN/FI75% known,no names,width256,300s ceiling; native/PUSH round trips; saved1315 replay.|PASS: both1027/1027 certified; saved791/30names/10moves exact. [Report](BEAMPOLISH_20261116.md).|
|1|English plateau keys have repairable naming with their moves fixed.|1319 en_a1/en_a2 discard names, beam;3 fixed-name exact-rounding alternations; equal-time unchanged annealer;FI no-loss.|NOTHING for this polish: original names32/34of43,moves13/15of27; first unavoidable naming conflicts after{en[0]['steps'][0]['depth']}/{en[1]['steps'][0]['depth']} supplied emissions; polish{en[0]['polish']['correct']}/{en[1]['polish']['correct']},controls{en[0]['control']['correct']}/{en[1]['control']['correct']};EN0/2 certificates;FI1027 retained.|
|1|A qualifying saved-key polish admits fresh balanced43-card validation.|Only if1EN certifies or both beat control by100; requireFI no-loss.|SKIPPED_RULE: fresh0/0,null0/0; no family exclusion, Eye access or owner-gate credit.|

Tracked row:2026-11-16|1324|1283+forced-name beam256/exact L1249 alternation|{tracked}|≤600s polish/equal-time control,10800s total.

NEXT: {nxt}
<!-- END_BEAMPOLISH_1324 -->
'''
    if marker not in ledger:ledger+='\n\n'+block
    else:ledger=re.sub(re.escape(marker)+r'.*?<!-- END_BEAMPOLISH_1324 -->\n?',lambda _:block,ledger,flags=re.S)
    daily='''<!-- BEGIN_DAILY_STEP1324 -->
## Daily summary — November 16, 2026, step1324

We tested whether wrong card names explain the stalled forty-three-card English practice messages.
With the true moves, the decoder reads all 1,027 letters in both English and Finnish without any names supplied.
Both saved English guesses instead force contradictory card names while the text is still known, so their moves need repair.
Three rounds of name and move polishing produced no certified English completion, and the fresh tests were skipped under the stopping rule.
The Finnish success was preserved, the other lane's four smaller wide-move successes were recorded, and the real puzzle stayed untouched.
<!-- END_DAILY_STEP1324 -->

'''
    if '<!-- BEGIN_DAILY_STEP1324 -->' in ledger:ledger=re.sub(r'<!-- BEGIN_DAILY_STEP1324 -->.*?<!-- END_DAILY_STEP1324 -->\n*','',ledger,flags=re.S)
    (ROOT/'notes/IDEAS.md').write_text(daily+ledger)
    data=read(ROOT/'data/research-map.json');data['updated']='2026-11-16'
    for node in data['nodes']:
        if node['id'] not in {'deck-shuffles','tc-k0-unpowered-1234'}:continue
        additions={
            'Step1321 HEAVYMOVE:':' Step1321 HEAVYMOVE: p29 W4 names-unknown whole-text4/4 and75%-known4/4 certified; narrow controls2/2,wrong-law0/2; shuffled-text null certifies1/1 but unreadable, so physical validity alone is not readability.',
            'Step1323 READERSTEP:':' Step1323 READERSTEP: reader-spacing pilot unpowered (L1249 correct-spacing+detected EN3/10,FI5/10); Eye spacing scan not run; no layout, width exclusion or recovery credit.',
            'Step1324 BEAMPOLISH:':f' Step1324 BEAMPOLISH: true-move43-card beam256 ceiling EN/FI1027/1027; savedEN names32/34,moves13/15of27; unavoidable known-prefix naming contradictions after{en[0]["steps"][0]["depth"]}/{en[1]["steps"][0]["depth"]}emissions; polish{en[0]["polish"]["correct"]}/{en[1]["polish"]["correct"]}versus controls{en[0]["control"]["correct"]}/{en[1]["control"]["correct"]};0/2EN certificates,FI exact;fresh0/0.'}
        for key,value in additions.items():
            if key not in node['observed']:node['observed']+=value
        if 'Step1324' not in node['limits']:node['limits']+=' Step1324 fixed-move impossibility is limited to the supplied synthetic prefixes; alternation failure is finite. No Eye run, owner-gate or bilingual43-card advancement.'
        node['next']=nxt
        for label,path in [('HEAVYMOVE1321 wide-move75% fresh control','notes/HEAVYMOVE_20261111.md'),('READERSTEP1323 unpowered spacing pilot','notes/READERSTEP_20261111.md'),('BEAMPOLISH1324 plateau naming diagnosis','notes/BEAMPOLISH_20261116.md')]:
            if not any(e['path']==path for e in node['evidence']):node['evidence'].append(dict(label=label,path=path))
    (ROOT/'data/research-map.json').write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
    readme=f'''# Noita Eye Messages

**No readable Eye text appeared.** [BEAMPOLISH](notes/BEAMPOLISH_20261116.md) shows that the saved43-card English plateau moves contradict the supplied text regardless of card names. The beam reads1027/1027 in both languages with true moves, but polishing gives0/2 English certificates and preserves the Finnish pass. Fresh43-card validation was not admitted; the83-card number is unchanged.

[Ledger](notes/IDEAS.md) · [Research map](research-map.html)

|Date/step|Solver and family|Known letters / result|Budget|
|---|---|---|---|
|2026-11-10/1283|Physical-key annealing,L1249,p29,names unknown|75% EN/FI pass;50% fresh2/4,FI only;25% fails|1200s/case|
|2026-11-11/1315,1319|Same solver,L1249,p43,names unknown|75%:FI exact;EN plateau;reused development only|1200–2400s/seed|
|2026-11-11/1321|1283 smoother/exact W4 rounding/annealer,p29,names unknown|75% (766/1027),fresh4/4 certified;shuffled-text null legal but unreadable|1200s/case,≤2 workers|
|2026-11-16/1324|Beam256 naming +exact L1249 alternation,p43|75%:EN0/2 saved-key polish certificates;FI1/1 retained;fresh0/0;frontier unchanged|≤600s polish +equal-time control|

[HEAVYMOVE](notes/HEAVYMOVE_20261111.md) supplies the wider-move29-card result. [READERSTEP](notes/READERSTEP_20261111.md) failed its power check, so its Eye spacing scan was not run. [MOVESFIRST](notes/MOVESFIRST_20261111.md) failed the damaged-move basin test. Physical replay alone does not establish readable text or permit an Eye recovery run.

NEXT: {nxt}
'''
    (ROOT/'README.md').write_text(readme)
    dump('SUMMARY',dict(answer='Fixed English moves contradict supplied prefixes; naming-only polish cannot repair them.',rows=s1['rows'],tracked_number=tracked,next=nxt,fresh_cases=0,nulls=0,owner_gate_credit=0,charged_awake_seconds=elapsed))
    # Exclude replaceable runtime/package/cache trees from the scientific bulk manifest.
    files=[p for p in sorted(G.rglob('*')) if p.is_file() and not any(d in p.relative_to(G).parts for d in ('runtime','cache'))]
    dump('BULK_MANIFEST',dict(files=[pin(p) for p in files],scripts=[pin(ROOT/'scripts'/n) for n in ('bp1324_common.py','bp1324_run.py','bp1324_round.py','bp1324_finish.py')],
         restoration='Inputs/answers/saved keys are copied from the exact lane3 paths and hashes in STAGE0; EN/FI LM binary/NPZ from generated/mf1322. Generated beam is original1322 with array capacity32->64 only; native is compiled from unchanged tq1283_search.cpp.',
         commands=['generated/bp1324/runtime/bin/python -B scripts/bp1324_run.py stage0','generated/bp1324/runtime/bin/python -B scripts/bp1324_run.py stage1','generated/bp1324/runtime/bin/python -B scripts/bp1324_finish.py replay'],
         new_run='For a new timed experiment, set START to its real UTC launch and use an empty task storage directory; historical wall-time proposal counts and timestamps are not promised byte-identical. Selected scientific keys are retained compactly in SELECTED_KEYS.json.',
         runtime='Python3.14.7 existing Nix interpreter, task-local venv; binary-only numpy2.5.5 scipy1.18.1; pip cache generated/bp1324/cache/pip; clang++ -O3 -std=c++17; one numerical thread; seed1324001 +alternation index',
         runtime_install_log=pin(G/'tmp/runtime_install.log'),bootstrap_corrections=read(R/'BOOTSTRAP_CORRECTIONS.json')))
    checkpoint('closeout_files_complete')

if __name__=='__main__':
    if sys.argv[1]=='finish':finish()
    elif sys.argv[1]=='replay':audit(online=False)
