"""Compact FIRSTUSE1343 replay, rank tables, ledger and preservation receipts."""
import sys
sys.dont_write_bytecode=True
import collections, hashlib, json, os, subprocess, time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import fu1343_run as f

NEXT='Test a joint two-row lookahead constraint at the first tied p29 first-use events, with unknown names and the same25% synthetic plants.'

def replay():
    f.clock('closeout_replay_before',True);s=f.read(f.R/'STAGE1.json');assert s['status']=='STOP';rows=[];characters=0
    for c in s['rows']:
        p=f.packet(c['language']);a=f.answer(c['language']);o=f.read(f.G/f'outputs/{c["tag"]}_search.json')
        assert f.metrics(p,o,a)['certificate']==c['certificate']
        assert f.metrics(p,o,a)['correct']==c['correct']
        assert f.legal(o['key'],p['n'],p['a'])
        # Independently push glyph locations; compare every actually emitted cell
        # with direct pull-based encryption. Partial output is never a certificate.
        pushes=[f.inverse([(v+1)%p['n']for v in t])for t in o['key']['T']]
        emitted=0
        for b,(ct,text) in enumerate(zip(p['ciphertext'],o['plaintext'])):
            deck=o['key']['q'][:];positions=f.inverse(deck)
            for t,x in enumerate(text):
                if x<0:assert all(v<0 for v in text[t:]);break
                assert deck[p['readers'][x]]==ct[t]and positions[ct[t]]==p['readers'][x]
                assert p['crib'][b][t]is None or p['crib'][b][t]==x
                deck=[deck[(v+1)%p['n']]for v in o['key']['T'][x]]
                positions=[pushes[x][v]for v in positions];assert positions==f.inverse(deck);emitted+=1
        assert emitted==o['depth'];characters+=emitted
        if c['certificate']:assert o['plaintext']==a['plaintext']and f.encrypt(o['plaintext'],o['key'],p['n'])==p['ciphertext']
        rows.append(dict(tag=c['tag'],characters=emitted,certificate=c['certificate'],correct=c['correct'],status=c['status']))
    nulls=[]
    for la in ('en','fi'):
        p=f.packet(la);q=f.read(f.G/f'inputs/{la}_null.json')
        for cr,old,new in zip(p['crib'],p['ciphertext'],q['ciphertext']):
            n=sum(x is not None for x in cr);assert old[:n]==new[:n]and collections.Counter(old[n:])==collections.Counter(new[n:])
            assert all(x!=y for x,y in zip(new,new[1:]))
        nulls.append(dict(language=la,prefix_unchanged=True,suffix_multisets_preserved=True,no_adjacent_repeat=True,full_null_decode=False))
    pins=f.read(f.R/'PINS.json')['inputs'];assert all(f.pin(f.ROOT/p['path'])==p for p in pins)
    assert f.pin(f.ROOT/'scripts/fu1343_search.cpp')==f.read(f.R/'PLAN.json')['solver']
    events=[json.loads(line)for line in (f.R/'CHILDREN.jsonl').read_text().splitlines()]
    active={};peak=0;launched=0
    for e in events:
        if e['event']=='launch':assert e['pid']not in active;active[e['pid']]=e;launched+=1;peak=max(peak,len(active))
        else:assert active.pop(e['pid'],None)is not None and e['reaped']and e['returncode']==0
    assert not active and peak<=2
    f.dump('REPLAY',dict(status='PASS',selected_rows=rows,physically_replayed_characters=characters,full_certificates=sum(r['certificate']for r in rows),null_structure=nulls,inherited_pins_unchanged=True,launches=launched,reaped=launched,peak_native_workers=peak,initial_reporting_error='An unused EN k1 letter caused an empty-median exception after all its children reaped; report now includes unused-row tie intervals.',superseded_prototype='INITIAL_GLOBAL_LOOKAHEAD.json preserves the excluded initial global-stop prototype; final v2 reran all correctness and ladder calls.'))
    f.clock('closeout_replay_checkpoint')

