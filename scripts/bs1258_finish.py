"""Input-only regeneration, exact replay, compact report and owned closeout."""
from bs1258_model import *
from bs1258_replay import replay


def main():
    clock('closeout_replay');f=read(R/'FREEZE1258.json')
    for x in f['code']:assert pin(ROOT/x['path'])==x
    for x in read(R/'SOURCE_PINS1258.json')['pins']:
        b=subprocess.check_output(['git','show',x['commit']+':'+x['path']]);assert sha(b)==x['sha256']
    generated=0;certified=0;grades=[]
    for name in ('k8','k16','Bonly','joint','cohort'):
        gp=R/('GRADE_'+name+'.json')
        if not gp.exists():continue
        g=read(gp);seal=read(R/('SEAL_'+name+'.json'));grades.append(g)
        for rec in seal['records']:
            for k in ('input','output','tables'):
                if rec.get(k):assert pin(ROOT/rec[k]['path'])==rec[k]
            d=read(ROOT/rec['input']['path']);tag=rec['tag'];lang='EN' if '_EN' in tag else 'FI'
            p,a=plant(lang,d['seed'],2)
            if tag.endswith('_shuffle'):
                text=[row[:] for row in p['crib']];rng=random.Random(d['seed']+700000)
                for row in text:rng.shuffle(row)
                p=dict(p,crib=text,copies=[])
            elif tag.endswith('_null'):p,_=matched_null(p,d['seed']+900000)
            assert p==d['packet'],tag
            assert d['B'] is None or d['B']==a['key']['B']
            assert all(row is None or row==a['key']['T'][j] for j,row in enumerate(d['fixed']))
            generated+=1;out=read(ROOT/rec['output']['path'])
            if out.get('key'):assert replay(p,out['key']);certified+=1
    children=[json.loads(s) for s in (R/'CHILDREN1258.jsonl').read_text().splitlines()] if (R/'CHILDREN1258.jsonl').exists() else []
    assert sorted((c['tag'],c['pid']) for c in children if c['event']=='start')==sorted((c['tag'],c['pid']) for c in children if c['event']=='reap')
    dump('FINAL_REPLAY1258',dict(utc=utc(),all_pass=True,regenerated_inputs=generated,certified_replays=certified,
        all_children_reaped=True,production_and_historical_pins_unchanged=True,command=PY+' -B scripts/bs1258_finish.py'))
    bulk=[pin(p) for p in sorted(G.rglob('*')) if p.is_file() and p.name!='.gitignore']
    dump('BULK_MANIFEST1258',dict(utc=utc(),files=bulk,total_bytes=sum(v['bytes'] for v in bulk),
        regenerate='Public source URLs and body/raw hashes: SOURCES1258. Stage0: python -B scripts/bs1258_stage0.py. Controls: bs1258_controls.py and bs1258_audit.py. Production: bs1258_campaign.py. Run into a new task-owned copy of the bookkeeping paths to preserve retained outputs. Seeds, settings and strict caps are frozen in CONVERTER_FREEZE1258/FREEZE1258 and in each input. Input-only regeneration and certificate audit: bs1258_finish.py.',
        dependencies=read(R/'RUNTIME1258.json')['versions']))
    controls=read(R/'CONTROLS1258.json');old=read(R/'OLD1258.json');tiny=read(R/'TINY1258.json')
    stop=read(R/'STOP1258.json') if (R/'STOP1258.json').exists() else dict(stage='cohort complete',reason='See conditional cohort receipt.')
    lines=[];ledger=[]
    for g in grades:
        name=g['name'];ps=[x for x in g['grades'] if x['kind']=='plant'];cs=[x for x in g['grades'] if x['kind']=='control']
        def moved(xs):
            good=sum(x['accuracy'].get('moved_correct',0) for x in xs);tot=sum(x['accuracy'].get('moved_rows',0) for x in xs)
            return f'{good}/{tot}' if tot else '— (supplied)'
        def brow(xs):return (', '.join(str(x['accuracy'].get('B_correct','?'))+'/83' for x in xs)+(' (supplied)' if g['supplied']['B'] else '')) if xs else '—'
        times=', '.join(f"{x['seconds']:.1f}" for x in g['grades'])
        lines.append(f"|{name}|{moved(ps)}; {moved(cs)}|{brow(ps)}; {brow(cs)}|{g['certified_plants']}/{len(ps)}; {g['certified_controls']}/{len(g['grades'])-len(ps)}|{times}|")
        ledger.append(f"|2026-11-10|1258 {name}|Joint soft tables; Hungarian/top-3 beam/CDCL|All 1,027 text characters, card names/readers and B supplied; s=2, {g['supplied']['unknown_swaps']} swaps unknown, 19 others supplied|Exact plant replay {g['certified_plants']}/{len(ps)}, controls {g['certified_controls']}/{len(cs)}; moved rows: plants {moved(ps)}, controls {moved(cs)}|UNCLEAR: engineering only after failed integration check; no ladder or owner-gate credit|")
    b=next((g for g in grades if g['name']=='Bonly'),None)
    if stop['stage'].startswith('Stage1'):
        ir=read(R/'INTEGRATION_REPLAY1258.json');failed=ir['rows'][-1]
        answer='Qualification failed: on the unique-solution 8-card case with swaps supplied, the fitted unknown B table gets only 5/8 rows right and neither of its top two assignments re-encrypts. The required Stage 1 stop leaves the full-size unknown-B question untested.'
        nxt='Integrate fitted-table end-to-end checks into the shared preflight harness, with the failed 8-card case as a mandatory regression.'
    elif b and not b['passed2']:
        answer=f"The frozen global soft pass did not recover an unknown shared B: swaps-supplied Stage 3(a) certified {b['certified_plants']}/2 fresh plants."
        bm=[x['accuracy'].get('B_top1',0) for x in b['grades'] if x['kind']=='plant']
        if max(bm,default=0)>=.9:
            nxt='Test exact completion of the high-accuracy shared-base rows on fresh synthetic decks with swaps supplied, using retractable row assumptions.'
        else:
            nxt='Test a different low-parameter deck family with the same full-size known-text synthetic and shuffled-text controls; retire the consecutive B T_a search series.'
    elif stop['stage']=='Stage2k8':
        answer='The factorized soft pass failed the fresh B-supplied k=8 moved-row signal check on both plants; the required stop prevents an unknown-B test.'
        nxt='Compare a different low-parameter deck action family on fresh known-text synthetic controls; stop the consecutive B T_a series.'
    else:
        answer=f"BASESOFT reached {stop['stage']}; exact fresh certificates and control results are below."
        nxt='Use the strongest certified synthetic component in a fresh frozen four-plant/two-null unknown-text recovery benchmark.'
    anatomy=''
    if stop['stage'].startswith('Stage1'):
        anatomy='The tiny B failure is overconfident: wrong rows 1, 2 and 6 have confidence .9910/.9614/.9607 and are touched by 38/57/48 of the 75 observations. No row has normalized entropy ≥.95. Exact enumeration has one legal solution; mean-row B total variation is .369574. The best/second Hungarian assignments have 5/8 and 6/8 correct rows, respectively, and both fail exact replay. Fixed-B CDCL cannot repair B. These are tiny development diagnostics, with no fresh-control claim.'
    if b:
        aa=[]
        for x in b['grades']:
            if x['kind']!='plant' or 'anatomy' not in x:continue
            ar=x['anatomy']['B_rows'];flat=[r for r in ar if r['normalized_entropy']>=.95];wrong=[r for r in ar if not r['correct']]
            aa.append(f"{x['tag']}: {len(flat)}/83 rows have normalized entropy ≥.95; {len(wrong)} wrong top rows; {x['anatomy']['untouched_rows']} rows untouched by planted backward paths. Flat-row observation touches range {min((r['observations_touching'] for r in flat),default=0)}–{max((r['observations_touching'] for r in flat),default=0)}.")
        anatomy=' '.join(aa)+' Full 83-row confidence, entropy, margin and touch counts are in GRADE_Bonly; path-touch counts are correlated diagnostics.'
    elapsed=clock('report_before_write')
    tv='; '.join(f"{r['n']}-card {r['mode']}: B {r['B_mean_row_TV']:.4f}, swap {r['swap_mean_row_TV']:.4f}" for r in tiny['rows'])
    rr=read(R/'RESERVATION_CLOSEOUT1258.json') if (R/'RESERVATION_CLOSEOUT1258.json').exists() else read(R/'RESERVATION_RECHECK1258.json')
    text=f'''# BASESOFT — step 1258, lane 2

**{answer}** No new readable text was recovered: all trials supplied the whole text. No Eye input was read, hashed or fitted. The owner’s 98% plus proven-equivalence gate receives zero credit; heuristic failure does not exclude the family.

Start {START.isoformat()}; 3.5-hour deadline {DEADLINE.isoformat()}; report checkpoint {elapsed:.1f} awake seconds, conservatively charging UTC elapsed on this nonsleeping Mac. Each call uses one computing child, with numerical thread limits set to one; all launched children were reaped. NOVELTY/source reservations were pushed before plants, converter freeze before control plants, and production freeze after the initial isolated checks. Commit history and SHA-256 pins are in the receipts.

The inherited 1250/1253/1255 model is unchanged: 83-card reset deck, A27 folded source, readers 3a, emit D(r_a), then pull D[B[T_a]], support(T_a)≤2; plants use exactly one swap. Names/q and the read bank are supplied. Text uses the pinned S3 copies and nine lengths totaling 1,027. The soft method extends the 1254 projected forward/backward smoother with an 83×83 shared Sinkhorn table and per-letter mixtures over identity or a single swap. B-supplied runs take 60 dense-row warm passes before joint legal-mixture projection; unknown B starts from noisy uniform rows. These are heuristic EM surrogates, not exact posterior marginals.

Conversion is frozen: log-weight Hungarian assignment and exact second-best assignment by edge exclusion; best-first 512-state beam over each letter’s top three swaps/identity and the two B assignments; then inherited fixed-B CDCL with retractable whole-swap assumptions, dropping the least confident on UNSAT. Exact endpoint, physical, encode and decode replay decides legal-key success. Equivalent legal factorizations count; raw planted B agreement is only diagnostic in the joint rung. Stage 2 uses 300 seconds inclusive (≤150 soft); Stage 3 uses 600 seconds (≤300 soft, ≤300 CDCL/conversion). Whole within-body text shuffles keep ciphertext, names, disclosed moves and lengths; grades use identical planted-path masks. Each rung’s tables/outputs were sealed before grading; this is procedural separation, not OS blinding.

Initial isolated checks pass **10/10** known-key round trips (**10,270** characters), **2/2** faults, four exact posterior comparisons, and eight assumption-retraction checks. Hungarian scores equal brute force. The converter check fed **exact census marginals**, an insufficient integration test; this was recognized only after fresh k=8 calls had started. The stricter fitted-table check passes the 6/7-card supplied-B cases, then fails 8-card unknown-B; its fourth case is not run. This supersedes earlier all-pass eligibility wording, preserved historically. Mean-row TV gaps (B, swap): {tv}. Two old supplied-B k=8 plants rank **22/22 moved rows** correctly. Twenty-four inherited functions retain identical ASTs.

|Rung|Moved top-1 plants; controls|B top-1 plants; controls|Certified plants; controls/nulls|Inclusive seconds, plant/control order|
|---|---|---|---|---|
{chr(10).join(lines)}

The completed k=8 calls above are **engineering-only**, not an eligible ladder rung. Their controls conflict with 9/9 and 8/9 known reset emissions; exact rejection supplies no unknown-text gate credit. A numpy-scalar JSON fault prevented the production grade receipt; a separate closeout adapter grades the sealed unchanged outputs. **Stop: {stop['stage']}.** k=16, full-size unknown B, sealed cohort and L100 were not run under the mandatory failed-check rule. {anatomy}

New works: English *The old Stanfield house* (PG75576), *Footprints* (PG75577); Finnish Wikisource *Vangit*, *Puujalka soturi*. Exact IDs/titles and linked PG/Runeberg aliases pass {len(rr['files'])} committed-reservation metadata checks, including 1256. {rr['missing1257']} No stronger author/collection independence claim. Input-only regeneration and independent replay pass **{generated}** fresh inputs and **{certified}** returned keys; historical and frozen hashes remain intact. Compact receipts and bulk hashes: `results/basesoft_1258_20261110/`; bulk: ignored `generated/bs1258/`. Run `~/eyeloop/venv/bin/python -B scripts/bs1258_finish.py` to repeat the input/certificate audit. Runtime receipt records the corrected ownership labels, filename-inventory scope and removal of three incidental task pyc files. No private fixture, game/account access, external post, installation, other-process intervention or settings change occurred. Shared ledgers/maps/AGENTS were not edited.

|Date|Step|Solver|Version|Known letters needed|Budget|
|---|---|---|---|---|---|
|2026-11-10|1258|Factorized global soft pass + Hungarian/beam/CDCL|B supplied, s=2, k=8; engineering only|Tracked minimum unestablished: no qualifying 3/4 fresh cohort; all 1,027 letters supplied (98–136 per body)|300s inclusive; full-size unknown-B 600s rung not run|

NEXT: {nxt}
'''
    (ROOT/'notes/BASESOFT_20261110.md').write_text(text)
    pending=f'''The unknown shared shuffle failed a tiny practice check, so the full-size unknown-shuffle test was stopped. No new readable text appeared; completed supplied-shuffle runs are engineering evidence only, and the tracked minimum remains unestablished.

|Date|Step/test|Hypothesis and method|Supplied information|Numerical result|Tier 1 result|
|---|---|---|---|---|---|
{chr(10).join(ledger)}
|2026-11-10|1258 tiny integration|Feed fitted tables to frozen converter and compare with exact legal-key enumeration|8 cards, 2 letters, all 75 text characters, names and swaps supplied; B unknown|Unique legal solution; B top-1 5/8, top two assignments 5/8 and 6/8 correct, 0 exact certificates; mean-row TV .369574|NOTHING: qualification fails; stop before any later rung|

Tracked-number row: 2026-11-10 | 1258 | factorized global soft + Hungarian/beam/CDCL | B supplied, s=2, k=8, engineering only | minimum unestablished; all 1,027 characters (98–136/body) and card names supplied | 300s inclusive; 600s full-size unknown-B rung not run.

Report: notes/BASESOFT_20261110.md. Receipts: results/basesoft_1258_20261110/.

NEXT: {nxt}
'''
    (ROOT/'notes/pending/step1258_IDEAS_ROWS.md').write_text(pending)
    dump('FINAL1258',dict(utc=utc(),answer=answer,stop=stop,awake_seconds=elapsed,tracked_minimum=None,
        new_readable=False,regenerated_inputs=generated,certified_replays=certified,next=nxt))
    clock('closeout_complete')
    if '--draft' not in sys.argv:checkpoint('final report replay bulk hashes and pending rows')
    print(answer,flush=True);print('NEXT:',nxt,flush=True)


if __name__=='__main__':main()
