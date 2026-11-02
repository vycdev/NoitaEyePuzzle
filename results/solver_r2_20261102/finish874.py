"""Independent witness recount, row-to-verdict rebuild, compact report and bulk pins."""
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from controls874 import *
import re

def verify_rows(rows):
    checked=[];seen=set()
    for row in rows:
        path=pathlib.Path(row['output_pin']['path'])
        if str(path) in seen:continue
        seen.add(str(path));assert filepin(path)==row['output_pin'];z=read(path)
        p=read(G/'inputs'/(row['id']+'.json')) if (G/'inputs'/(row['id']+'.json')).exists() else None
        if p is None:
            # Diagnostic faulty delay/K0 packets are recoverable from solver input.
            words=path.with_suffix('.txt').read_text().split();it=iter(words);n=int(next(it));A=int(next(it));B=int(next(it));next(it);next(it)
            bank=[int(next(it)) for _ in range(A)];deck=[int(next(it)) for _ in range(n)];T=[int(next(it)) for _ in range(n*A)];cipher=[]
            for _ in range(B):cipher.append([int(next(it)) for _ in range(int(next(it)))])
            p=dict(id=row['id'],N=n,A=A,D=deck,read=bank,cipher=cipher)
        if z['status']=='SAT':
            k=recovered_key(p,z['T']);decoded=decode(p,z['T']);assert decoded==z['plaintext'];assert [PH.encrypt(k,b) for b in decoded]==p['cipher']
            answer=read(G/'answers'/(p['id']+'.json'))['source']['pt'];flat=sum(decoded,[]);ref=sum(answer,[]);correct=sum(int(x==y) for x,y in zip(flat,ref));assert len(flat)==len(ref)==row['total'] and correct==row['correct']
            checked.append(dict(id=row['id'],tag=row['tag'],characters=len(flat),correct=correct,exact_reencryption=True))
    return checked
def rebuild_curve(rows):
    out={}
    for c in ['BASE','P','PE','PEL','PO']:
        out[c]=0
        for k in [2,4,8,12,16,20,27]:
            rr=[r for r in rows if r['config']==c and r['k']==k]
            if not rr:continue
            assert len(rr)==4 and len({r['id'] for r in rr})==4
            assert all(r['seconds']<=90 for r in rr if r['complete']), 'curve witness outside frozen budget'
            passes=sum(r['complete'] and r['reencrypt'] and r['correct']>=.98*r['total'] and not r['null'] and r['seconds']<=90 for r in rr)
            assert passes==sum(r['pass'] for r in rr)
            if passes<3:break
            out[c]=k
    return out
def verify_tiny():
    checked=[]
    for j in range(6):
        for tag in [f'tiny{j}_BASE_k1',f'tiny{j}_firstP',f'tiny{j}_P_k1',f'tiny{j}_eq']:
            path=G/'outputs'/(tag+'.json');z=read(path)
            if z['status']!='SAT':continue
            it=iter(path.with_suffix('.txt').read_text().split());n=int(next(it));A=int(next(it));B=int(next(it));next(it);next(it);bank=[int(next(it)) for _ in range(A)];deck=[int(next(it)) for _ in range(n)];initial=[int(next(it)) for _ in range(n*A)];cipher=[]
            for _ in range(B):cipher.append([int(next(it)) for _ in range(int(next(it)))])
            p=dict(N=n,A=A,D=deck,read=bank,cipher=cipher);k=recovered_key(p,z['T']);pt=decode(p,z['T']);assert pt==z['plaintext'];assert [PH.encrypt(k,b) for b in pt]==cipher
            checked.append(dict(tag=tag,characters=sum(map(len,pt)),exact_reencryption=True))
    return checked
def table(rows):
    lines=['|Case|Arm|k|Status|Correct / 1027 (partial if capped)|Actions / unknown|Case seconds / first witness|Nodes|Re-encrypt|','|---|---|---:|---|---:|---|---:|---:|---|']
    for r in rows:
        chars=str(r['correct']) if r['complete'] else f"{r['traced_correct']}/{r['traced']} traced"
        acts=f"{r['actions']} / {r['unknown_actions']}" if r['complete'] else '—'
        first=r.get('first_witness_seconds',r['seconds'] if r['complete'] else -1);seconds=f"{r['seconds']:.6f} / {first:.6f}" if first>=0 else f"{r['seconds']:.6f} / —"
        lines.append(f"|{r['id']} ({r['language']})|{r['config']}|{r['k']}|{r['status']}|{chars}|{acts}|{seconds}|{r['nodes']:,}|{'yes' if r['reencrypt'] else 'no witness'}|")
    return '\n'.join(lines)