def ranktable():
    s=f.read(f.R/'STAGE1.json');header=['language','rung','k','letter','unused','event_emissions','legal_rows','real_low','real_high','real_mid','control_low','control_high','control_mid','real_live_rows','control_live_rows']
    out=['\t'.join(header)];paired=[]
    for c in s['rows']:
        real=c['ranks'][0]['rows'];control={r['letter']:r for r in c['ranks'][1]['rows']}
        for r in real:
            q=control[r['letter']]
            values=[c['language'],c['label'],c['k'],r['letter'],bool(r.get('unused')),r['clock_event'],r['legal_rows'],r['rank_low'],r['rank_high'],r['rank_mid'],q['rank_low'],q['rank_high'],q['rank_mid'],r['live_rows'],q['live_rows']]
            out.append('\t'.join('NA'if v is None else str(v)for v in values))
            paired.append(dict(language=c['language'],rung=c['label'],letter=r['letter'],unused=bool(r.get('unused')),same_rank_interval=(r['rank_low'],r['rank_high'])==(q['rank_low'],q['rank_high'])))
    (f.R/'RANKS.tsv').write_text('\n'.join(out)+'\n')
    f.dump('RANK_DIAGNOSTIC',dict(rows=len(paired),identical_real_control_intervals=sum(r['same_rank_interval']for r in paired),unused_rows=sum(r['unused']for r in paired),raw_catalogue=78562,reader_legal_counts=dict(row0=1,row14=68356,other_variable_rows=756),control_uniformity='NOT_ESTABLISHED: shared prefix constraints and structural reader filtering make ranks non-exchangeable over78562; tied/unused rows and most early intervals have identical real/control ranks. No uniform-null credit.',paired=paired))

