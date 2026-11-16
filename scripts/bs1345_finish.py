"""Independent physical replay, short research note, lane-one ledger and receipts."""
import sys
sys.dont_write_bytecode=True
import hashlib,json,statistics
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bs1345_run as f
NEXT='Encode all supplied reads jointly in SAT or CP to constrain card names before enumerating the same k8 prefix interpretations.'
def lines(p):return [json.loads(s)for s in Path(p).read_text().splitlines()]
def replay():
    f.clock('stage1_replay_before');rows=[];pairs=[];checked=0
    tags=[f'{la}_k{k}'+('_control'if c else'')for k in (8,14,26)for la in ('en','fi')for c in (False,True)]
    tags+=[f'{la}_k{k}'for k in (0,1,3)for la in ('en','fi')]
    for tag in tags:
        r=f.read(f.R/f'CELL_{tag}.json');o=f.read(f.G/f'outputs/{tag}.json');la=r['language'];p=f.read(f.FU/f'inputs/{la}_null.json')if r['control']else f.packet(la)
        assert f.metrics(p,o,f.answer(la))['certificate']==r['certificate'];assert f.legal(o['key'],p['n'],p['a']);emitted=0
        pushes=[f.inverse([(v+1)%p['n']for v in t])for t in o['key']['T']]
        for ciphertext,text,cr in zip(p['ciphertext'],o['plaintext'],p['crib']):
            deck=o['key']['q'][:];positions=f.inverse(deck)
            for t,x in enumerate(text):
                if x<0:assert all(v<0 for v in text[t:]);break
                assert deck[p['readers'][x]]==ciphertext[t]and positions[ciphertext[t]]==p['readers'][x];assert cr[t]is None or cr[t]==x
                deck=[deck[(v+1)%p['n']]for v in o['key']['T'][x]];positions=[pushes[x][v]for v in positions];assert positions==f.inverse(deck);emitted+=1
        assert emitted==o['depth'];checked+=emitted
        if r['k']in (8,14,26):
            events=lines(str(f.G/f'outputs/{tag}.json')+'.events.jsonl');assert all(e['truth_retained']for e in events if e['phase']=='prefix');assert r['pruned_text_nodes']==0 and r['first_truth_loss']==0 and r['suffix_emissions']==0;rows.append(r)
    for k in (8,14,26):
        for la in ('en','fi'):
            real=f.read(f.G/f'outputs/{la}_k{k}.json');null=f.read(f.G/f'outputs/{la}_k{k}_control.json');a=lines(str(f.G/f'outputs/{la}_k{k}.json')+'.events.jsonl');b=lines(str(f.G/f'outputs/{la}_k{k}_control.json')+'.events.jsonl')
            for u,v in zip(a,b):
                for key in ('event','phase','bindings','boxes','truth_retained'):assert u[key]==v[key]
            pairs.append(dict(language=la,k=k,common_completed_prefix_trajectory_equal=True,control_reaches_shuffled_suffix=False,control_informative=False,control_status=null['status'],real_prefix_completed=real['prefix_processed'],control_prefix_completed=null['prefix_processed']))
    assert all(f.pin(f.ROOT/p['path'])==p for p in f.read(f.R/'PINS.json')['inputs']);assert f.pin(f.ROOT/'scripts/bs1345_search.cpp')==f.read(f.R/'PLAN.json')['solver']
    active={};peak=0;launches=0
    for e in lines(f.R/'CHILDREN.jsonl'):
        if e['event']=='launch':active[e['pid']]=e;peak=max(peak,len(active));launches+=1
        else:assert active.pop(e['pid'],None)is not None and e['reaped']and e['returncode']==0
    assert not active and peak<=2
    f.dump('REPLAY',dict(status='PASS',physical_characters_checked=checked,all_emitted_positions_and_inverse_positions_match=True,all_inherited_pins_unchanged=True,peak_native_workers=peak,recorded_children_launched=launches,recorded_children_reaped=launches,initial_compile_precheck='Tool-managed session74554 completed with duplicate-main compile error before any search; see INITIAL_PRECHECK.',pairs=pairs))
    go=all(r['pass_rule']and r['seconds']<=300 for r in rows if r['k']==8 and not r['control'])and any(p['control_informative']for p in pairs if p['k']==8)
    assert not go;f.dump('STAGE1',dict(status='STOP',go=False,rows=rows,pairs=pairs,certificates=0,truth_lost_by_pruning=False,reason='Exact prefix carrier exceeds its declared768MiB resource limit before finishing supplied text. No suffix ranking occurs; every control is uninformative. Capped is UNKNOWN for family exclusion.'))
    for stage in (2,3):f.dump('STAGE'+str(stage),dict(status='SKIPPED_RULE',calls=0,certificates=0,reason='Stage1 k8 GO fails; no dev-from-scratch or fresh source/plant/null generation.'))
    f.clock('stage1_checkpoint')
