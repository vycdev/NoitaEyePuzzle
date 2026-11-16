"""ROWSETS1344 selected-output replay, compact diagnostics and lane1 closeout."""
import sys
sys.dont_write_bytecode=True
import collections,hashlib,json,statistics
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import ry1344_run as f
NEXT='Keep tied card-name bindings inside each row-set node and retest the same k=8 synthetic plants.'
def lines(p):return [json.loads(s)for s in Path(p).read_text().splitlines()]
def replay():
    f.clock('stage1_replay_before',True);rows=[];checked=0;losses=[];rankrows=[];pairs=[]
    for k in (8,14,26):
        for la in ('en','fi'):
            for control in (False,True):
                tag=f'{la}_k{k}'+('_control'if control else'');out=f.G/f'outputs/{tag}.json';o=f.read(out);r=f.read(f.R/f'CELL_{tag}.json')
                r['median_nodes']=statistics.median(o['node_counts']);f.dump('CELL_'+tag,r)
                p=f.read(f.FU/f'inputs/{la}_null.json')if control else f.packet(la)
                assert f.metrics(p,o,f.answer(la))['certificate']==r['certificate']and f.legal(o['key'],p['n'],p['a'])
                pushes=[f.inverse([(v+1)%p['n']for v in t])for t in o['key']['T']];emitted=0
                for b,(ct,text)in enumerate(zip(p['ciphertext'],o['plaintext'])):
                    deck=o['key']['q'][:];positions=f.inverse(deck)
                    for t,x in enumerate(text):
                        if x<0:assert all(v<0 for v in text[t:]);break
                        assert deck[p['readers'][x]]==ct[t]and positions[ct[t]]==p['readers'][x]
                        assert p['crib'][b][t]is None or p['crib'][b][t]==x
                        deck=[deck[(v+1)%p['n']]for v in o['key']['T'][x]];positions=[pushes[x][v]for v in positions]
                        assert positions==f.inverse(deck);emitted+=1
                assert emitted==o['depth'];checked+=emitted
                events=lines(str(out)+'.events.jsonl');loss=next((e for e in events if e['truth_checked']and not e['truth_retained']),None)
                if loss:
                    clocks=[(b,t)for t in range(max(map(len,p['crib'])))for b in range(len(p['crib']))if t<len(p['crib'][b])]
                    allknown=all(p['crib'][b][t]is not None for b,t in clocks[:loss['event']])
                    assert loss['truth_before_prune']and allknown
                    losses.append(dict(tag=tag,first_loss=loss,all_emitted_letters_supplied=True,reason='Equal-score text/name nodes exceed width64; truth is present immediately before pruning. No erroneous row split observed.'))
                for e in lines(str(out)+'.ties.jsonl'):rankrows.append(dict(tag=tag,**e))
                old=f.G/'tmp'/('pre_diagnostic_'+out.name)
                if old.exists():
                    prev=f.read(old)
                    for key in ('status','depth','key','plaintext','score','lm','node_counts','operations','partitions','pruned_text_nodes'):assert prev[key]==o[key],(tag,key)
                rows.append(r)
            real=f.read(f.G/f'outputs/{la}_k{k}.json');null=f.read(f.G/f'outputs/{la}_k{k}_control.json')
            for key in ('status','depth','key','plaintext','score','lm','node_counts','operations','partitions','pruned_text_nodes','peak_set_size','peak_boxes_per_node'):assert real[key]==null[key],(la,k,key)
            pairs.append(dict(language=la,k=k,identical_search_work_and_frontiers=True,changed_suffix_reached=False,control_larger_sets_or_nodes=False))
    pins=f.read(f.R/'PINS.json')['inputs'];assert all(f.pin(f.ROOT/p['path'])==p for p in pins)
    assert f.pin(f.ROOT/'scripts/ry1344_search.cpp')==f.read(f.R/'PLAN.json')['solver']
    children=lines(f.R/'CHILDREN.jsonl');active={};peak=0;failures=[];launched=0
    for e in children:
        if e['event']=='launch':active[e['pid']]=e;peak=max(peak,len(active));launched+=1
        else:
            assert active.pop(e['pid'],None)is not None and e['reaped']
            if e['returncode']!=0:failures.append(e)
    assert not active and peak<=2
    f.dump('REPLAY',dict(status='PASS',physically_replayed_partial_characters=checked,rows=rows,losses=losses,control_pairs=pairs,inherited_pins_unchanged=True,diagnostic_replay_identical=True,launches=launched,reaped=launched,peak_native_workers=peak,initial_precheck_failures=failures,median_note='Exact Python median of retained-node counts; native field uses the upper middle on even counts. FI k14 corrected from36 to31.5.'))
    header=['tag','event','letter','raw_rows','reader_legal_rows','tied_set_size','raw_rank_low','raw_rank_high','reader_legal_rank_low','reader_legal_rank_high']
    (f.R/'RANKS.tsv').write_text('\t'.join(header)+'\n'+'\n'.join('\t'.join(str(r[k])for k in header)for r in rankrows)+'\n')
    # Preserve the earlier lookahead diagnostic, now with the legal denominator.
    baseline=[]
    for la in ('en','fi'):
        c=f.read(f.ROOT/f'results/firstuse_1343_20261116/CELL_{la}_k8.json')
        for arm in c['ranks']:
            for r in arm['rows']:
                high=r['rank_high']if r.get('true_live')is not False else r['legal_rows']
                baseline.append(dict(language=la,control=arm['control'],letter=r['letter'],raw_total=78562,raw_low=r['rank_low'],raw_high=r['rank_high'],reader_legal_total=r['legal_rows'],legal_low=r['rank_low'],legal_high=high,unused=r.get('unused',False)))
    f.dump('RANK_DIAGNOSTIC',dict(rows=rankrows,semantics='At each actual ambiguous card/position query on the retained true interpretation, report the largest queried domain in a true-key-containing Cartesian box. All members share that node score before the query, so the conditional tie rank is1..set_size both over raw rows and reader-legal rows. Rejected rows are outside this box; other correlated boxes are not independent row scores. No uniform-null or top-percent evidence is claimed. Truth is a diagnostic only, never a selection criterion in ladder calls.',earlier1343_k8_lookahead_with_both_denominators=baseline))
    go=all(r['pass_rule']and r['seconds']<=300 for r in rows if r['k']==8 and not r['control'])and all(not r['certificate']for r in rows if r['control'])and all(p['control_larger_sets_or_nodes']for p in pairs if p['k']==8)
    assert not go
    f.dump('STAGE1',dict(status='STOP',go=False,rows=rows,certificates=sum(r['certificate']for r in rows),control_certificates=sum(r['certificate']for r in rows if r['control']),reason='Both k8 calls lose the true text/name node under width pruning; controls have identical sets/nodes rather than larger ones.',fresh_gate_credit=0))
    for stage in (2,3):f.dump('STAGE'+str(stage),dict(status='SKIPPED_RULE',calls=0,certificates=0,reason='Stage1 GO fails. No four-plant or fresh source/plant/null generation or readability gate opened.'))
    f.clock('stage1_checkpoint')
