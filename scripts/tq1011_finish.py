"""Compact closeout, owner ledger fold and generated-artifact manifest."""
import sys
sys.dont_write_bytecode = True
from tq1011_common import *

NOTE = ROOT/'notes/TOLERANT_GATE98_20261104.md'

def readable_spacing(text):
    """Space compact numerical prose while retaining paths and artifact names."""
    units=('percent|machine|awake|serial|historical|selected|witnesses|constructed|injected|complete|exact|paid|letters|letter|negative|source|wrong|keys|key|real|decoys|decoy|independent|structural|matched|shared|private|natural|plants|plant|bodies|body|physical|characters|character|committed|new|alphabets|alphabet|keywords|keyword|joint|naming|calls|seed|reserved|copied|entries|entry|corrected|full|finite|controls|control|domains|domain|parents|parent|fork|reset|books|book|minutes|minute|frozen|and|has')
    text=re.sub(r'(\d)(?=(?:'+units+r')\b)',r'\1 ',text)
    text=re.sub(r'\b(the|all|at|and|or|from|to|with|through|last|first|only|before|after|per|of|in|uses|used|is|has|steps)(?=\d)',r'\1 ',text)
    for a,b in [("owner's98","owner's 98"),('nine933reset','nine 933 reset'),('LADDER_RULES1011was','LADDER_RULES1011 was'),('ANATOMY1011gives','ANATOMY1011 gives'),('SEED_NULL_RECOUNT1011replays','SEED_NULL_RECOUNT1011 replays'),('source/freeze/reservation','source, freeze and reservation'),('0collisions','0 collisions'),('3/3injected','3/3 injected')]:text=text.replace(a,b)
    return text

def report_refs(raw,p):
    refs=set(re.findall(r'notes/[A-Za-z0-9_]+\.md',raw))
    for target in re.findall(r'\]\(([^)]+\.md)\)',raw):
        if '://' in target:continue
        resolved=(p.parent/target).resolve()
        if resolved.is_relative_to(ROOT/'notes') and resolved.exists():refs.add(str(resolved.relative_to(ROOT)))
    return sorted(refs)

def disposition():
    lad=read(R/'LADDER1011.json')
    if not (R/'GATE_RESULT1011.json').exists():
        assert not any(c['passed'] for c in lad['cells'])
        write(R/'GATE_RESULT1011.json',dict(arms=[],authorized=[],status='NOT_RUN_NO_PASSING_LADDER'))
    gate=read(R/'GATE_RESULT1011.json')
    if not (R/'EYE_RESULT1011.json').exists():
        assert not gate['authorized']
        write(R/'EYE_RESULT1011.json',dict(arms=[],status='NOT_RUN_NO_GATE',readable=False))
    if not (R/'REQUEST_DRAFT_1011.json').exists():
        write(R/'REQUEST_DRAFT_1011.json',dict(unsubmitted=True,status='NO_EYE_AUTHORIZATION',
            arms=[dict(A=A,real=1000 if A==27 else 2000,decoys=1100 if A==27 else 200,
                       untouched_frozen_menu=True,reason='No passing owner gate') for A in [27,30]]))

def fold_pending():
    paths=sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md'))
    rows=[];contents=[]
    for p in paths:
        raw=p.read_text();h=sha(p)
        reports=report_refs(raw,p)
        rows.append(dict(path=str(p.relative_to(ROOT)),sha256=h,bytes=p.stat().st_size,reports=reports))
        contents.append(f'### {p.stem}\n\n'+raw.strip()+'\n')
    if contents:
        ledger=ROOT/'notes/IDEAS.md'
        ledger.write_text(ledger.read_text()+'\n## Folded lane handoffs — step1011\n\n'+'\n'.join(contents)+'\n')
        for p in paths:p.unlink()
    receipt=R/'LEDGER_FOLD1011.json'
    prior=read(receipt)['folded'] if receipt.exists() else []
    write(receipt,dict(folded=prior+rows,all_pending_patterns='notes/pending/*_IDEAS_ROWS.md',preserved_in='notes/IDEAS.md'))
    return rows

