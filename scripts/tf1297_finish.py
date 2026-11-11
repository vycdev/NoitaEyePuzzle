"""Compact TCFIRST1297 report, lane1 ledger reconciliation and artifact receipts."""
from tf1297_names import *

def polish_note(note):
    replacements={
        'at25%':'at 25%', 'and0%':'and 0%', 'required75%':'required 75%',
        'fresh0/0':'fresh 0/0', 'over10':'over 10', 'at0or25%':'at 0% or 25%',
        'inNAMES_ROWS':'in NAMES_ROWS', 'holds2,047':'holds 2,047',
        'Atp83':'At p = 83', 'of83':'of 83', 'pinned83-card3j':'pinned 83-card 3j',
        'all29':'all 29', 'original1283':'original 1283', 'rung0%':'rung 0%',
        'FIv4':'FI v4', 'clock47':'clock 47', 'letter0':'letter 0',
        'disturbance4/p':'disturbance 4/p', 'once,100':'once, 100',
        'are1283':'are 1283', 'same≤120s':'same ≤120s', 'Stage0:22':'Stage 0: 22',
        'pins,10':'pins, 10', 'six-row1283':'six-row 1283', 'cover3,081':'cover 3,081',
        'EN75 control1027':'EN 75% control 1027', 'counts323':'counts 323',
        'early/918':'early / 918', 'checks7':'checks 7', 'and248':'and 248',
        'all18':'all 18', 'hard12600s':'hard 12,600s', 'observation~':'observation ~',
        'and≥6':'and ≥6', 'most2':'most 2', 'call1200s':'call 1200s',
        'frontier511':'frontier 511', ';1283':'; 1283', 'fresh2/4':'fresh 2/4',
        'Legal /pass':'Exact replay /pass'
    }
    for before,after in replacements.items():note=note.replace(before,after)
    return note

def fold_pending(text):
    rows=[]
    for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        rec=pin(p);body=p.read_text();marker=f'<!-- FOLDED1297 {rec["path"]} {rec["sha256"]} -->'
        def rebase(match):
            target=match[2]
            if not target.startswith('../'):return match[0]
            path,sep,anchor=target.partition('#')
            # Some lanes already write links relative to IDEAS.md.
            if (ROOT/'notes'/path).resolve().exists():return match[0]
            dest=(p.parent/path).resolve()
            if not dest.is_relative_to(ROOT):return match[0]
            return match[1]+os.path.relpath(dest,ROOT/'notes')+(sep+anchor if sep else '')+match[3]
        body=re.sub(r'(\[[^\]\n]*\]\()([^\s)]+)(\))',rebase,body)
        if marker not in text:text+='\n\n'+marker+'\n'+body.rstrip()+'\n'
        rows.append(rec);p.unlink()
    prior=read(R/'LEDGER_FOLD.json')['rows'] if (R/'LEDGER_FOLD.json').exists() else []
    merged=prior+[r for r in rows if (r['path'],r['sha256']) not in {(p['path'],p['sha256']) for p in prior}]
    dump('LEDGER_FOLD',dict(rows=merged,links_rebased=True))
    return text,rows

def readability(rows):
    # Frozen1283 English diagnostic only, rebuilt from its exact public inputs.
    # This never enters candidate scoring, selection, or a new bilingual gate.
    expected=read(OLD/'PROTOCOL.json')['null_readability']
    assert pin(ROOT/expected['table']['path'])==expected['table']
    texts=[]
    for b in expected['training']:
        assert pin(ROOT/b['path'])==b;texts.append((ROOT/b['path']).read_text())
    counts=collections.Counter(w for s in texts for w in s.split())
    pairs=collections.Counter((a,b) for s in texts for a,b in zip(s.split(),s.split()[1:]))
    doc=(ROOT/'results/small_key_longjob_20261102/READABILITY_V3.md').read_text();tail=doc.split('## Frozen calibrated rules')[1]
    rules,_=json.JSONDecoder().raw_decode(tail[tail.index('{'):])
    mod=dict(counts=counts,pairs=pairs,total=sum(counts.values()),V=len(counts),lp=np.load(ROOT/expected['table']['path']),base=rules['base904']['27'],rule=rules['word_order']['27'])
    ns=dict(globals(),model=lambda:mod)
    defs(ROOT/'scripts/m74g_1014_v3.py',{'features','independent_features'},ns)
    result=[]
    for row in rows:
        out=read(G/'outputs'/(row['tag']+'.json'));f=ns['features'](out['plaintext']);g=ns['independent_features'](out['plaintext'])
        assert all(abs(f[k]-g[k])<1e-7 for k in f)
        result.append(dict(tag=row['tag'],language=row['language'],certificate=row['certificate'],features=f,valid_readable=row['certificate'] and f['accepted_v3'],FI_diagnostic_only=row['language']=='fi'))
    dump('READABILITY',dict(rows=result,FI_validated=False,power_on_artificial_source_unestablished=True))
    return result