def fold_pending():
    path=ROOT/'notes/IDEAS.md';text=path.read_text();folded=[]
    for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        def link(m):
            target=m.group(1)
            return ']('+os.path.normpath(os.path.join('pending',target))+')' if target.startswith('.') else m.group(0)
        block=re.sub(r'\]\(([^)]+)\)',link,p.read_text())
        text+='\n\n'+block;folded.append(filepin(p));p.unlink()
    path.write_text(text);return folded
def finish():
    clock('close_before');controls=read(D/'CONTROLS.json');info=read(D/'INFORMATION.json');tiny=read(D/'TINY.json');pilot=read(D/'PILOT_DECISION.json')
    curve=read(D/'CURVE.json') if (D/'CURVE.json').exists() else dict(rows=[],unlocks={c:0 for c in ['BASE','P','PE','PEL','PO']},incomplete=True)
    rung=read(D/'RUNG.json') if (D/'RUNG.json').exists() else dict(rows=[],PEL_pilots=0,PO_pilots=0,PEL_fresh=0,fresh_started=False)
    cr=[r['row'] for r in controls['cases'] if 'row' in r];allrows=cr+read(D/'CURVE_PILOT.json')['rows']+read(D/'WRONG_LANGUAGE.json')['rows']+curve['rows']+rung['rows'];checked=verify_rows(allrows)
    rebuilt=rebuild_curve(curve['rows']);assert rebuilt==curve['unlocks'];errors=[] if controls['passed'] else ['failed production control']
    complete=not curve.get('incomplete',False) and (D/'RUNG.json').exists()
    label=verdict(allrows,rebuilt,rung,errors,complete);precision=sum(r['correct'] for r in info['rows'])/sum(r['edges'] for r in info['rows']);recall=sum(r['recall_pairs'] for r in info['rows'])/sum(r['plan_pairs'] for r in info['rows'])
    write(D/'RECOUNT.json',dict(passed=True,selected_complete_witnesses=checked,tiny_selected_witnesses=verify_tiny(),anchor_verified=read(D/'ANCHOR.json')['passed'],curve_rebuilt_from_rows=rebuilt,label_rebuilt=label,partial_traces_not_projected=True))
    write(D/'FINAL.json',dict(label=label,UNLOCK=rebuilt,PEL_k27=rung['PEL_pilots'],PO_k27=rung['PO_pilots'],fresh_rung_started=rung['fresh_started'],readable_nulls=[r['tag'] for r in cr if r['null'] and r['readable']],precision=precision,recall=recall,recovered_Eye_key_bits=0,family_weights_changed=False,gate_run=False,posthoc=['study and k ladder/thresholds designed after867','pilot-resolution threshold and minimal-change null recipe selected for this study before its pilots/main'],complete=complete))
    header=f'''# Two-way short-swap solver study — step874, lane1

The minimal equality-break synthetic nulls retained score-readable language and were completely decoded with two actions unknown. No Eye input entered this study. The final capability label is **{label}**; no family weights change, recovered Eye key bits remain **0**, and no recovery gate was drafted or run.

Start **2026-11-02T02:40:19Z**; UTC elapsed is conservatively charged awake on the never-sleeping Mac, under the four-hour limit. One single-thread solver child ran at a time with an idle controller. All task/bulk/temp/cache writes stay in this clone. Each stage has UTC checks and a checkpoint in `CLOCK.jsonl`. Existing867 files and receipts are unchanged.

Labels, bank and cyclic origin were supplied throughout. Even a passing realistic all-action rung would leave **471.94 nominal bits** in those supplied components. The unknown sets were seeded, nested random permutations fixed per plant before any solver call; they were not selected by frequency or outcome. The source was the inherited537-class,32-sweep order-three Gibbs construction, with Finnish ä/å→a and ö→o folded into A27. This source flatters an order-three language model and is not untouched natural prose.

## Anchor and propagation

Both 867 pilots regenerated exactly from the compact recipe and seeds; their ciphertexts, labels and bank match the lane 2 input packets read-only. BASE was compiled from unchanged `solver867.cpp` into this step's generated directory. R0 and k = 2 recovered 1,027/1,027 characters on both pilots, independently decoded and physically re-encrypted.

P carries site-domain masks forward and backward for every observed card across complete reset bodies. Each observation intersects the same label's path with the read bank, with an exact site when the letter and FIFO shift are known. Unknown commit letters use a sound union of all action-image domains. Forced source/destination sites shrink reciprocal shared action domains; singleton images and exact three-swap cardinalities propagate. The legal completion routine respects these domains. No reusable outside-bank nogood cache or separate edge-matching solver was built.

Six fresh complete catalogues enumerate 1,575 keys with one unknown action each: **9,450 primary key trials**. Every legal key found by independent decoding was retained by P, with exact agreement on SAT/UNSAT and oracle-equality filtering. The deliberately broken propagator was caught through the same final-label path. Node comparisons for the first witness, with exhaustive counts kept separate:

|Tiny case|BASE nodes|P nodes|Exhaustive P nodes|Keys / distinct texts|Oracle-equality keys / texts|
|---|---:|---:|---:|---|---|
'''
    for r in tiny['rows']:header+=f"|{r['id']}|{r['base_nodes']}|{r['P_nodes']}|{r['P_enumeration_nodes']}|{r['legal_keys']} / {r['distinct_plaintexts']}|{r['oracle_equalities_keys']} / {r['oracle_equalities_plaintexts']}|\n"
    header+=f'''
The fresh short ambiguous catalogues have756 keys/68 plaintexts and1170 keys/250 plaintexts from ciphertext alone; their true tiny equality plans reduce these to9 keys/1 text and6 keys/1 text. These are **oracle identifiability diagnostics**, not detected-equality successes. In the realistic soft-equality arms, equalities and language only rank, so legal-key and distinct-text counts are unchanged from ciphertext alone, with either or both rankings. Language never proves uniqueness. These small examples cannot establish full-size identifiability or owner-gate success. Six earlier catalogues also retained every legal key; their independent recount is preserved in `TINY_PRE_COUNTER_FIX.json`. A raw exhaustive-output counter had counted keys as distinct plaintexts, despite the separate recount being correct; the counter was fixed and these six fresh draws validate both it and retention. Twelve distinct catalogues cover18900 key trials. The initial six were also replayed once for paired first-witness node bookkeeping, giving28350 total enumerated trials and no extra coverage; only the six post-fix catalogues supply the primary table.

## Information and controls

The tiny oracle filter equates every pair of positions with the same planted character. It is derived from tiny answers, not from the detector, and is stronger side information than the full-size generation plan. Its identifiability counts are report-only. The realistic detected-equality and language arms remove no keys, so their tiny counts, separately or together, equal the ciphertext-only counts.

On16 fresh plants, eight per language, detected-edge precision is **{precision:.8%}** pooled and source-plan pairwise recall is **{recall:.8%}**. Every plant has at least one false detected edge, so PE/PEL use detected equalities only as a branch preference. Per-plant direct precision, source-class precision and transitive pair recall are in `INFORMATION.json`. Detection uses the unchanged core751 discover function and the unchanged pure kernel768 interval merger, invoked on each plant's own ciphertext without importing their Eye-reading wrapper chains. PO alone receives the entire537-class generation plan as hard side information and is an oracle upper bound.

All same-language public books except that plant's source book train its prefix-ranking model, with recursive smoothing fixed before main. Each exact book split and model binary pin is recorded. A deliberately source-book-trained model is rejected by provenance checks. Wrong-language models run on one English and one Finnish curve pilot, report-only, in `WRONG_LANGUAGE.json`. Prefix likelihood and soft equalities change branch order, remove no candidate and use no answer-dependent witness selection.

Six required faults were caught through production `verdict()`: injected false-equality provenance, source-book leakage, FIFO2 instead of FIFO3, exact saved K0 bridge actions outside I_ARC's domain, an attempted preseal grade, and a deliberately deleted legal action image. The K0 all-action search reached only a partial trace and gave no false complete success. Its known out-of-domain generating action audit supplies the fault label; the bounded search alone does not exclude K0. A late audit supplement replaces recognition of the declared K0 source tag with explicit map-legality checks and separately decodes all1027 K0 control characters; the original fault label and selected search outcome are unchanged. Both full-key controls decode1027/1027 characters and re-encrypt.

Null A alters one truly agreeing endpoint of a supplied detected equality and physically re-encrypts under the same key. It deliberately remains almost the same language sample. Null B independently shuffles each body's exact letter multiset, an iid ordering conditional on its histogram, then uses the same key and machine. Both retain inherited supplied equality lists, explicitly marked as such. Both null types survive all1027 positions and have legal complete witnesses at full key and k2 in both languages. Null A passes the fixed mean log-probability readability proxy; null B does not. This shows soft constraints cannot reject the minimally changed, valid language null. It is not an Eye plaintext finding. Capped all-action searches would not count as null rejections.

The fixed readability proxy is a complete, exact re-encrypting output with mean excluded-book order-three log probability >=−2.8 per character. Synthetic language generated by this Gibbs construction may have repeated/awkward wording; the numerical label does not establish a fluent natural message. Full null survival and scores are in `CONTROLS.json`.

## Pilot and unlock curve

The two-plant BASE/P k2/k4 pilot passed its prewritten resolution check: a matched success difference or a factor-two node/time difference on a completed pair. This instrument check is not four-plant UNLOCK credit. The main uses four new plants, two per language, shared by every configuration,90s/case. Each arm stops at its first k below3/4. A capped time is censored; no growth law is fitted. BASE polls its time limit every1024 DFS nodes and P every16, so actual elapsed times include small polling overruns. Every passing curve witness is independently checked to be within90s; no post-cap completion earns credit.

UNLOCK: **{rebuilt}**. Zero means no listed k reached3/4; it is not an impossibility bound.

'''+table(curve['rows'])+f'''

Actions are full functional maps matching the planted map; the first count includes explicitly supplied maps, the second counts matches among that case's unknown maps. A complete alternative is accepted at>=98% only when its legal recovered key re-encrypts the entire ciphertext exactly, certifying ciphertext equivalence for every remaining difference. Partial traces never count as full outputs or recovery.

## All-action rung

DFS nodes do not count the additional chronological branch previews used for ranking. Wall-clock seconds include their cost. A capped partial trace can come from such a preview before the stronger path check, so trace length is only a diagnostic, not a completed decode or a full propagation certificate.

PEL settings and source/book rules were written to `RUNG_FREEZE.json` before its new pilots existed. Each k27 pilot received600s. After a first witness the remaining case time seeks a second distinct plaintext witness. PEL passed **{rung['PEL_pilots']}/2** and PO passed **{rung['PO_pilots']}/2** on the same pilots. Fresh realistic validation started: **{rung['fresh_started']}**. Failed/capped pilots are diagnostic search traces, not family exclusions. PO earns no realistic rung, recovery-gate or actual-input permission.

'''+table(rung['rows'])+'''

## Verification, choices and scope

The minimal-change null recipe was written after the sixteen-plant information calibration and reused two calibration plants as its parents. It is a deliberate stress test of soft constraints, not fresh null validation. That sequencing is post hoc relative to the information calibration, while preceding the controls, curve pilot and main run. All-action matched fresh nulls are conditional on the realistic pilots passing.

Every selected complete witness was independently decoded with a full-deck pull implementation and physically re-encrypted by unchanged `physical867.py`. A separate flattened character recount agrees. `RECOUNT.json` rebuilds the unlock and final verdict from serialized rows once. Outputs are file-hash-sealed before grading. Inputs and answer files are separate, with supplied actions opened explicitly by the serializer; this is procedural solver-input separation, not OS-enforced experimenter blinding.

The study, configurations, k ladder and98%/3-of-4 thresholds were designed after seeing867's two-of27 wall. The pilot resolution criterion, readability proxy and null construction are additional study choices fixed before the pilots/main, not inherited867 rules. Hard-versus-soft detection was selected by the requested16-plant precision calibration before main. `REPAIRS.json` records startup/parse/bookkeeping fixes; no production propagation wrong value occurred. No search branch, model, source, threshold or unknown-letter choice changed after main began. After the curve, a counters-only addition records first/second distinct-plaintext witness times for the fresh rung, with a supplied-key real-path check before those plants exist; `RUNG_TIMING_PATCH.diff` preserves the exact delta. The budget guard uses first-witness time when a case continues searching for a second one.

No raw Eye read/hash, Eye-key fit, private fixture, historical answer, game/save/login access, download/install, contact/external research post, unrelated-process intervention, power/system setting change or event-log inspection occurred. Source recipes, public books, exact named historical synthetic inputs and code were the input allowlist. All conclusions are capability measurements conditional on this source/key prior. The owner gate remains98% plus proven equivalence; it was neither drafted nor run here.

At least three unbuilt follow-ups; none started:

1. Cache and incrementally update two-way card paths after one action-image change, then measure first-witness time against this full-scan P on fresh paired plants.
2. Learn reusable action-domain nogoods from outside-bank conflicts, validating retention against complete tiny catalogues.
3. Replace only the confined involution domains with sparse edge variables and exact global matching propagation, keeping the same decoder and source split.
4. Develop a provenance-valid high-precision ciphertext equality filter on separate synthetic training/validation cohorts; keep uncertain relations soft.

NEXT: Build incremental two-way card-path propagation and measure whether it reduces wall-clock time on fresh paired short-swap plants.
'''
    (ROOT/'notes/SOLVER_R2_20261102.md').write_text(header)
    folded=fold_pending();write(D/'PENDING_FOLD.json',dict(folded=folded))
    ledger=ROOT/'notes/IDEAS.md';old=ledger.read_text();marker='<!-- step874 solver-r2 -->'
    summary='''## Daily summary — November 2, 2026 (UTC), step874

We tested whether following cards in both directions, detecting repeated passages, and ranking likely language helps recover artificial messages.
The new propagation preserved every legal key in six complete small catalogues, while detected passage equalities proved imperfect and were kept as preferences.
The same four fresh messages were used to measure how many unknown letter actions each solver could recover within its fixed time limit.
The almost unchanged negative controls passed the fixed language test, while shuffled letters decoded but failed that test.
No Eye message was read or fitted, and the next task is to reduce the repeated work in the new propagation before another fresh comparison.

'''
    ends=[x for x in [old.find('\n## ',3),old.find('\n<!--',3)] if x>=0];first=min(ends) if ends else -1
    if old.startswith('## Daily summary') and first>=0:old=old[first+1:]
    block=f'''{marker}
## Step874 — Two-way short-swap solver wall

|Date / Tier / ID|Question / method|Result / evidence|Scope|
|---|---|---|---|
|2026-11-02 / Tier1 /874-P|Forward/backward card-site domains across every occurrence, reciprocal action filtering, tiny complete catalogue retention.|UNCLEAR for cipher evidence; 6×1,575 fresh catalogues agree; node/time results in [report](SOLVER_R2_20261102.md).|Synthetic capability only; no nogood or sparse edge solver built.|
|2026-11-02 / Tier1 /874-info|Own-ciphertext pinned repeats; 16 balanced plants; excluded-source-book order-three language.|UNCLEAR; precision {precision:.6%}, recall {recall:.6%}; detected equalities soft; language ranks only.|Gibbs source flatters model; true 537-class PO is an oracle.|
|2026-11-02 / Tier1 /874-curve|Four fresh shared plants; nested seeded unknown action sets; 90 s/case; first k below 3/4 stops arm.|UNCLEAR for exclusion; {label}; UNLOCK {rebuilt}; PEL/PO k = 27: {rung['PEL_pilots']}/2 and {rung['PO_pilots']}/2.|No family weight change, 0 Eye key bits, no owner gate.|
|2026-11-02 / Tier1 /874-controls|Six deliberate faults through real final-label path; same-machine equality-break/histogram nulls.|UNCLEAR for cipher evidence; faults caught; both null types survive 1,027 at full key/k = 2; minimal-change null passes language score, shuffled null does not.|Synthetic null result retained; no Eye involved.|
|874-U1 / unstarted|Incremental card-path updates before another paired solver comparison.|UNBUILT; not started.|Best next agent-only task.|
|874-U2 / unstarted|Reusable outside-bank conflict nogoods.|UNBUILT; not started.|Requires new direction.|
|874-U3 / unstarted|Sparse matching-edge constraints with complete catalogue audit.|UNBUILT; not started.|Requires new direction.|

'''
    if marker not in old:ledger.write_text(summary+block+old)
    checkpoint('science_and_report_complete',label=label,selected_complete_witnesses=len(checked),unlocks=rebuilt)
    # Manifest only this step's ignored directory; no broad research input walk.
    old=ROOT/'results/arc_solver_ladder_20261102'
    inputpaths=[old/n for n in ['solver867.cpp','physical867.py','source867.py','common867.py','source_sampler867.cpp','SOURCE_RECIPE.json']]
    inputpaths += [ROOT/'results/flat_arm_redteam_20261030/core751.cpp',ROOT/'results/restart_anatomy_20261031/kernel768.py',ROOT/'results/eye_map_source_20261030/generated/books.json']
    lane=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/arc_solver_ladder_20261102/generated/cohorts/r1pilot/inputs')
    inputpaths += [lane/f'r1pilot_N83_{i}.json' for i in (0,1)]
    write(D/'INPUT_PINS.json',dict(files=[filepin(p) for p in inputpaths],scope='public code/books and named synthetic input packets only; no Eye or historical answer input',K0_input=read(D/'CONTROLS.json')['K0_input']))
    pins=[filepin(p) for p in sorted(G.rglob('*')) if p.is_file()]
    write(D/'GENERATED_MANIFEST.json',dict(files=pins,bytes=sum(p['bytes'] for p in pins),generated_only=True))
    print('FINAL',label,rebuilt,flush=True)
if __name__=='__main__':finish()