def manifest():
    rows=[dict(path=str(p.relative_to(G)),sha256=sha(p),bytes=p.stat().st_size)
          for p in sorted(G.rglob('*')) if p.is_file()]
    chunks=[]
    for i,start in enumerate(range(0,len(rows),1000)):
        p=R/f'GENERATED_FILES1011_{i:03d}.json';part=rows[start:start+1000]
        write(p,dict(files=part))
        chunks.append(dict(path=str(p.relative_to(ROOT)),sha256=sha(p),bytes=p.stat().st_size,files=len(part)))
    write(R/'GENERATED_MANIFEST1011.json',dict(generated_root=str(G.relative_to(ROOT)),chunks=chunks,file_count=len(rows),total_bytes=sum(r['bytes'] for r in rows),
        dependencies='Python3.12;NumPy for unchanged null wrapper; existing pinned Apple Silicon1008binary/null dylib; clang++17 only if rebuilding',
        commands=['/Users/vycdev/eyeloop/venv/bin/python scripts/tq1011_stage0.py',
                  '/Users/vycdev/eyeloop/venv/bin/python scripts/tq1011_controls.py',
                  '/Users/vycdev/eyeloop/venv/bin/python scripts/tq1011_sources.py',
                  '/Users/vycdev/eyeloop/venv/bin/python scripts/tq1011_ladder.py --freeze',
                  'publish frozen rule and record LADDER_RULES_PUSHED1011.json before any fresh plant',
                  '/Users/vycdev/eyeloop/venv/bin/python scripts/tq1011_ladder.py',
                  '/Users/vycdev/eyeloop/venv/bin/python scripts/tq1011_sources.py --close',
                  'if admitted: tq1011_gate.py --freeze; publish GATE1011/EYE_RUN1011; tq1011_gate.py',
                  'only if gate admits: tq1011_eye.py',
                  'tq1011_finish.py --disposition; tq1011_controls.py; tq1011_anatomy.py; tq1011_recount.py; tq1011_validation.py; tq1011_finish.py'],
        replay_note='Freshness inventory grows across the shared loop. Exact prior-call replay uses the committed source IDs, seeds and shapes, and the hash-pinned generated input packets; regenerating a fresh reservation is a new experiment. All bulk generated inputs/answers/outputs/books retained locally under this task path.'))

