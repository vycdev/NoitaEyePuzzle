"""Lane1 closeout: report, pending handoffs, ledger and existing research node."""
from fs1020_common import *
import re
NEXT='Build c0-compatible natural opening menus and power-test them on fresh synthetic plants before another recovery gate.'

def main():
    checkpoint('stage5_documentation_before')
    recount=read(R/'RECOUNT1020.json');audit=read(R/'ROLE_CERTIFICATE_AUDIT1020.json');menu=read(R/'MENU_GEOMETRY1020.json');sec=read(R/'SECONDARY1020.json')
    assert read(R/'GATE1020.json')['status']=='NOT_ADMITTED_POWER_FAILED'
    success=next(r for r in audit['rows']if r['owner_threshold_with_constructive_proof']);cert=success['constructive_role_certificate']
    lines=['|Consumer / role|Positive calls|Complete keys|Frozen passes|Positive caps|', '|---|---:|---:|---:|---:|']
    for row in sec['cells']:
        hs=sum(z['summary']['hits1020']for z in sec['positives']if z['role']==row['role']and z['label']==row['label'])
        lines.append(f"|{row['label']} / {row['role']}|{row['called']}|{hs}|{row['successes']}|{row['caps']}|")
    note=f'''# First-symbol framing for the A4 puzzle family — step1020

Readable text appeared only in synthetic tests. **No owner gate, Eye search or Eye-parent-null search ran.** The leading-family consumers already validate all1,027 retained body symbols; their supplied plaintext information is concentrated in151/188 opening positions. This task tests the omitted c0 separately.

Start **2026-11-04T16:33:27Z**. Stage0 core pins finish at5.14minutes, role controls at13.89minutes, role freeze at16.64minutes, primary pilot at30.44minutes, and the complete companion at88.63minutes. CLOCK1020 records every boundary and native call start. One serial numerical worker; every elapsed UTC second is conservatively charged, with a final120-second administrative allowance. The200-machine-minute ceiling reserves20minutes for closeout; the awake ceiling is four hours. No helper remains after the completed subprocess sessions.

## Exact roles and proofs

|Role|A27|A30|Exact declared scope|
|---|---|---|---|
|OFF|OPENING_INFEASIBLE|OPENING_INFEASIBLE|Initial physical deck rotation by numeric c0; both signs.|
|KEY|OPENING_INFEASIBLE|OPEN|One A4 pre-action indexed by c0 mod A, without an emitted symbol.|
|CT|OPEN|OPEN|c0 is the first ciphertext, emitted by an extra unknown leading plaintext letter.|

For OFF, offsets50,80,63 already give a parity contradiction: no one initial card can occupy a reader in all three rotated decks. Four complete83-site checks agree. A single common rotation/pre-action can be absorbed into free naming; the body-specific open witnesses cannot. Arbitrary c0 maps, card-named offsets, keyword-phase changes and multiple hidden actions remain outside these three definitions.

For KEY/A27, all729words are covered. There are1,513 first-output options, only five word/card/card pairs surviving two common outputs, and zero legal third outputs for the six-body branch. The full exact tree agrees at2,247nodes. KEY/A30 and both CT alphabets have synthetic witnesses reproducing every2/5/9/20/24fork, named with the supplied c0 values and independently re-encrypted. The same retained first ciphertext decodes differently across bodies in these witnesses, disproving absorption into one common base reset. The1008 common-leading-letter gauge does not remove different per-body pre-actions. See PROOFS1020, THEORY_CHECK1020 and ROLES1020.

## Adapters, controls and power

The tolerant adapter initializes every ordinary and joined oracle with the KEY pre-action. CT prepends each c0 and an unconstrained zero-cost leading slot before the existing crib. LDS/ANNEAL use the same role semantics. No original engine, table, encrypter or1011checker was changed.

**48complete reduced-set comparisons** cover all four toy A4 words and all720namings per case, with separate forward-card enumeration:12cases per role for the tolerant consumer and12for LDS. **18supplied-key controls** recover complete messages across A4, LDS and ANNEAL. The corrected framing harness rejects all **6distinct native faults**, three per role. The initial wrong-role probe aliased omission; its receipt is preserved and FAULT_SUPPLEMENT1020 supplies actual KEY/CT swaps, off-by-one c0 and omission checks.

Each CT cohort has2A27+2A30 plants; KEY has2A30 plants. Its requested A27 companions cannot exist by the exact proof and receive no recovery credit. Plants have synthetic role-conditioned opening/fork headers, followed by newly seeded public-book windows. They are not nine continuous natural documents, and their role-dependent guesses are not assumed to occur in the old Eye menus. All native outputs are sealed before their corresponding answer comparison; the secondary companion follows the already graded primary with its source/solver settings unchanged. This is procedural separation, not OS-enforced blindness.

A4/188/e1 returns **0/4CT and0/2KEY**, all six positive calls capped at60seconds. Its paired unchanged c0-dropping consumer exhausts **6/6EMPTY**. All **6wrong-c0 entries and8keep-c0 synthetic nulls exhaust EMPTY**, with zero keys/caps. The nulls use the unchanged959full-framed masks, protected isomorphs/borders, histograms, forks and no-double law.

The151-letter companion uses300seconds per positive:

{chr(10).join(lines)}

No secondary negative is started because neither frozen positive cohort reaches the required2recoveries. These unrun negatives are not empty. Every cap remains UNKNOWN for family exclusion.

The one LDS output is **{cert['correct']}/{cert['total']}={100*cert['correct']/cert['total']:.5f}%**, with all1,027retained body letters correct and only the nine extra leading letters changed. The original1011 common-leading checker leaves this outside its frozen class, so the sealed table retains zero passes. A constructive body-specific extension was written and hash-recorded before the secondary answer seal; eight independent supplied-key variants and24faults validate it. Its single common initial-deck transform makes all nine entire post-c0 decks equal and re-encrypts the observed c0 and every body exactly under legal keys. ROLE_CERTIFICATE_AUDIT1020 certifies that selected alternative without replacing the sealed grades. Even counting it under the owner's98%rule gives only **1/4**, below the2/4pilot threshold and the later3/4owner gate. No eligibility changes.

With each planted true key supplied but c0 dropped, **all54body paths contradict at body position1** (zero-based0). This is a true-key wrong-framing statistic; the historical roughly18-symbol Eye/null depth concerns fitted alternative keys and is a different measurement. The new numbers alone do not explain that historical observation.

## Frozen-menu obstruction and gate boundary

For a fixed card and one desired next plaintext letter, at most two distinct preceding A4 actions can place the card at that reader: nonexceptional complement rotations are injective because3is coprime to56/53, and the exceptional action adds at most one. Thus three equal retained first plaintext letters under distinct CT leaders, or three different KEY pre-actions attached to the same retained first letter, refute a guess using public geometry alone.

All **1,534A27 and1,480A30** eligible frozen1013real/D1guesses fail these necessary first-letter conditions for CT and KEY. No Eye arrays or key fitting are used in this menu-only theorem. It closes those exact plaintext assumptions, not the open roles on unrestricted plaintext. The tolerant e1menus are not closed by this exact-letter argument. Any future c0 gate must address this information mismatch instead of assuming the old shared-first-letter menus transfer automatically.

GATE1020 is **NOT_ADMITTED_POWER_FAILED**; no protocol was falsely presented as a pre-plant freeze, and gate plants/calls are0. EYE_RUN1020 is unadmitted, with **0Eye calls,0Eye-parent-null calls,0keys and0caps**. The933packet receives only its matching92163ee3hash; its arrays are never parsed. REQUEST_DRAFT_1020 retains exact untouched ranks and hashes for MENU1015and the1013menus, explicitly unadmitted and unsubmitted. No40-minute actual-input arm starts.

## Source and preservation qualifications

Twelve public books were reserved, four used for pilots and eight only for possible gates. The initial exclusion helper missed explicit `used_ids` fields. The closing140-manifest audit flags **79710**, used by CT_A30_p1andKEY_A30_p1, and unused reserved gate book **79728** in SOURCE_AUDIT1018. That exact metadata hash already existed at freeze. Keys/windows are new, but independent-book freshness is not claimed for those Finnish cases and they earn no fresh-source gate credit. The English selected book79907is not flagged. SOURCE_QUALIFICATION1020 preserves the original declarations, repairs the prospective selector and prevents overwriting a frozen source draw. No failed role is retried to hide the qualification.

Initial filename discovery was broader than the exact-path rule; no scratch/private fixture or historical Eye answer was opened or hashed. Initial freshness inspection included1013local git metadata; subsequent1013data reads use lane3only, and950reads use lane2only. The A27-v3scorer asset supplement was late (after the initial20-minute pin target); it corrected an adapter/scorer naming confusion before any gate or Eye use. Initial receipts remain preserved. No1018/1019script/results path, jl964path or job copy was edited. Pending1018/1019handoffs are folded separately; their reported grades and unresolved controls remain qualified as reported.

No game/save/login, private fixture, historical Eye answer, global install, contact, external research post, unrelated-process intervention, persistent system/power change or power/event-log audit occurred. All temporary/cache/bulk writes stay under this task's ignored generated directory. All30starting/supplement pins remain unchanged. No new cipher SIGNAL, Tier2promotion or general A4exclusion is claimed.

## Recount and owner-request part B

The independent saved-input/table/forward-card/physical recount verifies **{recount['native_calls']}native calls**, **{recount['witnesses']}witness records**, **{recount['decoded_characters']:,}decoded character instances**, including **{recount['fullsize_witnesses']}full-size witnesses / {recount['fullsize_characters']:,}characters**. These are replay instances, not independent recovered plaintexts. There are17positive recovery caps,14primary wrong/null empties,6paired baseline empties and6native fault empties. All six planted packets and eight nulls regenerate byte for byte; all eight nulls are independently recertified. Pure geometry/certificate checks and the one unavailable development-probe output are counted separately from native recovery calls in DEVELOPMENT1020and the manifest. REPRODUCE gives the offline commands.

**Part B handoff, not started:** whole-message rearrangement before enciphering should receive a separate finite model/source/menu freeze for block, columnar, rail, reversal, interleave and end-of-message-key variants. A4/188, relation, LDS and ANNEAL validate entire ciphertext bodies in original front-to-back order; their supplied plaintext coordinates presume the guessed opening is at the front. A moved opening requires transformed crib coordinates and consistent full-body state history. This is blindness to a moved opening, not evidence that suffix ciphertext is ignored. Use fresh full-message synthetic power controls, exact independent inverse/reencryption and matched negatives; pass a new owner gate before any actual-input fit. Do not begin partBhere.

NEXT: {NEXT}
'''
    # Improve mechanical typography without rewriting frozen historical receipts.
    note=re.sub(r'(?<=\d)(?=[A-Za-z])',' ',note)
    (ROOT/'notes/FIRST_SYMBOL_FRAMING_20261104.md').write_text(note)
    summary='''## Daily summary — November 4, 2026 (UTC), step1020

We tested whether each message's first symbol tells the card puzzle how to start.
Simple numeric rotations cannot match the published starts, while a starting action remains possible with30letters and an extra encrypted letter remains possible with both alphabets.
The slower language search recovered one made-up message apart from nine first letters that can change without changing its encrypted form.
No recovery test passed, so no new gate or Eye search ran, and the closing audit flagged one previously listed Finnish source book.
Future first-symbol tests need different guessed openings because all3014older language-guided guesses contradict these starting rules.

'''.replace('with30','with 30').replace('all3014older','all 3,014 older')
    ledger='''<!-- BEGIN_STEP1020 -->
## Step1020 — First symbols in free-naming A4

|Date/tier/ID|Hypothesis and expected observation|Test|Result and scope|
|---|---|---|---|
|2026-11-04/Tier1/1020-OFF|Numeric c0 rotation permits a common first output.|Parity proof and both-sign83-site intersections.|NOTHING / declared role impossible for A27/A30; all namings/texts covered.|
|2026-11-04/Tier1/1020-KEY|One c0 mod A pre-action accounts for the opening tree.|All729A27words; synthetic A30full-tree witness.|A27 impossible:5two-output roots,0third outputs; A30OPEN.|
|2026-11-04/Tier1/1020-CT|c0 is an extra unknown leading plaintext output.|Two full-tree synthetic witnesses and exact physical replay.|OPEN in both alphabets; not absorbed by one common naming/reset.|
|2026-11-04/Tier1/1020-controls|Role adapters preserve every legal reduced answer.|48complete sets;18full supplied-key calls;6distinct native framing faults.|PASS;158tiny witness records;18full controls;6/6faults caught; no recovery credit.|
|2026-11-04/Tier1/1020-A4-power|188/e1 role-aware recovery beats c0 omission.|CT4plants,KEY2admissible plants;6paired baselines;14wrong/null calls.|UNCLEAR /0/6positive keys,6caps;6baseline and14negatives EMPTY; KEY/A27plants impossible.|
|2026-11-04/Tier1/1020-language-power|151-letter LDS/ANNEAL can handle c0 roles.|12positive calls at300s; frozen selection, separate seal.|UNCLEAR /LDS1CTkey/4,KEY0/2;ANNEAL0/6;11caps; no frozen pilot pass.|
|2026-11-04/Tier1/1020-equivalence|Different per-body leaders share a provable naming transform.|Pre-answer constructive proof;8supplied-key variants+24faults.|Selected LDS text1027/1036=99.13% certified; sealed common-leading grade remains0, effective1/4 still fails.|
|2026-11-04/Tier1/1020-old-menus|Unchanged151-letter opening guesses transfer to c0 roles.|Exact first-letter action multiplicity bound;3014menus.|NOTHING /1534A27+1480A30guesses incompatible with CT/KEY; no Eye-array read/fit.|
|2026-11-04/Tier1/1020-gate-eye|Only a passing frozen pilot admits a fresh gate.|Explicit no-admission receipts and untouched rank/hash draft.|NOT_RUN /0gate,0Eye,0Eye-parent-null calls;0keys/caps; no cipher SIGNAL.|
|2026-11-04/Tier1/1020-source-audit|Book reservations exclude prior-used sources.|Closing committed metadata audit and exact original-hash comparison.|QUALIFIED /79710pilot source and79728unused gate source were already in used_ids; no fresh-source gate credit.|
|2026-11-04/Tier1/1020-partB-handoff|Whole-message rearrangement can move the guessed opening.|Future block/columnar/rail/reversal/interleave/end-key power protocol.|NOT_STARTED /A4,relation,LDS,ANNEAL use full ciphertext but anchor cribs at the front; transform crib coordinates before fresh gates.|

[Report](FIRST_SYMBOL_FRAMING_20261104.md); receipts: results/first_symbol_framing_1020_20261104/. True-key omission contradicts at position1 in all54bodies; historical fitted-depth18 is a different statistic. The shared98%plus-equivalence owner rule and all historical receipts stay intact.

NEXT: '''+NEXT+'''
<!-- END_STEP1020 -->

'''
    pending=sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md'));folded=[];foldtext=''
    for p in pending:
        raw=p.read_text()
        def relink(m):
            target=m.group(1)
            if '://'in target or target.startswith(('#','/')):return m.group(0)
            base,sep,anchor=target.partition('#');dest=os.path.relpath(p.parent/base,ROOT/'notes')
            return ']('+dest+(sep+anchor if sep else'')+')'
        text=re.sub(r'\]\(([^)]+)\)',relink,raw)
        foldtext+='## Folded completion handoff — '+p.stem+'\n\n'+text+'\n\n'
        folded.append(dict(path=str(p.relative_to(ROOT)),sha256=sha(p),bytes=p.stat().st_size,folded_text_sha256=hashlib.sha256(text.encode()).hexdigest()))
    foldtext+='Lane1 qualification: step1019 reports its A30 gate PASS with one unresolved negative. Its handoff and count are retained as reported, not described as exhaustive emptiness or transferred into1020authorization. The1020rule requires every negative to exhaust EMPTY.\n\n'
    ideas=ROOT/'notes/IDEAS.md';old=ideas.read_text();assert '<!-- BEGIN_STEP1020 -->'not in old
    ideas.write_text(summary+ledger+foldtext+old)
    for p in pending:p.unlink()
    write(R/'LEDGER_FOLD1020.json',dict(files=folded,deleted_after_exact_fold=True,pending_after=[p.name for p in (ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')]))
    mp=ROOT/'data/research-map.json';data=read(mp);node=next(n for n in data['nodes']if n['id']=='short-rule-free-naming-crib')
    node['description']+=' Step1020 separates numeric c0 rotations, c0-indexed pre-actions and extra leading ciphertext under free naming.'
    node['observed']=re.sub(r'Folded1019remains IN_PROGRESS[^.]*\.', 'Folded1019completion reports A27gate4/4 and A30gate3/4, with one unresolved FI negative retained as reported;3014Eye and12056null entries empty,0keys/caps.',node['observed'])
    node['observed']+=' Step1020: OFF impossible at A27/A30; KEY impossible at A27 and open at A30; CT open at both. A4power0/6, LDS emits1/6, ANNEAL0/6;17positive caps. A constructive role-leading certificate proves the sole LDS result1027/1036=99.13%, still only1/4CT; no gate/ Eye calls. All3014frozen151-letter guesses are first-letter-incompatible with these roles.110native calls,177witness records,20814character replays and8null recertifications pass; source79710and unused79728already appear in a prior used_ids list.'
    node['limits']+=' Step1020 opening headers are synthetic role-conditioned, not unrestricted natural prose. One Finnish source book loses independent-book freshness; no source-qualified gate credit is inferred. The old exact151-letter menus do not transfer to c0 roles. New role certificates do not overwrite sealed1011/1020grades; caps remain UNKNOWN.'
    node['next']=NEXT
    node['rule']+=' Step1020requires2/4owner-rule pilot recoveries with all required negatives EMPTY before any separately frozen3/4owner gate. No variant is admitted.'
    for label,path in [('Step1020roles and scope','notes/FIRST_SYMBOL_FRAMING_20261104.md'),('Exact first-symbol proofs','results/first_symbol_framing_1020_20261104/PROOFS1020.md'),('First-symbol independent recount','results/first_symbol_framing_1020_20261104/RECOUNT1020.json'),('First-symbol source qualification','results/first_symbol_framing_1020_20261104/SOURCE_QUALIFICATION1020.json'),('Folded1018completion','notes/MARATHON75_CRIB_CUTS_20261104.md')]:
        if not any(e['path']==path for e in node['evidence']):node['evidence'].append(dict(label=label,path=path))
    mp.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
    (ROOT/'README.md').write_text('''# Noita Eye Messages

**Step1020: first-symbol roles; readable text only in synthetic tests.**

Numeric c0 deck rotations are impossible. A first-action role remains open for30letters, and extra leading ciphertext remains open for27/30letters. The primary consumer recovered0/6plants; LDS produced one99.13%proven-equivalent result; ANNEAL recovered0/6. No pilot passed, so no new gate or Eye search ran. All3014old151-letter guesses also contradict these roles' first-letter geometry. A Finnish pilot source-book qualification is retained in the report.

Details: [report](notes/FIRST_SYMBOL_FRAMING_20261104.md), [proofs](results/first_symbol_framing_1020_20261104/PROOFS1020.md), [recount](results/first_symbol_framing_1020_20261104/RECOUNT1020.json), [ledger](notes/IDEAS.md), [research map](research-map.html). Folded completions: [Marathon75](notes/MARATHON75_CRIB_CUTS_20261104.md), [hybrid naming](notes/HYBRID_NAMING_20261104.md). Historical [tolerant windows](notes/TOLERANT_WINDOWS_20261104.md) and all owner rules remain preserved.

NEXT: '''+NEXT+'\n')
    checkpoint('stage5_documentation_checkpoint',folded_pending=len(folded))
if __name__=='__main__':main()