def note():
    st=f.read(f.R/'STAGE1.json');table=[]
    for r in st['rows']:
        if r['control']:continue
        c=next(x for x in st['rows']if x['language']==r['language']and x['k']==r['k']and x['control'])
        table.append(f'|{r["language"].upper()}|{r["k"]}|CAPPED|{r["correct"]}|{r["peak_nodes"]}/{r["median_nodes"]:g}|{r["peak_set_size"]:,}|{r["largest_true_split_set"]-1:,}|{r["seconds"]:.3f}/{c["seconds"]:.3f}|CAPPED, identical|')
    elapsed=f.clock('report_before');st0=f.read(f.R/'STAGE0.json')
    text=f'''# ROWSETS — step1344, lane1

**No: lazy move sets alone do not recover eight missing moves at 29 cards with 253/1,027 letters supplied.** Both k8 searches lose the true card-name interpretation under width64 pruning before reaching any unknown plaintext. Readable synthetic continuations appear only in the supplied-move and k1/k3 correctness checks; no new readable passage, Eye access or recovery milestone results. Stage1 STOP; Stage2/3 SKIPPED_RULE, zero calls or certificates.

|Date|Step|Solver|Family version|Known letters needed|Budget|
|---|---|---|---|---|---|
|2026-11-17|1344|ROWSETSv1, lazy row domains, text/name beam64|L1249/A27,p29; supplied floor(29j/27) readers; names unknown|253/1027 plus oracle-fixed rows: k1/k3 certify; k8/14/26 fail; no new tracked quarter-known pass|300s k8;1200s k14/26;12600s total cap|

Stage0 **PASS**: nine exact tiny key-set comparisons, 5–7 cards/3–4 letters, unknown bijective names and0/1/2-cell prefixes, match all879,120 brute-force trials. Solution counts reproduce1343:2324/399/43,294/10/2,5678/313/53. Both full-size known keys round-trip all18 messages/2054 characters. The width-unlimited English k8 symbolic true-interpretation spine retains the true move tuple after every one of1027 emissions; all row alternatives in that interpretation are retained (other plaintext/name interpretations are not exhaustively enumerated in this diagnostic). Four k1/k3 cells certify1027/1027 with exact all-nine re-encryption; ENk1 is an unused-row control. The true-spine witness is diagnostic, not an unknown-key recovery certificate.

Each node retains one plaintext/name binding and a union of Cartesian row sets, preserving correlations between several unknown moves. Reads lazily query only the relevant card path; domains partition on queried transitions and equal final card outcomes reunite within one node. Boxes differing in one factor merge exactly. Thus tied move endpoints consume no text-beam slots. Row0 is identity; other rows are identity, a3-cycle or two disjoint swaps. The unchanged1322 score is64 per legal emission+20 per supplied match+conditional1–4gram LM; no extra preference ranks rows within a set. All1283/1343 inputs, nested missing subsets, seeds1343100/1343101 and no-repeat suffix shuffles are reused read-only. Actual ladder truth files monitor membership only; they never affect branching, scoring or selection. This is exposed development, not a blind gate.

|Language|Missing k|Result|Correct/1027|Peak/median retained nodes|Peak row set|Max tied competitors at read split|Seconds real/control|Shuffled control|
|---|---:|---|---:|---:|---:|---:|---:|---|
'''+ '\n'.join(table)+f'''

**Where truth is lost:** all candidate nodes have exactly the same score while the supplied prefix fixes their text. ENk8 first loses its true naming at emission49:1472 successor nodes compete for64 slots. FIk8 loses it at37:86 compete for64. Both true keys exist immediately before pruning, so this is a text/name tie-width failure, not an invalid row split or a language-score preference. The remaining retained paths later contradict known cells. ENk26 reaches29,008 correlated boxes within a retained node. A dead width-pruned frontier is CAPPED_BEAM, UNKNOWN for family exclusion, even when time remains.

Ranks are inclusive ties, with both denominators in [RANKS.tsv](../results/rowsets_1344_20261117/RANKS.tsv). At the largest ENk8 true-box split, the row is tied1–68,356 among78,562 raw rows and1–68,356 among68,356 reader-legal rows; FIk8 is1–756 among78,562 and1–756 among756 legal rows. These are conditional within-node domain ties, not independently scored rows or a uniform rank law. The other four cells have at most756 tied rows while truth remains retained. The earlier1343 k8 lookahead ranks with corrected reader-legal denominators are retained separately in RANK_DIAGNOSTIC.json.

All six shuffled controls are uncertified, but their operation counts, every retained frontier, output keys/text, peak sets and correlated-box counts equal their real partner exactly. All searches die inside unchanged supplied prefixes, so controls neither reach their changed suffixes nor leave larger sets/nodes at equal work. No readability or population null claim follows. Final diagnostic replay reproduces every initial selected key/text/score, operation count and node-count trajectory; added tie telemetry does not change search. Initial compile/loader prechecks and a median-report correction are preserved in INITIAL_PRECHECK/REPLAY, with no transition/key-set invariant failure.

Start2026-11-16T23:11:26Z; report at{elapsed:.1f} measured awake seconds on the no-sleep Mac. Initial free disk110.24GiB; every native launch≥6GiB. One native child at a time, each timed and reaped; new bulk/temp/cache only ignored`generated/ry1344/`. Independent push/pull replay verifies every selected partial emission; historical/AGENTS pins unchanged. No other-clone writes, prohibited job paths, Eye/private input, game/account/contact/settings or other-process access. Compact receipts and exact regeneration: [BULK_MANIFEST.json](../results/rowsets_1344_20261117/BULK_MANIFEST.json).

NEXT: {NEXT}
'''
    # Keep spacing readable while retaining compact numerical tables.
    for a,b in [('Stage0','Stage 0'),('Stage1','Stage 1'),('Stage2/3','Stage 2/3'),('width64','width 64'),('beam64','beam 64'),('all879','all 879'),('reproduce1343','reproduce 1343'),('all18','all 18'),('of1027','of 1027'),('certify1027','certify 1027'),('ENk','EN k'),('FIk','FI k'),('a3-cycle','a 3-cycle'),('Row0','Row 0'),('unchanged1322','unchanged 1322'),('is64','is 64'),('All1283/1343','All 1283/1343'),('seeds1343100','seeds 1343100'),('emission49','emission 49'),('at37','at 37'),(':1472',': 1472'),(':86',': 86'),('for64','for 64'),('reaches29','reaches 29'),('tied1–','tied 1–'),('is1–','is 1–'),('among78','among 78'),('among68','among 68'),('among756','among 756'),('most756','most 756'),('earlier1343','earlier 1343'),('Start2026','Start 2026'),('disk110','disk 110'),('ignored`','ignored `'),('and0/1/2','and 0/1/2'),('and1–','and 1–'),('at{','at {')]:text=text.replace(a,b)
    text=text.replace('report at'+str(round(elapsed,1)), 'report at '+str(round(elapsed,1)))
    text=text.replace('The true-spine witness is diagnostic,', 'With no cross-node pruning, that spine constructively establishes membership in the unlimited tree. The true-spine witness is diagnostic,')
    (f.ROOT/'notes/ROWSETS_20261117.md').write_text(text)