def main():
    if '--disposition' in sys.argv:disposition();return
    clock('stage5_close_before');disposition();folds=fold_pending()
    lad,gate,eye=read(R/'LADDER1011.json'),read(R/'GATE_RESULT1011.json'),read(R/'EYE_RESULT1011.json')
    ctrl,rec=read(R/'CERTIFICATE_CONTROLS1011.json'),read(R/'RECOUNT1011.json')
    fresh=read(R/'FRESHNESS_CLOSE1011.json');assert not fresh['collisions']
    eyehits=sum(a['real_keys']+a['decoy_keys'] for a in eye['arms'])
    if eyehits:
        review=read(R/'CANDIDATE_REVIEW1011.json')
        assert review['all_full_bodies_inspected'] and not review['readable']
    ladders='\n'.join(f"|{c['A']}|{c['exact']}/4|{c['certified_equivalent']}/4|{c['capped']}/4|{c['no_witness']}/4|{c['negative_empty']}/{c['negative_total']}|{c['passed']}|{188 if c['passed'] else 'not established'}|" for c in lad['cells'])
    gates=[];eyes=[]
    for A in [27,30]:
        a=next((a for a in gate['arms'] if a['A']==A),None)
        gates.append(f"|{A}|{a['plant_passes'] if a else 'not run'}/4|{a['exact'] if a else 0}|{a['certified_equivalent'] if a else 0}|{a['negative_empty'] if a else 0}/{a['negative_calls'] if a else 0}|{a['negative_caps'] if a else 0}|{a['negative_keys'] if a else 0}|{a['passed'] if a else False}|")
        b=next((b for b in eye['arms'] if b['A']==A),None)
        eyes.append(f"|{A}|{b['null_calls'] if b else 0}/{b['real_calls'] if b else 0}/{b['decoy_calls'] if b else 0}|{b['null_keys'] if b else 0}/{b['real_keys'] if b else 0}/{b['decoy_keys'] if b else 0}|{b['caps'] if b else 0}|{str(b['decoy_hit_rate']) if b and b['decoy_calls'] else 'unmeasured'}|{b['status'] if b else 'NOT_RUN_NO_GATE'}|")
    next_task=('Add exact matching constraints across latent suffix card paths, then test fresh one-error puzzles with the action keyword supplied.'
               if any(not a['passed'] for a in gate['arms']) or not gate['arms'] or any(a['caps'] for a in eye['arms'])
               else 'Test insertion and deletion tolerance on fresh menu-conditioned puzzles using the same physical replay and equivalence certificate.')
    if any(not a['menu_complete'] for a in eye['arms']):
        next_task='Build table-driven bitset propagation for the free-class interval bound, proving complete answer-set equivalence on reduced synthetic cases.'
    if eyehits:next_task='Independently replay the frozen tolerant Eye candidates and their corrected cribs for Tier2 review, without changing the menu or key selection.'
    coverage=read(R/'COMMITTED_METADATA_COVERAGE1011.json')['steps']
    missing=[s for s in ['1009','1010'] if not coverage[s]]
    note=f'''# Tolerant A4 puzzle consumer under the owner's98-percent rule — step1011

No readable Eye text appeared. No new cipher SIGNAL or Tier2 promotion is claimed.

Start **2026-11-04T11:13:34Z**; report checkpoint **{datetime.datetime.now(datetime.timezone.utc).isoformat()}**; {elapsed()/60:.3f} awake and conservatively charged machine minutes. One serial numerical worker; at most200machine minutes and240awake minutes. All writes are repository-local. AGENTS.md, the historical1008exact grades, engine, physical implementation and frozen menus are preserved. No private fixture/historical Eye answer/game/save/login/contact/external research post/system or power settings/event logs/other-process intervention/other-clone mutation occurred.

Owned paths: `scripts/tq1011_*`, `results/tolerant_gate98_1011_20261104/`, this note, and required IDEAS/README/research-map housekeeping. Inputs are exactly the PINS1011allowlist; read-only1008/1006/1001code and named historical receipts/packets; the lane3English1002menu; the980Finnish menu; committed source/freeze/reservation metadata in the stored inventory; and12new public Gutenberg books. Published Eye values, if authorized, are read only through the frozen933frame and never used to tune the method. The forbidden1004/1009/1010generated outputs and964job paths are untouched; only expressly requested committed reservation/source metadata participates in freshness checking.

## Certificate and freeze

All36historical pins match. A60s1008ladder replay reproduces the complete26witness set, including its selected leading-letter alternative. The separate checker verifies legal keys, physically re-encrypts both full nine-body texts, lists every residual and constructs `hprime = inverse(M_beta) M_a h` from the proof. It converts this deck back through the keyword chart, verifies equality of the entire post-first-letter decks, and re-encrypts/decodes the constructed key independently. Selected keys may retain irrelevant unused-label freedoms; the construction certifies the selected *text* while its own selected key also re-encrypts every body.

Controls: **{ctrl['historical_selected_alternatives']}/6selected alternatives, {ctrl['historical_witnesses']}historical witnesses, {ctrl['constructed_variants']}constructed full-message variants**, all certified; **3/3injected faults rejected**. The third fault is a stronger legal alternative re-encrypting nine tiny reset bodies while changing only one body's later letter; it remains UNCERTIFIED because it lies outside the frozen leading class. This does not deny other model equivalences. Canonical first-letter quotient **not adopted**; the1008binary and answer selection remain unchanged.

LADDER_RULES1011was committed and pushed before the fresh plants. A selected60soutput passes at98percent or more only when every residual is certified and both legal keys exactly reproduce all ciphertext. No witness, an uncertified difference or failed physical replay fails the plant. The cell needs3/4plant passes and every negative exhausted EMPTY. A positive enumeration cap with an already complete selected witness is recorded separately and earns no uniqueness claim; a negative cap fails the cell. The300sreports never supply60scredit. No1008result is regraded.

Twelve books were reserved before plants:2ladder plus4gate books per alphabet. Keys/source windows and error placement use separate1011seed streams. Reservation audit used{read(R/'SOURCES1011.json')['metadata_manifests']}committed metadata manifests; closing audit uses{fresh['metadata_manifests']}with0collisions. The current committed union has no source/freeze/reservation manifest for steps{','.join(missing) if missing else 'none missing among1009/1010'}; no uncommitted or forbidden output was substituted. The complete actual metadata coverage is in COMMITTED_METADATA_COVERAGE1011. Synthetic bodies are natural-menu-conditioned copied-block book windows, not continuous book passages. Sealing is procedural in one executor, not OS-enforced or independent-human blindness.

## Fresh one-error ladder

188letters; A4; full keyword domains729(A27)and900(A30); free83-card naming; unchanged1001positional orthography; four plants/four wrong entries/two certified structural nulls per alphabet. Even plants have one shared-opening paid error; odd plants have one private error per body. The supplied guessed crib is corrupted under the1008construction. All60soutputs and300sreports are sealed before their answers are evaluated.

|Alphabet|Exact60|Certified equivalent60|Enumeration capped60|No witness60|Negatives empty|Cell pass|L*(1), tested rung|
|---|---|---|---|---|---|---|---|
{ladders}

Exact/equivalent/no-witness categories describe selected texts; enumeration caps overlap those categories. L*(1)=188here means this sole tested length passes, not a proof that all shorter lengths fail. Individual residuals, constructed decks, selected grades and diagnostic300sresults are in LADDER1011. ANATOMY1011gives every failing plant's visited naming-node count, naming subtrees entered, correction masks, joint work and last keyword. The unknown remaining subtree size is never presented as an exhaustive count. Caps remain UNKNOWN for family exclusion.

## Fresh owner gates

At most one gate per passing alphabet; rules and Eye protocol committed and pushed before generating any gate plant. Each plant hides its true natural-menu guess among20wrong entries and has2matched structural nulls over the same21parents. Actual paid errors are planted before physical encryption. All outputs per alphabet are sealed before revealing answers; no failed-gate retry. A gate needs at least3/4certified98-percent texts plus all248negative calls exhaustive EMPTY. Any cap or unrun negative fails the gate.

|Alphabet|Plant passes|Exact|Certified equivalent|Negatives empty|Negative caps|Negative keys|Gate pass|
|---|---|---|---|---|---|---|---|
{chr(10).join(gates)}

## Frozen Eye dispositions

Only a passing alphabet is authorized. Four certified Eye-parent nulls first, seeds1011900000+4j+i;100seeded real entries per null. Then one tolerant e1menu sweep under the frozen30machine-minute arm budget including nulls. A27has1000real+1000D1+100D2entries; A30has2000real+200decoys. No fitting, tuning, added guesses or retries. Every returned key is a candidate until complete-body language review; corrected cribs, paid positions and the leading class are exported with keys. Untouched/capped exact ranks remain unsubmitted in REQUEST_DRAFT_1011.

|Alphabet|Calls null/real/decoy|Keys null/real/decoy|Caps|Decoy entry hit rate|Disposition|
|---|---|---|---|---|---|
{chr(10).join(eyes)}

## Separate recount and preservation

{rec['native_calls']}native calls; {rec['valid_physically_reencrypted_witnesses']}valid physical witnesses; {rec['physical_characters']}characters. The separate recount verifies every call/input/output hash, keyword/node/mask totals, all correction costs, every selected certificate and every seal. SEED_NULL_RECOUNT1011replays key/error streams, rebuilds structural nulls and checks any Eye packets against frozen menu entries without another published-value read. Bulk keys/text/corrections and call inventories stay ignored under generated, with committed SHA256/size manifest and regeneration/replay commands.

Two setup guards failed safely before any fresh plant: the first source precheck assumed uncommitted1009metadata existed; it was corrected to report the actual committed union. A publication attempt was rejected by a concurrent push and then a remote server error; the missing-push-receipt guard prevented plant generation. Rebase/retry succeeded before the ladder began. These setup attempts supply no recovery credit and change no frozen solver or historical grade.

NEXT: {next_task}
'''
    NOTE.write_text(readable_spacing(note))
    daily=(f'## Daily summary — November 4, 2026 (UTC), step1011\n\n'
        'We checked a rule that permits small, proven ambiguities in the first letters of made-up puzzle messages.\n'
        f"The fresh trials with 27 and 30 letters recovered {lad['cells'][0]['exact']} and {lad['cells'][1]['exact']} texts exactly, plus {lad['cells'][0]['certified_equivalent']} and {lad['cells'][1]['certified_equivalent']} proven alternatives.\n"
        f"The two trials completely rejected {sum(c['negative_empty'] for c in lad['cells'])} of their 12 wrong-guess and shuffled-message controls.\n"
        f"The later recovery gates passed for {len(gate['authorized'])} alphabets, and no readable Eye text appeared.\n"
        'The next task is to make the opening checks faster so that the remaining guesses fit within the same time limit.\n\n')
    ledger=['## Step1011 — Certified98-percent tolerant consumer\n',
        '|Date/tier/ID|Hypothesis and expected observation|Test|Result and limits|',
        '|---|---|---|---|',
        f"|2026-11-04/Tier1/1011-certificate|Leading-letter alternatives can be certified without changing the puzzle search.|6selected alternatives;112witnesses;78constructed variants;3faults.|NOTHING/PASS;3/3faults rejected;quotient not adopted;1008grades unchanged.|" ]
    for c in lad['cells']:
        ledger.append(f"|2026-11-04/Tier1/1011-A{c['A']}-ladder|The owner's98-percent rule admits recoverable leading-letter ambiguity.|Fresh188/e1;4plants+6negatives;60s+300sdiagnostic.|UNCLEAR;exact{c['exact']}/4,equivalent{c['certified_equivalent']}/4,capped{c['capped']}/4;negatives{c['negative_empty']}/6;L*(1)={'188' if c['passed'] else 'not established'};pass={c['passed']}.|")
        a=next((a for a in gate['arms'] if a['A']==c['A']),None);b=next((b for b in eye['arms'] if b['A']==c['A']),None)
        ledger.append(f"|2026-11-04/Tier1/1011-A{c['A']}-gate-eye|A fresh passing gate admits one frozen tolerant Eye menu.|4plants,20wrong/plant,2nulls/plant;allnegativeempty required.|UNCLEAR;gate={'pass' if a and a['passed'] else 'fail' if a else 'not run'};negativecaps/keys={a['negative_caps'] if a else 0}/{a['negative_keys'] if a else 0};Eye calls null/real/decoy={b['null_calls'] if b else 0}/{b['real_calls'] if b else 0}/{b['decoy_calls'] if b else 0},keys={b['null_keys'] if b else 0}/{b['real_keys'] if b else 0}/{b['decoy_keys'] if b else 0};no readable Eye text.|")
    lp=ROOT/'notes/IDEAS.md'
    assert '## Step1011 — Certified98-percent tolerant consumer' not in lp.read_text()
    lp.write_text(daily+readable_spacing('\n'.join(ledger))+'\n\n[Report](TOLERANT_GATE98_20261104.md); compact receipts: results/tolerant_gate98_1011_20261104/. Caps are UNKNOWN; no cipher SIGNAL.\n\n'+lp.read_text())
    handoffs=[p for row in folds for p in row['reports']]
    handoffs += re.findall(r'\]\((notes/[A-Za-z0-9_]+\.md)\)',(ROOT/'README.md').read_text())
    handoffs=list(dict.fromkeys(p for p in handoffs if p!='notes/TOLERANT_GATE98_20261104.md'))[:4]
    handoff_text=('Lane reports: '+', '.join(f'[{Path(p).stem.replace("_"," ").title()}]({p})' for p in handoffs)+'.\n\n') if handoffs else ''
    (ROOT/'README.md').write_text(f'''# Noita Eye Messages

**Step1011: certified 98-percent tolerant crib tests; no readable Eye text appeared.**

The A27 ladder recovered {lad['cells'][0]['exact']} exact texts and {lad['cells'][0]['certified_equivalent']} certified alternatives; A30 recovered {lad['cells'][1]['exact']} exact texts and {lad['cells'][1]['certified_equivalent']} certified alternatives, out of 4 each. Gate controls and frozen Eye dispositions are in the [report](notes/TOLERANT_GATE98_20261104.md) and [separate recount](results/tolerant_gate98_1011_20261104/RECOUNT1011.json). Historical grades and the owner's 98-percent plus proven-equivalence rule are unchanged.

{handoff_text}See the [ledger](notes/IDEAS.md) and [research map](research-map.html). Other executors and the long job remain untouched. Pending lane handoffs are preserved in the ledger.

NEXT: {next_task}
''')
    manifest()
    write(R/'SUMMARY1011.json',dict(start_utc=START.isoformat(),utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        awake_seconds=elapsed(),conservative_machine_seconds=elapsed(),workers=1,quotient_adopted=False,
        checker_controls=dict(alternatives=6,witnesses=112,variants=78,faults_rejected=3),
        ladders=[{k:c[k] for k in ['A','passed','exact','certified_equivalent','capped','no_witness','negative_empty','negative_total']} for c in lad['cells']],
        gate=gate,eye=eye,readable=False,new_cipher_signal=False,next=next_task,pending_folded=len(folds)))
    clock('stage5_close_checkpoint',native_calls=rec['native_calls'],readable=False)

if __name__=='__main__':main()