def note():
    s=f.read(f.R/'STAGE1.json');st0=f.read(f.R/'STAGE0.json');replay=f.read(f.R/'REPLAY.json');plan=f.read(f.R/'PLAN.json')
    table=[]
    for c in sorted(s['rows'],key=lambda x:(['1','3','8','absent','26'].index(x['label']),x['language'])):
        label=str(c['k'])+(' prefix-unused'if c['label']=='absent'else'')
        result='1027/1027 certified'if c['certificate']else f'CAPPED beam; {c["correct"]}/1027'
        table.append(f'|{c["language"].upper()}|{label}|{c["median_real"]:g} / {c["median_control"]:g}|{result}|{c["seconds"]:.3f}|')
    elapsed=f.clock('report_before');total=sum(r['brute_trials']for r in st0['tiny']['rows'])
    text=f'''# FIRSTUSE — step1343, lane1

**STOP: per-message first-use lookahead does not recover the eight-missing-row plants at width64.** Readable synthetic continuations appeared only in the six easier ladder cells and the supplied-move controls. EN/FI k8 return97/143 correct emitted characters, with no complete key; all26 missing returns50/73. No Eye input read/hash/fit, new source cohort, or owner-gate credit.

Stage0 **PASS**. Nine exact tiny key-set comparisons (5–7 cards,3–4 letters, unknown bijective names,0/1/2 supplied prefix cells per body) equal independent brute force: {total:,} key trials; solution counts2324/399/43,294/10/2,5678/313/53. The five-card cases leave both variable moves unknown; six/seven-card cases leave one unknown. Unused moves and free name completions are included. All18 full-size known-key messages round-trip (2054 characters); the true EN/FI paths remain legal through24/18 used-row decisions and all1027 emissions each. True moves with25% supplied and no names reproduce1322 exactly: **1027/1027,29/29 names, exact nine-message replay in both languages**; LM scores agree with the inherited decoder and independent Python sum.

The exact tree uses L1249/A27,p29, supplied readers and shared injective names. Each reset body advances to its own next unknown move; blocked moves are chosen by earliest message clock, then body. Unbound glyphs retain1322 name choices; after binding, glyph position uniquely determines a letter. Every first-use split enumerates the78562 raw endpoints, rejecting reader-incompatible rows before lookahead. Row0 is identity; row14 has68356 reader-legal choices and each other variable row756. The bounded pilot retains64 paths by unchanged1322 score:64 per legal emission+20 per supplied match+conditional1–4gram LM. Hard prefix/name/reader clashes reject a path. Exactness refers to transitions and the unpruned tiny tree; full-size width pruning is heuristic.

|Language|Missing rows k|Median true-row rank: real / shuffled|Returned result|Beam seconds|
|---|---|---|---|---:|
{chr(10).join(table)}

Ranks use inclusive tie intervals and their midpoints, against78562 raw endpoints; per-letter intervals are in[RANKS.tsv](../results/firstuse_1343_20261116/RANKS.tsv). Diagnostics follow the oracle true path with earlier missing rows restored, and change only the candidate continuation to shuffled suffix glyphs for controls. They are not recovery calls. The suffix shuffle preserves each body’s glyph multiset and no-repeat rule, including its unchanged prefix boundary. The inherited “25%” packet actually supplies253/1027 cells. Nested missing-row subsets use seeds1343100/1343101; no names are supplied.

Unused rows are included as full reader-legal ties: EN has2 entirely unused letters; FI8. Thus EN k1 changes no observed move, EN/FI prefix-unused rungs involve only1/0 used rows. Their certificates do not establish move-search power. The shuffled control does **not** establish the required uniform rank law: structural filtering alone puts a756-way tied median at378.5, already inside the nominal raw top1%. Most early ranks use shared-prefix evidence; real/control intervals can match exactly. At k8, the first true-row tie still spans well beyond64 candidates. No null readability or population error-rate claim follows from these conditional rank probes.

The GO conjunction fails because neither k8 cell certifies; FI’s control median also lies in the nominal top1%. **Stage2 and Stage3: SKIPPED_RULE,0 calls/0 certificates**; the four-plant1309 comparison, fresh FREEZE and fresh null/readability test are therefore not opened. CAPPED_BEAM means the retained finite-width frontier died after pruning, not an exhaustive rejection of any puzzle family. Six lower-rung certificates independently re-encrypt all6162 total characters exactly; all residuals are zero. Physical push/pull replay also checks every partial emission ({replay['physically_replayed_characters']} characters total).

|Date|Step|Solver|Family version|Known letters needed|Budget|
|---|---|---|---|---|---|
|2026-11-16|1343|FIRSTUSEv2 per-message first-use tree/beam64|L1249,A27,p29; readers supplied,names unknown|253/1027 supplied plus oracle fixed rows: k1/k3/prefix-unused certify; k8/all26 fail; no new tracked25% recovery|300s k1/3/8;1200s prefix-unused/all;12600s total cap|

Start2026-11-16T22:50:17Z; report checkpoint{elapsed:.1f} measured awake seconds. Initial free disk110.6GiB; every launch≥6GiB. One computational native child at a time, all timed/reaped; new bulk/temp/cache only`generated/fu1343/`. Inherited pins and AGENTS preserved; no writes to other lanes or prohibited job paths. An initial global-stop prototype was corrected before this final verdict; its excluded results remain in INITIAL_GLOBAL_LOOKAHEAD.json and ignored v1 storage. The unused-letter reporting exception is recorded in REPLAY.json. Compact receipts and exact regeneration:[manifest](../results/firstuse_1343_20261116/BULK_MANIFEST.json).

NEXT: {NEXT}
'''
    for old,new in [('Stage0','Stage 0'),('Stage2','Stage 2'),('Stage3','Stage 3'),('width64','width 64'),('all26','all 26'),('All18','All 18'),('all1027','all 1,027'),('through24/18','through 24/18'),('reproduce1322','reproduce 1322'),('names reproduce','names reproduce'),('with25%','with 25%'),('retain1322','retain 1322'),('the78562','the 78,562'),('against78562','against 78,562'),('has68356','has 68,356'),('row756','row 756'),('Row0','Row 0'),('row14','row 14'),('retains64','retains 64'),('unchanged1322','unchanged 1322'),('a756','a 756'),('beyond64','beyond 64'),('top1%','top 1%'),('supplies253','supplies 253'),('use seeds1343100','use seeds 1343100'),('has2','has 2'),('FI8.','FI 8.'),('only1/0','only 1/0'),('all6162','all 6,162'),('four-plant1309','four-plant 1309'),('tracked25%','tracked 25%'),('Start2026','Start 2026'),('checkpoint{','checkpoint {'),('disk110.6','disk 110.6'),('only`','only `'),('are in[','are in ['),('regeneration:[','regeneration: ['),('same25%','same 25%')]:
        text=text.replace(old,new)
    (f.ROOT/'notes/FIRSTUSE_20261116.md').write_text(text)