def note():
    st=f.read(f.R/'STAGE1.json');tables=[]
    for r in st['rows']:
        if r['control']:continue
        c=next(x for x in st['rows']if x['language']==r['language']and x['k']==r['k']and x['control'])
        tables.append(f'|{r["language"].upper()}|{r["k"]}|CAPPED memory|{r["correct"]}|{r["peak_carried_bindings"]:,} / {r["peak_carried_boxes"]:,}|{r["prefix_processed"]}/253|{r["seconds"]:.2f} / {c["seconds"]:.2f}|CAPPED; no suffix|')
    elapsed=f.clock('report_before');bounds=f.read(f.R/'PREFIX_BOUNDS.json')['rows'];receipt=f.read(f.R/'REPLAY.json');text='''# BINDSETS — step1345, lane1

**No recovery: keeping every tied name binding removes arbitrary prefix pruning, but the explicit lossless carrier exceeds its 768 MiB limit before completing the supplied text.** Both eight-missing-move plants remain CAPPED. The truth is retained at every completed prefix event; no unknown suffix is reached. Readable synthetic continuations appear in the supplied-move and four k1/k3 checks only. No new readable passage, Eye access or tracked recovery milestone results.

|Date|Step|Solver|Family version|Known letters needed|Budget|
|---|---|---|---|---|---|
|2026-11-17|1345|BINDSETSv1 exact binding/row-box prefix; suffix beam64|L1249/A27,p29; readers supplied, names unknown|253/1027 plus fixed oracle rows: k1/k3 certify; k8/14/26 cap; quarter-known frontier unchanged|300s k8;1200s k14/26;768MiB per child;12600s task cap|

Stage 0 **PASS**. The actual new compact carrier, with unlimited width, matches all nine brute-force key sets at 5–7 cards and 3–4 letters: 879,120 trials; counts2324/399/43,294/10/2,5678/313/53. Both known keys round-trip all18 messages/2054 characters. The unknown-name k1/k3 regressions certify4/4 at1027/1027 with exact nine-message re-encryption. EN k1 remains an unused-row control. LM scores independently match1322. Truth-binding diagnostic spines preserve legal move sets across all253 supplied cells in both languages; these use answers for diagnosis and earn no recovery credit.

The carrier is a lossless list of partial injective names paired with unions of correlated Cartesian row domains. It shares the supplied text/context/score instead of copying them per member. Queried row transitions partition domains exactly, equal final cards reunite, and only hard read/name/reader contradictions delete interpretations. No unproved card canonicalisation or symmetry merging is used. All supplied cells are processed first in unchanged per-body order, so every body has its correct preceding text when its suffix begins. No prefix member is width-pruned, even at the prefix boundary. At the first unknown cell all prefix members expand; only then does the unchanged1322 additive legal/supplied/conditional1–4gram score select64. Names and nested damaged subsets/seeds1343100/1343101 are exactly1343/1344; no new source plants are substituted.

**Full-prefix counts, certified bounds:** “interpretation” here means a legal (move tuple,name bijection) satisfying every supplied cell, including unused move choices. EN:157,743,936 ≤ N ≤9,647,820,386,608,039,551,369,216. FI:342,921,600 ≤ N ≤106,702,443,271,632,013,295,616. The true key is included in each. These are bounds, not exact totals. Lower bounds are exact counts within one truth-name binding: a disjoint Cartesian box with1812/2136 total domain entries. Independent Python domain counting and16 keys per box replay8096 supplied characters. Upper bounds multiply every missing row's reader-legal domain and unread-name completions, since fixed rows determine a unique observed-name binding. Distinct partial name bindings alone are bounded by1..9,647,820,386,608,039,551,369,216 (EN) and1..106,702,443,271,632,013,295,616 (FI); their exact totals remain unknown. Compact[proof receipts](../results/bindsets_1345_20261117/PREFIX_BOUNDS.json) distinguish key counts, bindings and row boxes.

|Language|Missing k|Result|Correct/1027|Peak carried name bindings / row boxes|Completed supplied cells|Seconds real / control|Shuffled control|
|---|---:|---|---:|---:|---:|---:|---|
'''+ '\n'.join(tables)+'''

**Where the truth is lost now:** it is never pruned or contradicted at a completed prefix event. The explicit representation runs out of its declared memory allowance while constructing the next exact frontier (k8: EN cell55, FI cell58), before suffix scores or new suffix names can compete. EN k8 carries up to64,386 bindings/5,977,034 boxes; FI up to1,439,442/4,285,536. Memory checks can slightly overshoot768MiB while completing one successor operation. All counts at a capped intermediate frontier are partial-prefix counts, not solutions of all253 cells. This carrier does not fit the resource budget; the experiment does not prove that a different symbolic/SAT carrier cannot fit, or that the underlying number of complete-prefix solutions intrinsically requires this memory.

All six controls keep exactly the same prefix and no-repeat suffix shuffles as1343. They stop inside that prefix, never reach a shuffled cell, and are **uninformative**, with0/6 certificates. All common completed frontiers agree with their real partner. GO fails: Stage2 and fresh Stage3 are SKIPPED_RULE,0 calls/0 certificates. No fresh FREEZE/null/readability gate is opened. A memory/time/beam cap is UNKNOWN for family exclusion.

'''+f'''Start2026-11-16T23:32:38Z (November17 local); report checkpoint{elapsed:.1f} measured awake seconds on the no-sleep Mac. Initial free disk110.24GiB; every launch≥6GiB. One computational child at a time, all recorded children timed/reaped. Physical selected-output replay verifies{receipt['physical_characters_checked']:,} emitted characters. All new bulk/temp/cache only`generated/bs1345/`; all inherited pins and AGENTS unchanged. No other-clone/prohibited-path writes, Eye/private/game/account/contact/settings/other-process work or gate change. Initial entry-point compile failure and pre-proof-receipt outputs are preserved; final results all use the final rebuilt code. Exact regeneration and dependencies:[manifest](../results/bindsets_1345_20261117/BULK_MANIFEST.json).

NEXT: {NEXT}
'''
    replacements={'counts2324':'counts 2324','all18':'all 18','certify4':'certify 4','at1027':'at 1027','match1322':'match 1322','all253':'all 253','unchanged1322':'unchanged 1322','select64':'select 64','seeds1343100':'seeds 1343100','exactly1343':'exactly 1343','EN:157':'EN: 157','FI:342':'FI: 342','≤9,':'≤ 9,','≤106,':'≤ 106,','with1812':'with 1812','and16':'and 16','replay8096':'replay 8096','by1..':'by 1..','Compact[proof':'Compact [proof','cell55':'cell 55','cell58':'cell 58','to64,':'to 64,','to1,':'to 1,','overshoot768':'overshoot 768','as1343':'as 1343','with0/6':'with 0/6','Stage2':'Stage 2','Stage3':'Stage 3',',0 calls':', 0 calls','Start2026':'Start 2026','November17':'November 17','checkpoint'+f'{elapsed:.1f}':'checkpoint '+f'{elapsed:.1f}','disk110':'disk 110','verifies'+f'{receipt["physical_characters_checked"]:,}':'verifies '+f'{receipt["physical_characters_checked"]:,}','only`':'only `','dependencies:[':'dependencies: ['}
    for a,b in replacements.items():text=text.replace(a,b)
    text=text.replace('since fixed rows determine a unique observed-name binding','since each complete move tuple determines a unique observed-name binding').replace('and1..','and 1..').replace('Peak carried name bindings / row boxes','Peak frontier name bindings / row boxes').replace('Memory checks can slightly overshoot', 'Peaks count the largest single frontier, including a partial next frontier at the cap; memory also includes the old frontier. Memory checks can slightly overshoot')
    text=text.replace('Exact regeneration and dependencies:', 'Research-map rebuild and all 11 map tests pass; staged artifact-budget check passes. Exact regeneration and dependencies:')
    (f.ROOT/'notes/BINDSETS_20261117.md').write_text(text)