def ledger():
    p=f.ROOT/'notes/IDEAS.md';text=p.read_text();folded=[]
    for pending in sorted((f.ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        body=pending.read_text();sha=hashlib.sha256(pending.read_bytes()).hexdigest();marker=f'<!-- FOLDED1344 {pending.relative_to(f.ROOT)} {sha} -->'
        if marker not in text:text+='\n\n'+marker+'\n'+body.rstrip()+'\n'
        folded.append(dict(path=str(pending.relative_to(f.ROOT)),sha256=sha));pending.unlink()
    summary='''<!-- BEGIN_DAILY_STEP1344 -->
## Daily summary — November 17, 2026, step1344

We built a practice-puzzle search that keeps indistinguishable letter moves together until a card read separates them.
It matched every small-puzzle key and reproduced all four easier English and Finnish answers.
With eight moves missing, it returned only84 English and117 Finnish letters, all already supplied.
The correct move choices survived inside sets, but too many equally scored card-name choices filled the64 available paths.
The real puzzle stayed untouched, larger recovery stages stopped under the rule, and the next useful task is to keep tied card names together too.
<!-- END_DAILY_STEP1344 -->

'''.replace('only84','only 84').replace('and117','and 117').replace('the64','the 64')
    if '<!-- BEGIN_DAILY_STEP1344 -->'not in text:text=summary+text
    if '<!-- BEGIN_ROWSETS_1344 -->'not in text:text+='''
<!-- BEGIN_ROWSETS_1344 -->
### ROWSETS — step1344

|Date / Tier1 / ID|Hypothesis, expected observation and test|Result and numerical scope|
|---|---|---|
|2026-11-17 /1344-CORRECT|Lazy correlated move sets preserve the exact unknown-name reset-card puzzle keys.|PASS:9 tiny sets/879120 brute trials;18 known-key messages/2054 chars; unpruned true-interpretation k8 spine1027 events;4/4 k1/k3 exact certificates. [Report](ROWSETS_20261117.md).|
|2026-11-17 /1344-POWER|Grouping tied moves into one node lets beam64 certify both k8 quarter-known plants.|UNCLEAR / STOP: k8 EN84/FI117 correct emitted, k14 EN87/FI117, k26 EN68/FI75;0/6 ladder certificates. Truth survives before pruning at events49/37, then equal-score name nodes exceed64. Caps UNKNOWN for exclusion.|
|2026-11-17 /1344-CONTROL|Prefix-preserving shuffled suffixes leave more unresolved sets/nodes at equal work.|NOTHING for GO:0/6 control certificates; all6 real/control search trajectories identical, none reaches shuffled suffix. Conditional true-domain ranks1..68356/68356 legal or1..756/756 legal are full ties; raw78562 denominator is also recorded. Stage2/fresh0calls, no Eye or owner-gate credit.|

Tracked row:2026-11-17/1344;ROWSETSv1,L1249,p29,A27,readers supplied,names unknown;253/1027 supplied plus oracle fixed rows;300s k8/1200s k14/26;Stage1STOP,tracked25% frontier unchanged.

NEXT: '''+NEXT+'''
<!-- END_ROWSETS_1344 -->
'''
    p.write_text(text);f.dump('LEDGER_FOLD',dict(count=len(folded),rows=folded))
    p=f.ROOT/'data/research-map.json';data=f.read(p);node=next(n for n in data['nodes']if n['id']=='deck-shuffles')
    if not any(e['path']=='notes/ROWSETS_20261117.md'for e in node['evidence']):
        node['evidence'].append(dict(label='ROWSETS1344 correlated row sets and naming-tie failure',path='notes/ROWSETS_20261117.md'))
        node['observed']+=' Step1344 ROWSETS:9 exact tiny key sets/879120 brute trials;4/4 k1/k3 certificates; k8 EN84/FI117, k14 EN87/FI117, k26 EN68/FI75,0/6 ladder certificates. Move ties remain grouped but equal-score name bindings lose truth at events49/37. Six shuffled controls have identical search work/frontiers before changed suffixes;Stage2/fresh0calls.'
        node['limits']+=' Step1344 is exposed p29 synthetic development, not a fresh gate or family exclusion. Conditional row ranks are ties over reader-legal domains; raw78562 ranks are not a uniform null law. True-spine width0 diagnostics do not enumerate other plaintext/name branches.'
        node['next']=NEXT
        p.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
def manifest():
    files=[f.pin(p)for p in sorted(f.G.rglob('*'))if p.is_file()]
    f.dump('BULK_MANIFEST',dict(files=files,bytes=sum(p['bytes']for p in files),sources=[f.pin(f.ROOT/p)for p in ('scripts/ry1344_search.cpp','scripts/ry1344_run.py','scripts/ry1344_finish.py')],dependencies='macOS Apple Silicon clang++ C++17; Python3.12 standard library; pinned read-only1343 tiny/shuffle files and1322 plants/LM tables',regeneration=['python scripts/ry1344_run.py setup','python scripts/ry1344_run.py tiny','python scripts/ry1344_run.py stage0','python scripts/ry1344_run.py prepare','for k in 8 14 26; do cap=1200; [ "$k" = 8 ] && cap=300; for la in en fi; do python scripts/ry1344_run.py cell "$la" "$k" "$cap" monitor; python scripts/ry1344_run.py cell "$la" "$k" "$cap" control monitor; done; done','python scripts/ry1344_finish.py'],seeds=dict(en=1343100,fi=1343101,nulls='Exact read-only1343 copies seeded1343900/1343901'),note='Use /Users/vycdev/eyeloop/venv/bin/python and a newly recorded START for later owner-authorized regeneration. Initial precheck and pre-telemetry outputs are historical exclusions in ignored tmp; final regeneration does not require them.'))
if __name__=='__main__':
    replay();note();ledger();manifest();f.clock('closeout_checkpoint')
