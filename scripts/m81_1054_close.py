"""Lane1 ledger fold, compact report, map update and artifact closeout."""
import sys;sys.dont_write_bytecode=True
from m81_1054_common import *
def rebase_links(text):
    return text.replace('](../../results/','](../results/').replace('](../MAP_','](MAP_').replace('](../notes/','](')
def main():
    clock('stage5_closeout_start')
    eye=read(R/'EYE1054.json');assert all(x['status']=='EYE_EMPTY' for x in eye['models'])
    rec=read(R/'RECOUNT1054.json');assert rec['status']=='PASS'
    proposal=read(R/'PROPOSALS1054.json');pilot=read(R/'PILOT1054.json');gate=read(R/'GATE1054.json');screen=read(R/'SCREEN1054.json')
    ideas_path=ROOT/'notes/IDEAS.md';ideas=ideas_path.read_text();folds=[]
    for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        raw=p.read_bytes();text=raw.decode('utf-8-sig');tag=p.stem
        oid=subprocess.run(['git','rev-parse','HEAD:'+str(p.relative_to(ROOT))],text=True,capture_output=True)
        row=dict(path=str(p.relative_to(ROOT)),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),original_text=text,git_blob=oid.stdout.strip() if oid.returncode==0 else None)
        marker='<!-- FOLD1054 '+row['sha256']+' -->'
        if marker not in ideas:
            ideas+='\n\n'+marker+'\n## Delivered lane handoff — '+tag+'\n\n'+rebase_links(text)+'\n';row['status']='FOLDED_VERBATIM_WITH_RELATIVE_LINK_REBASE'
        else:row['status']='ALREADY_FOLDED_SAME_SHA'
        folds.append(row);p.unlink()
    write(R/'LEDGER_FOLD1054.json',dict(folds=folds,original_sha256_preserved=True,protected_outputs_opened=False,qualification='Pending1050/1053 handoffs are explicitly authorized ledger inputs; no referenced protected job path or process is followed. Prior1050 history remains; this delivered addendum retains its3 UNKNOWN caps.'))
    daily='''<!-- BEGIN_DAILY_STEP1054 -->
## Daily summary — November 5, 2026, step 1054

We proposed twelve routes away from the stalled card-naming search, including eight new finite recipes and four duplicates that we dropped.
Two arithmetic puzzles passed the required pattern checks and each recovered all four invented pilot texts exactly.
Both fresh recovery tests passed all four cases, with every remaining first-letter difference proved to produce exactly the same puzzle symbols.
The two permitted searches of the Eye Messages and all eight shuffled comparisons found no legal key or readable puzzle text.
The next useful task is to test a short-crib constraint solver for these source-context arithmetic puzzles when the glyph coordinates are unknown.
<!-- END_DAILY_STEP1054 -->

'''
    lines=['<!-- BEGIN_STEP1054 -->','## Step 1054 — Marathon 81: arithmetic context routes','','|Date / tier / proposal|Mechanism, prediction and concrete test|Result and scope|','|---|---|---|']
    for row in proposal['proposals']:
        id=row['id'];mechanism=row['mechanism'].replace('|','/')
        if row['decision']=='DROP_DUPLICATE':result='DUPLICATE / not tested; '+row['mechanism']+' Correct key-domain bookkeeping is in DOMAIN_CORRECTIONS1054.'
        elif id in ['QROW','TRIROW']:
            g=next(x for x in gate['models'] if x['model']==id);pg=next(x for x in pilot['models'] if x['model']==id)
            correct=[x['correct'] for x in gate['grades'] if x['model']==id]
            result=f'NOTHING / EYE_EMPTY: screen2/2, pilot{pg["owner_passes"]}/4 exact, gate{g["owner_passes"]}/4 owner passes ({correct}/1027),0/4 gate null emissions; Eye0/{82**3*83} keys, four Eye-parent nulls0 keys. Finite numeric-coordinate family only; no broad exclusion or SIGNAL.'
        else:
            s=next(x for x in screen['models'] if x['model']==id)
            fs=[','.join(k for k,v in c['facts']['checks'].items() if not v) for c in s['cases']]
            result='NOTHING / KILLED_FROZEN_SOURCE_OR_FACTS: failures '+str(fs)+'; shifted pairs '+str([c['facts']['copies'] for c in s['cases']])+'/18. Bounded source-mask failure is not an impossibility proof; no pilot, gate or Eye call.'
        lines.append(f'|2026-11-05 / Tier1 /1054-{id} /{row["novelty"]}|{row["persona"]}: {mechanism} Test: {row["concrete_test"]} Nearest prior: {row["nearest_prior"]}|{result}|')
    lines+=['','[Report](MARATHON81_20261105.md); [pilot](../results/marathon81_1054_20261105/PILOT1054.json); [gate](../results/marathon81_1054_20261105/GATE1054.json); [Eye runs](../results/marathon81_1054_20261105/EYE1054.json); [independent recount](../results/marathon81_1054_20261105/RECOUNT1054.json).','','NEXT: Build and power-test a synthetic-only48-letter constraint solver for source-context arithmetic with unknown glyph coordinates.','<!-- END_STEP1054 -->']
    assert '<!-- BEGIN_STEP1054 -->' not in ideas
    ideas_path.write_text((daily+'\n'.join(lines)+'\n\n'+ideas).rstrip()+'\n')
    # Update an existing finite-key gate node, retaining all historical qualifications.
    map_path=ROOT/'data/research-map.json';data=read(map_path)
    n=next(x for x in data['nodes'] if x['id']=='small-key-recovery-gate-controls')
    n['observed']+=' Step1054 Marathon81:12 proposals,8 scoped new/4 dropped duplicates; QROW/TRIROW source-context arithmetic each passes2/2 full-mask/18-isomorph screens,4/4 exact pilots and4/4 owner gates. QROW gate correct1018/1027/1027/1018; TRIROW1027/1018/1027/1027. Every residual is a certified body-first-character equivalence. Both one-shot Eye censuses and8actual-parent nulls return0legal keys across45,763,544keys/call; independent forward-chart full censuses agree. No readable Eye text.'
    n['limits']+=' Step1054 is A27, canonical numeric glyph coordinates, two explicit mod82 predecessor-row families, artificial joins of fresh public prose windows and a frozen bounded mask-conditioning source. No A4/CL naming sampler or opening menu is tested. The six screen failures apply only to their recipes/source draws; no general source-context or cipher-family exclusion. Sealing is procedural within one executor; no language judge. Initial filename-only discovery was overbroad, with no protected contents opened; source-preflight and dropped-row domain corrections are retained.'
    n['next']='Build a synthetic-only48-letter constraint solver for source-context arithmetic with unknown glyph coordinates; require powered controls before any new Eye proposal.'
    n['evidence'] += [dict(label='Step1054 two owner gates and two finite empty Eye runs',path='notes/MARATHON81_20261105.md'),dict(label='Step1054 independent call/witness/character recount',path='results/marathon81_1054_20261105/RECOUNT1054.json')]
    data['updated']='2026-11-05';data['history'].insert(0,dict(date='2026-11-05',summary=f'Step1054 Marathon81:12 proposals,8 new/4 duplicate,2 kept; both pilots4/4 exact, both owner gates4/4 with leading equivalence; two45,763,544-key Eye domains and8matched nulls empty; no readable Eye text. Independent recount{rec["primary_calls"]}primary+{rec["independent_calls"]}checker calls; delivered lane handoffs folded with original SHA receipts.'))
    write(map_path,data)
    (ROOT/'README.md').write_text('''# Noita Eye Messages

**Marathon81: two new arithmetic decoders pass their synthetic recovery gates; both Eye searches are empty.**

Twelve proposals included eight scoped new recipes and four dropped duplicates. Two source-context arithmetic models reproduced all18 shifted copies,36 opening forks and the complete49-position E1/W1 mask on synthetic prose. Each recovered4/4 pilot texts exactly and passed4/4 fresh owner gates; all remaining first-letter differences are certified ciphertext-equivalent.

Each single frozen Eye run exhausted45,763,544 legal key tuples, with four certified Eye-parent nulls searched first. Both Eyes and all eight nulls yielded zero keys, and the independently written forward-chart census agreed. No readable Eye text appeared; these are finite numeric-coordinate results, not a family exclusion.

[Report](notes/MARATHON81_20261105.md) · [Gates](results/marathon81_1054_20261105/GATE1054.json) · [Eye runs](results/marathon81_1054_20261105/EYE1054.json) · [Recount](results/marathon81_1054_20261105/RECOUNT1054.json) · [Ledger](notes/IDEAS.md) · [Research map](research-map.html)

Delivered1050/1053 handoffs are preserved with their original hashes in [the fold receipt](results/marathon81_1054_20261105/LEDGER_FOLD1054.json). Step1050 retains its three unresolved caps; step1053 stopped before a recovery pilot because one plant missed its250-position tie-coverage prerequisite.

NEXT: Build and power-test a synthetic-only48-letter constraint solver for source-context arithmetic with unknown glyph coordinates.
''')
    now=dt.datetime.now(dt.timezone.utc);elapsed=(now-START).total_seconds()/60
    charge=elapsed+3
    model_lines=[]
    for model in ['QROW','TRIROW']:
        gs=[g for g in gate['grades'] if g['model']==model]
        model_lines.append(f'|{model}|4/4 exact|4/4; '+', '.join(str(g['correct']) for g in gs)+' /1027|0/4|0/'+f'{82**3*83:,}'+'|0/4|')
    report=f'''# Marathon81 — step1054, lane1

No readable Eye text appeared. Both powered arithmetic-context candidates pass their fresh owner gates, then each frozen Eye run exhausts its complete **{82**3*83:,}-key** domain with **zero legal keys**. All eight matched Eye-parent nulls are also empty. This supplies no Eye/null contrast, cipher SIGNAL, Tier2 promotion or broad family exclusion.

Start **{START.isoformat()}**; closeout snapshot **{now.isoformat()}**, **{elapsed:.3f}** measured awake minutes. Every elapsed second is conservatively charged as machine time; **{charge:.3f}/190 minutes** includes a three-minute final Git allowance. One serial numerical worker, one thread, no subagents; the four personas are reasoning roles of one executor. The original3.5-hour limit had not expired after the restart steering, so the conditional45-minute extension was unnecessary. The final CLOSEOUT receipt records the actual end. All stage deadlines were met, and no admitted scientific stage was left incomplete.

## Frozen proposals and source law

The unused personas are **forensic palynologist, speech audiometry technician, fermentation kineticist and tidal-pool ecologist**. Exact role names were searched against IDEAS and every earlier marathon note; M61–80 persona/duplicate tables were read into the pinned review. Twelve proposals contain **8 scoped NEW /4 DUPLICATE**, with **2 kept**. NEW concerns each complete finite recipe/consumer relative to the local ledger, not invention of accumulators, context state, modular arithmetic or multi-voice coding. PROPOSALS1054 was committed/pushed before tests. No A4/CL naming sampler/prior, guessed natural opening menu, complete public-structure naming, zero-letter card filter or1053 passage-tie arm was tested.

For QROW and TRIROW, plaintext ranks a=0..26, previous plaintext b, output state z in F83. Reset z=q,b=0; emit z←z+k[1+(a+h(b))mod82]mod83, then b←a. QROW has h(b)=u*b+v*b²mod82; TRIROW has h(b)=u*b(b+1)/2+v*(bmod3)mod82. k=1..82,u/v=0..81,q=0..82 are all unknown. Their full nominal domain is82³*83={82**3*83:,} (**{math.log2(82**3*83):.6f} bits**), split into unknown scalar/reset{math.log2(82*83):.6f} bits and unknown context-row coefficients{math.log2(82**2):.6f} bits. Both parts are searched; no key field is supplied. Labels use canonical numeric coordinates; there is no card deck or free naming table. The production solver enumerates82³*27={82**3*27:,} first-symbol starts and derives q; every omitted q has an illegal first symbol. The independent checker explicitly enumerates all q.

Nonzero increments prove no adjacent doubles. Following the first output of a copied passage, both histories have the same preceding source character; all later increments agree, so the whole emitted span differs only by one translation. This proves shifted equality-pattern transport. It does not predict that actual Eye passages are literal plaintext copies. The first49 E1/W1 cells are24 equal,4 different,4 equal,4 different,13 equal. This mask is reproduced by a frozen maximum10,000-draw natural four-character-window constructor, not assumed automatic.

Natural source runs are verbatim normalized windows with disclosed joins. The18 synthetic copied pairs are all34 characters, at nonzero offsets, in one three-body and one six-body group. All36 opening forks are imposed. Stage2 and pilots use fresh-at-reservation English novels PG1095/430; fresh gates use four different novels PG1268/2804/1872/3836. Source windows/keys use separate1054xxxxxx seed streams. The conditional copied-window source is neither spontaneous continuous prose nor evidence that the Eye plaintext follows this source law.

Stage2 has16 fixed parents. QROW/TRIROW each pass2/2:83 labels, zero doubles, Pearson<=180/max count<=35,36 exact forks,18 full isomorph pairs, exact49-cell mask and injective27-way local inverses. LAG2 copies6/13 of18; WORDAGE3/3; RANKHIST,VOICE2,GAPLEASE,LOCALRANK0/0. Several also fail mask construction, forks or local injectivity. They are dropped without a pilot. Bounded source-construction failure is not a proof of model impossibility. DIFF83,LENGTHDECK,OPENBOOK,PASSAGETIE are dropped duplicates/out-of-scope proposals with zero new coverage. The original four duplicate rows accidentally inherited generic domain fields; DOMAIN_CORRECTIONS1054 corrects their bookkeeping while preserving the frozen catalogue and every tested domain.

## Controls, sealed pilots and owner gates

**24 complete reduced answer sets** at5 labels/2 source symbols compare the production inverse search with independent exhaustive source-word forward enumeration over all320 keys/case. **Six sensitive semantic faults** are caught: discarded previous plaintext, wrong row modulus and ignored last character, once per model. **Eight supplied-key truths /8,216 characters** pass the production finalizer and separate physical replay. Two exposed full-size development censuses return legal keys. An independently written forward-chart census also agrees on all24 reduced sets and every34 full development/pilot/gate census before Eye access; it uses no modular inverse or first-source-rank enumeration.

Pilots contain4 plants+4 certified nulls/model; all16 production outputs are sealed before answer grading. Both recover **4/4 exact**, zero null key emissions. Fresh owner gates separately freeze model, framing, sources, solver,60-second/call budget, inputs/nulls and success before generation, and seal all16 outputs before grading. Selection is the lexicographically smallest complete legal(k,u,v,q), without a language score or readability judge.

|Model|Pilot|Gate correct characters|Gate null emissions|Eye legal keys|Eye-parent nulls|
|---|---|---|---|---|---|
{chr(10).join(model_lines)}

QROW is exact2/4 and TRIROW3/4 in the fresh gates; both pass the owner rule4/4. Every nonexact case differs only at the nine body-first characters:1018/1027=99.124%, with every residual certified. Both legal keys independently re-encrypt both full nine-body texts to exactly the same ciphertext. All complete-census key alternatives are separately decoded/replayed, and singleton plaintext classes require exact recovery. This is the owner98%+proven-equivalence gate, not a relaxed language score. Same-executor answer separation is procedural; no OS-enforced blindness or independent-human review is claimed.

## Single frozen Eye runs

EYE_FREEZE1054 and both passing gates were pushed/authenticated before actual-input access. The canonical959 packet is authenticated and used only in Stage4. All eight actual-parent nulls run before either parent; null outputs are sealed and pushed first. Each parent has one production search and one independently implemented forward-chart verification in its frozen run. No model, key domain, framing, source, acceptance rule or budget changes. Primary calls retain the same60-second gate cap; each candidate including independent checks remains below20 minutes. No request draft is needed.

The unchanged1030/947/759 null kernel preserves exact per-body histograms, all83 labels, no doubles, all36 openings, every detected isomorph under one common permutation and fixed borders; the task adapter additionally fixes the first49 E1/W1 cells and checks the full mask. It requires>=30 total changes and>=10% free changes. Declared synthetic coordinates are not asserted as actual source passages. Nulls are feasibility-conditioned, without a mixing/exchangeability guarantee. Each Eye and all four of its nulls have0 legal keys; emptiness gives no contrast and no readable output. Each finite numeric-coordinate family is settled only under its exact hypotheses.

## Independent recount and preservation

RECOUNT1054 independently authenticates **{rec['primary_calls']} primary native calls** and **{rec['independent_calls']} forward-chart calls**, including all seven mutant calls, six detected semantic faults and every complete key-set comparison. Primary starts total **{rec['primary_starts']:,}**, independent whole-key visits **{rec['independent_whole_keys']:,}**. A separate arithmetic evaluator decodes and physically re-encrypts every lawful primary witness: **{rec['physical_witnesses']} witnesses /{rec['physical_reencrypted_characters']:,} characters**; Eye witnesses/reencrypted characters0/0. Pilot/gate selected texts independently re-encrypt8,216/8,216 characters. Fault outputs receive no legal-witness credit. Three compiler calls and ten public source-fetch attempts are recorded. Generator rejection draws/offsets are preserved separately, not miscounted as recovery calls. No numerical child remains at delivery.

The source audit covers1,010 permitted committed metadata records/256 unique blobs initially, with a separate all-lane refresh before fresh gate books. Corrected1035 protected prefixes are excluded in Git before metadata discovery.1009 has no independent committed source manifest; its public report explicitly reuses1004/1002 sources, both covered. Protected1015/1045/1050 and excluded1047 are conservatively covered by inherited reservation unions, without opening their paths/trees/status. No undocumented complete direct-metadata coverage is claimed. All actual-use book IDs and raw/normalized/collapsed hashes are disjoint from the permitted prior union. No referenced protected alias is followed.

Qualifications remain visible. Initial filename-only discovery over results was too broad and displayed protected names; no protected content was opened or hashed. A first checkpoint named the not-yet-created report and failed safely; selecting existing paths fixed staging without rerunning research. The generic python command is absent, so all actual Python uses the owner venv. Initial source-title preflight rejected a bilingual dictionary and Swedish cookbook before planting; manual gate preflight also rejected Marlowe drama and prospectively replaced it with PG1268 before any gate plant, preserving the original source-only freeze. No model, seed, budget or grading changed. GATE_SOURCE_CORRECTION1054 and DOMAIN_CORRECTIONS1054 preserve these corrections. No private fixture, historical Eye answer, scratch tree, protected job process/tree, other-clone write, game/save/login, package/global install, contact/external research post, system/power setting or event-log access occurred. Git push is the requested repository delivery.

Lane1 folds every delivered pending row with original raw SHA256/text in LEDGER_FOLD1054, including1050 and1053, and deletes only those authorized pending files.1050 retains0 keys/3 UNKNOWN caps;1053 stops at tie coverage229/262 versus250 required per plant, before any decoder pilot. README, the five-sentence daily summary and the existing small-key research-map gate are updated; AGENTS.md does not grow. No pending next task is executed.

Compact receipts are under results/marathon81_1054_20261105. All corpora, input/answer packets, native binaries and full traces remain ignored in generated, with sizes/hashes and regeneration commands in GENERATED_MANIFEST1054. Eye input hashes are inherited from Stage4 receipts and not reopened for the closeout manifest/recount. Required map build/test, Python AST, whitespace and staged artifact-budget checks are recorded before final commit/push. Already-consumed Eye authorizations must never be replayed.

NEXT: Build and power-test a synthetic-only48-letter constraint solver for source-context arithmetic with unknown glyph coordinates.
'''
    (ROOT/'notes/MARATHON81_20261105.md').write_text(report)
    clock('stage5_ledger_report_complete',folded=[f['path'] for f in folds])
if __name__=='__main__':main()