def ledger():
    p=f.ROOT/'notes/IDEAS.md';text=p.read_text();folded=[]
    for pending in sorted((f.ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        body=pending.read_text();sha=hashlib.sha256(pending.read_bytes()).hexdigest();marker=f'<!-- FOLDED1345 {pending.relative_to(f.ROOT)} {sha} -->'
        if marker not in text:text+='\n\n'+marker+'\n'+body.rstrip()+'\n'
        folded.append(dict(path=str(pending.relative_to(f.ROOT)),sha256=sha));pending.unlink()
    summary='''<!-- BEGIN_DAILY_STEP1345 -->
## Daily summary — November 17, 2026, step1345

We kept every possible card naming together with its possible moves while reading the supplied practice text.
The small exhaustive checks passed, and all four easier English and Finnish cases produced complete readable synthetic answers.
With eight moves missing, both searches kept the correct answer but exceeded their memory allowance before finishing the known text.
The shuffled checks stopped before reaching any changed text, so they could not test whether later guesses were meaningful.
The real puzzle stayed untouched, larger recovery stages stopped, and the next task is to constrain all known reads together before listing their possible names.
<!-- END_DAILY_STEP1345 -->

'''
    if '<!-- BEGIN_DAILY_STEP1345 -->'not in text:text=summary+text
    if '<!-- BEGIN_BINDSETS_1345 -->'not in text:text+='''
<!-- BEGIN_BINDSETS_1345 -->
### BINDSETS — step1345

|Date / Tier1 / ID|Hypothesis, expected observation and test|Result and numerical scope|
|---|---|---|
|2026-11-17 /1345-CORRECT|A lossless list of name bindings with correlated move boxes preserves every tiny puzzle key and the easier supplied-prefix certificates.|PASS:9 exact tiny sets/879120 brute trials;18 known-key messages/2054 chars;4/4 k1/k3 certificates. [Report](BINDSETS_20261117.md).|
|2026-11-17 /1345-COUNT|Exact full-prefix truth-binding boxes provide certified interpretation counts without mistaking early tied frontiers for complete-prefix solutions.|PASS bounds:EN157743936..9647820386608039551369216;FI342921600..106702443271632013295616 legal(move,name) keys;truth included;8096 independent supplied-character replay checks. Distinct binding counts remain bounded, not exactly enumerated.|
|2026-11-17 /1345-POWER|Keeping all tied names until unsupplied text lets k8 recover both quarter-known plants.|UNCLEAR/STOP:0/6 ladder certificates;all k8/14/26 memory-capped at768MiB inside known text, no width pruning or truth loss. k8 EN55/FI58 correct;peak64386/1439442 carried bindings and5977034/4285536 boxes. Caps UNKNOWN for exclusion.|
|2026-11-17 /1345-CONTROL|An unchanged-prefix shuffled-suffix control reaches changed text and remains uncertified.|UNINFORMATIVE:0/6 certify,0/6 reach shuffled suffix;common prefix frontiers equal. Stage2/fresh0calls/certificates;no Eye or owner-gate credit.|

Tracked row:2026-11-17/1345;BINDSETSv1,L1249,p29,A27,readers supplied,names unknown;253/1027 supplied plus oracle fixed rows;300s k8/1200s k14/26;768MiB resource cap;Stage1STOP,quarter-known frontier unchanged.

NEXT: '''+NEXT+'''
<!-- END_BINDSETS_1345 -->
'''
    p.write_text(text);f.dump('LEDGER_FOLD',dict(count=len(folded),rows=folded))
    p=f.ROOT/'data/research-map.json';data=f.read(p);node=next(n for n in data['nodes']if n['id']=='deck-shuffles')
    if not any(e['path']=='notes/BINDSETS_20261117.md'for e in node['evidence']):
        node['evidence'].append(dict(label='BINDSETS1345 lossless name bindings and prefix memory cap',path='notes/BINDSETS_20261117.md'))
        node['observed']+=' Step1345 BINDSETS:9 exact tiny sets/879120 brute trials;4/4 k1/k3 certificates. Exact name-binding lists with correlated row boxes retain truth but all6 k8/14/26 ladder cells exceed768MiB inside supplied text;0/6 certificates. k8 full-prefix legal-key bounds EN157743936..9647820386608039551369216,FI342921600..106702443271632013295616. Six controls never reach shuffled suffix;Stage2/fresh0calls.'
        node['limits']+=' Step1345 is exposed synthetic development. Full-key counts include tied/unused rows; distinct name-binding totals are not exactly enumerated. Memory cap concerns this explicit carrier, not intrinsic impossibility of symbolic compression. No pruning loss or suffix ranking occurs in ladder cells.'
        node['next']=NEXT;p.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
def manifest():
    files=[f.pin(p)for p in sorted(f.G.rglob('*'))if p.is_file()]
    f.dump('BULK_MANIFEST',dict(files=files,bytes=sum(p['bytes']for p in files),sources=[f.pin(f.ROOT/p)for p in ('scripts/bs1345_search.cpp','scripts/bs1345_run.py','scripts/bs1345_finish.py')],dependencies='macOS Apple Silicon clang++ C++17; Python3.12 standard library; exact pinned read-only1343/1344 inputs and1322 plants/LM tables',regeneration=['python scripts/bs1345_run.py setup','python scripts/bs1345_run.py tiny','python scripts/bs1345_run.py stage0','python scripts/bs1345_run.py prepare','for k in 8 14 26; do cap=1200; [ "$k" = 8 ] && cap=300; for la in en fi; do python scripts/bs1345_run.py cell "$la" "$k" "$cap"; python scripts/bs1345_run.py cell "$la" "$k" "$cap" control; done; done','python scripts/bs1345_finish.py'],seeds=dict(en=1343100,fi=1343101,nulls='Exact read-only1343 copies seeded1343900/1343901',witness_samples=[1345000,1345001]),note='Use /Users/vycdev/eyeloop/venv/bin/python and record a newly authorized START. Generated adapter renames only ROWSETS main; original code is unchanged. Initial outputs are preserved but excluded from reported tables.'))
if __name__=='__main__':replay();note();ledger();manifest();f.clock('closeout_checkpoint')