def ledger():
    ledger=f.ROOT/'notes/IDEAS.md';text=ledger.read_text();folded=[]
    for p in sorted((f.ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        body=p.read_text();sha=hashlib.sha256(p.read_bytes()).hexdigest();marker=f'<!-- FOLDED1343 {p.relative_to(f.ROOT)} {sha} -->'
        if marker not in text:text+='\n\n'+marker+'\n'+body.rstrip()+'\n'
        folded.append(dict(path=str(p.relative_to(f.ROOT)),sha256=sha));p.unlink()
    summary='''<!-- BEGIN_DAILY_STEP1343 -->
## Daily summary — November 16, 2026, step1343

We built a practice-puzzle search that chooses a letter move at first use and advances each message until its next missing move.
The small tests matched every possible key, and the supplied correct moves read all 1,027 letters in both languages without card names.
The easier ladder tests produced six complete synthetic answers, but both eight-move tests lost every retained path.
Many early move choices stayed tied even after looking ahead, and the shuffled checks did not support the required rank test.
The real puzzle stayed untouched, the larger tests stopped under the rule, and the next useful task is to constrain two tied moves together.
<!-- END_DAILY_STEP1343 -->

'''
    if '<!-- BEGIN_DAILY_STEP1343 -->'not in text:text=summary+text
    if '<!-- BEGIN_FIRSTUSE_1343 -->'not in text:
        text+='''
<!-- BEGIN_FIRSTUSE_1343 -->
### FIRSTUSE — step1343

|Date / Tier1 / ID|Hypothesis, expected observation and test|Result and numerical scope|
|---|---|---|
|2026-11-16 /1343-CORRECT|First-use branching with unknown injective names preserves the exact reset-card puzzle keys.|PASS:9tiny complete key-set comparisons/879120brute keys;18messages/2054known-key characters;true paths24/18used rows;true-move25% no-name ceilings1027/1027both languages. [Report](FIRSTUSE_20261116.md).|
|2026-11-16 /1343-POWER|Per-message deterministic lookahead ranks moves well enough for a64-path beam to recover k8 at25% known.|UNCLEAR / STOP: k8 EN97/FI143correct,0/2certificates;all26 EN50/FI73,0/2. Six weaker ladder cells certify1027/1027; ENk1 and FIprefix-unused involve no used missing move. Width caps are UNKNOWN for exclusion.|
|2026-11-16 /1343-RANK|Real suffixes separate true move ranks from prefix-preserving no-repeat suffix shuffles.|NOTHING for GO: k8median midpoint EN4.5/14902.5,F I198.25/376real/control; ties and reader filtering invalidate a raw78562uniform-null interpretation. Full rank intervals retained;Stage2/fresh0/0,zero Eye or owner-gate credit.|

Tracked row:2026-11-16/1343;FIRSTUSEv2,L1249,p29,A27,names unknown,readers supplied;253/1027known plus fixed oracle rows;300s k1/3/8,1200s prefix-unused/all;Stage1STOP,tracked25% frontier unchanged.

NEXT: '''+NEXT+'''
<!-- END_FIRSTUSE_1343 -->
'''
    text=text.replace('F I198.25','FI198.25');ledger.write_text(text);f.dump('LEDGER_FOLD',dict(rows=folded,count=len(folded)))

def manifest():
    files=[f.pin(p)for p in sorted(f.G.rglob('*'))if p.is_file()]
    f.dump('BULK_MANIFEST',dict(files=files,bytes=sum(p['bytes']for p in files),dependencies='macOS clang++ C++17; Python3.12 standard library; inherited read-only1322 plants and pinned double1-4gram LM tables',regeneration=['/Users/vycdev/eyeloop/venv/bin/python scripts/fu1343_run.py stage0','/Users/vycdev/eyeloop/venv/bin/python scripts/fu1343_run.py prepare','for tag in en_k1 fi_k1 en_k3 fi_k3 en_k8 fi_k8 en_kabsent fi_kabsent en_k26 fi_k26; do /Users/vycdev/eyeloop/venv/bin/python scripts/fu1343_run.py cell "$tag"; done','/Users/vycdev/eyeloop/venv/bin/python scripts/fu1343_run.py stage1_finish','/Users/vycdev/eyeloop/venv/bin/python scripts/fu1343_finish.py'],seeds=dict(en_missing=1343100,fi_missing=1343101,en_null=1343900,fi_null=1343901,tiny_base=1343000),pins=f.read(f.R/'PINS.json')['inputs'],source=[f.pin(f.ROOT/p)for p in ('scripts/fu1343_search.cpp','scripts/fu1343_run.py','scripts/fu1343_finish.py')],note='The excluded v1 prototype and its receipts are preserved in ignored v1; final regeneration runs onlyv2. Source START hard deadline is historical; use a newly recorded start for a later explicitly authorized replay.'))

if __name__=='__main__':
    replay();ranktable();note();ledger();manifest();f.clock('closeout_checkpoint')