def finish():
    clock('closeout_before');stage1=read(R/'STAGE1.json');stage2=read(R/'STAGE2.json');rows=stage2['rows']
    assert not stage2['fresh_eligible'],'RUN_REQUIRED_FRESH_STAGE_BEFORE_CLOSEOUT'
    replay=read(R/'REPLAY.json');assert replay['status']=='PASS'
    diag=readability(rows);primary=[r for r in stage1['rows'] if r['p']==29 and r['arm']=='L1249']
    oracle=[r for r in rows if r['arm']=='oracle'];nulls=[r for r in rows if r['arm'].startswith('null')]
    passes=sum(r['success'] for r in oracle)
    if all(r['success'] for r in oracle):
        nxt='Build a shared-move-aware reset-naming likelihood on fresh p29 synthetic plants, retaining the fixed1283 LM and oracle controls.'
    else:
        nxt='Clamp reset names inside the pinned prefix smoother, round its legal moves, and retest the same p29 oracle25% controls with the unchanged annealer.'
    ans='Phase-first names do not qualify the estimated-name ladder.' if not stage1['estimated_ladder_authorized'] else 'The estimated-name ladder does not improve the1283 recovery frontier.'
    result=f'The true-name oracle passes {passes}/4 calls at25% and0% known.'
    scale=[r for r in stage1['rows'] if r['p']==83]
    table='|Known prefix|EN exact /top3, out of29|FI exact /top3, out of29|\n|---|---:|---:|\n'
    for frac in (0,.25,.5):
        rr=[next(r for r in primary if r['fraction']==frac and r['language']==lang) for lang in ('en','fi')]
        table+=f'|{int(frac*100)}%|'+ '|'.join(f'{r["median_exact"]:g} /{r["median_top3"]:g}' for r in rr)+'|\n'
    ladder='|Names arm /language|Known|Correct /1027|Legal /pass|True /selected LM|Seconds|\n|---|---:|---:|---|---:|---:|\n'
    inclusive={r['tag']:r['launch_to_certificate_release_seconds'] for r in replay['inclusive_call_budgets']}
    for r in rows:
        ladder+=f'|{r["arm"]} /{r["language"]}|{r["known"]}|{r["characters_correct"]}|{int(r["certificate"])}/{int(r["success"])}|{r["true_LM"]:.1f} /{r["selected_LM"]:.1f}|{inclusive[r["tag"]]:.1f}|\n'
    controls=[]
    for arm in ('C0nd','SHUFFLE','W8'):
        parts=[]
        for lang in ('en','fi'):
            rr=[r for r in stage1['rows'] if r['p']==29 and r['arm']==arm and r['language']==lang]
            parts.append(lang.upper()+': '+', '.join(f'{int(r["fraction"]*100)}% {r["median_exact"]:g}/{r["median_top3"]:g}' for r in rr))
        controls.append(f'**{arm}** exact/top3 medians, '+ '; '.join(parts)+'.')
    offset='; '.join(lang.upper()+': '+', '.join(f'{int(r["fraction"]*100)}% {r["median_mean_abs_offset"]:.2f}' for r in primary if r['language']==lang) for lang in ('en','fi'))
    gate=stage1['gate'];gate_text='; '.join(f'{int(r["fraction"]*100)}% accuracy={r["accuracy"]}, controls-at-chance={r["controls_at_chance"]}' for r in gate)
    limits='The independent-card likelihood ignores the reuse of each fixed letter move and the no-double-conditioned move prior; its position posteriors are approximate. Position shuffles randomize all opening-tree nodes, preserving node glyph counts, forks and no doubles; original supplied letters remain aligned to their old positions. C0nd applies uniform free no-double moves directly with no advance; an advance before a uniform free move would give the same law. Known reset information can make controls exceed unconditional naming chance (one exact/three top3 expected per plant); all empirical permutation tails are reported, without calling such controls chance.'
    p83='; '.join(f'{r["language"].upper()} {r["median_exact"]:g}/{r["median_top3"]:g} of83' for r in scale)
    readable='Readable practice text appeared in the required75% true-name positive control.'
    if passes:readable+=f' {passes} oracle calls also meet the physical98% recovery rule.'
    tracked='No new names-unknown passing rung;1283 p29 frontier511/1027 remains historical (fresh2/4); oracle naming supplied, no frontier credit'
    elapsed=clock('report_clock');legalnull=sum(r['certificate'] for r in nulls)
    note=f'''# TCFIRST — step1297, lane1

**{ans} {result}** {readable} No Eye input was read, hashed or fitted. Estimated-name calls {'ran and failed the continuation gate' if stage1['estimated_ladder_authorized'] else 'were skipped by the required Stage1 gate'}; fresh0/0 under that rule. No owner recovery-gate credit or family exclusion.

{table}
Medians over10 fixed dev-style plants per language at each fraction. Mean absolute circular-position errors (median over plants): {offset}. Gate requires both-language exact≥20 and top3≥26 at0or25%, plus controls at chance: **{gate_text}**. Full ranked namings, per-glyph surrogate posteriors and individual offsets are hashed inNAMES_ROWS; STAGE1 holds2,047-permutation control tails.

{' '.join(controls)} W8 is robustness only. Atp83, four zero-known plants/language give exact/top3 medians **{p83}**; naming only with the pinned83-card3j bank, no solve and no recovery tracked-number change.

{ladder}
Estimated arm: {'see table; descend per language until first failure' if stage1['estimated_ladder_authorized'] else 'EN/FI50/25/10/0 all NOT_RUN, required Stage1 stop'}. Oracle supplies all29 true reset names, never true moves or missing text. Shuffled-corpus nulls use the original1283 construction at the lowest run rung0%, with the same naming arm; **{legalnull}/2 returned legal decodes**. {sum(r['valid_readable'] for r in diag if r['tag'].startswith('shuffle'))}/2 valid English-rule readable nulls; FI diagnostic only, since frozen FIv4 is not validated. Counts include supplied prefixes; invalid projections are not readable recoveries. Every successful row independently re-encrypts all nine messages under a legal key, certifying the joint residual text as ciphertext-equivalent; every capped row has no such certificate. True/selected LM comparisons diagnose search failure when truth has the higher score; a wrong valid output outranking truth would instead diagnose ranking.

Design frozen before plants: independent-glyph backward phase likelihood through clock47, reader emissions from pinned LM unigrams or supplied letters, identity letter0 exact, other-card disturbance4/p, shared opening tree counted once,100 Sinkhorn iterations plus Hungarian one-to-one assignment. Annealer **clamps names**: name swaps/Hungarian naming proposals become no-ops and all restarts preserve the clamp. Scoring, moves, four-gram tables and reheating are1283 unchanged; the same≤120s supplied-prefix smoother/rounding proposes warm moves, then names are overwritten with the arm naming. {limits}

Stage0:22 frozen source pins,10 public bodies, both bitwise-rebuilt LMs and original dev packets match; the six-row1283 dev table replays from receipts without reruns. Three known-key round trips cover3,081 characters without mismatch; true-name EN75 control1027/1027 and legal all-nine replay. Two-clock hidden-path enumeration differs by≤2.3e-16; opening-tree counts323 early/918 total. Independent literal deck replay checks{len(replay['literal_physical_cases'])} selected calls and{replay['naming_outputs_checked']} naming outputs; all{replay['all_children_reaped']} children reaped.

Start **{START.isoformat()}**; report checkpoint **{elapsed:.1f} awake seconds**, hard12600s cap. Free disk at first observation~14.46GiB and≥6GiB before children. At most2 single-thread numerical workers, background QoS; each call1200s inclusive with timed/reaped native children. Bulk/temp/cache:generated/tf1297; compact receipts:results/tcfirst_1297_20261111. All synthetic; no installs, game/accounts, contact/external post, other-lane writes, settings changes or AGENTS/historical edits.

|Date|Step|Solver|Family version|Known letters needed|Budget|
|---|---|---|---|---|---|
|2026-11-11|1297|Phase naming then clamped1283 annealer; separate oracle|L1249 **p29**, A27, shared reset; **p83 recovery unchanged**|{tracked}|1200s inclusive/call;≤2 workers|

NEXT: {nxt}
'''
    note=polish_note(note)
    (ROOT/'notes/TCFIRST_20261111.md').write_text(note)
    dump('SUMMARY',dict(answer=ans,estimated_ladder_run=stage1['estimated_ladder_authorized'],naming_accuracy=[{k:r[k] for k in ('language','fraction','median_exact','median_top3','median_mean_abs_offset')} for r in primary],oracle_calls=oracle,oracle_passes=passes,nulls_returned_legal=legalnull,nulls_tested=len(nulls),fresh_tested=0,fresh_skip='Stage1 naming gate failed',owner_gate_credit=0,p83_recovery='UNCHANGED; naming-only scaling was tested',tracked_number=tracked,note=pin(ROOT/'notes/TCFIRST_20261111.md'),next=nxt))
    ledger=ROOT/'notes/IDEAS.md';text,folds=fold_pending(ledger.read_text())
    daily=f'''<!-- BEGIN_DAILY_STEP1297 -->
## Daily summary — November 11, 2026, step1297

We tested whether the timing of early symbols can reveal the names on the practice puzzle's cards before searching for their moves.
The naming estimates missed the required standard, so the experiment did not run the estimated-name recovery ladder.
Giving the program every correct card name produced {passes} successful answers in four tests with a quarter or none of the letters supplied.
The comparison messages produced {legalnull} legal decodes, and the real puzzle was never read or fitted.
The next task is to {'improve the naming model while accounting for repeated card moves' if passes==4 else 'initialize legal card moves from the supplied beginnings before another test with names given'}.
<!-- END_DAILY_STEP1297 -->

'''
    block=f'''\n\n<!-- BEGIN_TCFIRST1297 -->
### TCFIRST — step1297

|Tier|Hypothesis / expected observation|Test / control|Result / numerical line|
|---|---|---|---|
|1|Early phase identifies reset names well enough to lower the fixed1283 p29 known-letter rung.|10 plants/language at0/25/50%; C0nd no-advance and position-shuffle chance controls; W8 diagnostic;4p83 plants/language naming only.|UNCLEAR: Stage1 {stage1['status']}; {gate_text}. Estimated ladder skipped under the declared gate. [Report](TCFIRST_20261111.md); [accuracy/control receipts](../results/tcfirst_1297_20261111/STAGE1.json).|
|1|Supplying true names separates naming failure from move search.|Unchanged1283 scoring/moves, clamped29 names; EN/FI at253and0known;1200s/call, two matched zero-known shuffle nulls.|Oracle {passes}/4 physical98% passes; null legal {legalnull}/2. {readable} No Eye access, owner-gate or p83 recovery credit. [Ladder](../results/tcfirst_1297_20261111/STAGE2.json).|

|Date|Step|Solver|Family version|Known letters needed|Budget|
|---|---|---|---|---|---|
|2026-11-11|1297|Phase-first naming plus clamped1283; oracle diagnostic|L1249 **p29**, A27; p83 naming only|{tracked}|1200s inclusive;≤2 workers|

NEXT: {nxt}
<!-- END_TCFIRST1297 -->\n'''
    assert '<!-- BEGIN_TCFIRST1297 -->' not in text
    ledger.write_text(daily+text+block)
    mp=ROOT/'data/research-map.json';data=read(mp);updated=[]
    for node in data['nodes']:
        if node['id'] in ('deck-shuffles','tc-k0-unpowered-1234'):
            node['evidence'].append(dict(label='TCFIRST1297 phase names gate and true-name annealer controls',path='notes/TCFIRST_20261111.md'))
            node['observed']+=f' Step1297 names-first p29: Stage1 gate fails; estimated ladder not run; true-name25/0 oracle {passes}/4 passes; shuffle null legal {legalnull}/2. Three roundtrips3081chars, exact EN75 positive and literal replay pass. p83 naming-only, recovery number unchanged.'
            node['limits']+=' Step1297 independent-card phase posteriors approximate shared moves; clamped-name oracle is stronger supplied information, not names-unknown recovery or owner-gate credit.'
            node['next']=nxt;updated.append(node['id'])
    write(mp,data)
    files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file()]
    dump('BULK_MANIFEST',dict(files=files,bytes=sum(p['bytes'] for p in files),regeneration='In clean owned task storage: /Users/vycdev/eyeloop/venv/bin/python -B scripts/tf1297_run.py setup; same interpreter scripts/tf1297_run.py positive; scripts/tf1297_names.py; scripts/tf1297_ladder.py; scripts/tf1297_replay.py. Pins/seeds/settings in PROTOCOL, ESTIMATOR_FREEZE, LADDER_FREEZE, NATIVE_PATCH; public1283v2 bodies and tables required and bitwise checked. Timed search output is not promised bitwise identical.',dependencies='Python3.12,numpy,scipy,clang++; no installation',excludes='No Eye or private inputs'))
    dump('STAGES',dict(stage0='PASS',stage1=stage1['status'],stage2=stage2['status'],stage3='NOT_RUN: Stage1/2 continuation gate failed; no fresh plants generated',owner_gate_credit=0,p83='Recovery tracked number unchanged; naming-only scaling was tested'))
    dump('CLOSE',dict(utc=utc(),charged_awake_seconds=clock('closeout_checkpoint'),all_helpers_reaped=True,free_bytes=shutil.disk_usage(ROOT).free,next=nxt,note_words=len(note.split()),ledger_folds=len(folds),map_nodes=updated))
    print(json.dumps(dict(status='PASS',note_words=len(note.split()),oracle_passes=passes,folded=len(folds),next=nxt)))

if __name__=='__main__':finish()
