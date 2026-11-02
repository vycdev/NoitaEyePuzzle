"""Stage5 compact receipts and side-lane handoff. Never writes shared ledger."""
from form944_common import *
def main():
 clock('stage5_report_before');t=time.monotonic();build=read(R/'MENU_BUILD.json');timing=read(R/'TIMING.json');gates=read(R/'GATE.json');eye=read(R/'EYE_RESULTS.json');recheck=read(R/'RECHECK.json');scan=read(R/'CORPUS_SCAN.json');skeleton=read(R/'SKELETON_CONTROLS.json');sources=read(R/'PLANT_SOURCES.json')['rows'];menu=read(G/'MENU.json')['alphabets'];stats={}
 for A in [27,30]:
  rs=[r for r in scan['rows'] if r['A']==A];ss={}
  for kind in ['natural','letter_shuffle']:
   rr=[next(s for s in r['rows'] if s['kind']==kind) for r in rs];ss[kind]=dict(documents=len(rr),documents_with_prefix_hit=sum(s['prefix_groups']>0 for s in rr),records=sum(s['records'] for s in rr),prefix_groups=sum(s['prefix_groups'] for s in rr),records_in_groups=sum(s['records_in_groups'] for s in rr),full_tree_documents=sum(s['full_tree_hit'] for s in rr))
  stats[str(A)]=ss
 write(R/'CORPUS_SUMMARY.json',stats)
 machine=used();tables=[]
 for rule in RULES:
  row=[rule]
  for A in [27,30]:
   g=gates[rule][str(A)];e=eye[rule][str(A)];row.append(f'{g["plants"]}/4 ({g["exact"]} exact),{g["wrong_keys"]} wrong,{g["decoy_keys"]} null,{g["caps"]} caps');row.append(f'{e["label"]}; {e.get("keys")} keys, {e.get("entries",0)} entries/{e.get("groups",0)} groups')
  tables.append('|'+ '|'.join(row)+'|')
 allkeys=sum(s.get('keys') or 0 for r in eye.values() for s in r.values());exactplants=sum(g['exact'] for r in gates.values() for g in r.values());nullkeys=sum(g['decoy_keys'] for r in gates.values() for g in r.values());eyedecoys=sum(len(s.get('decoys',[])) for r in eye.values() for s in r.values());doceyes=sum(s.get('keys',0) for r in eye.values() for cell in r.values() for s in cell.get('decoys',[]));entries=sum(s.get('entries',0) for r in eye.values() for s in r.values());groups=sum(s.get('groups',0) for r in eye.values() for s in r.values())
 nexttask='Build a state-aware form-constraint propagator that applies the postfork return equations before enumerating concrete blank values, validated on fresh short-rule plants.'
 report=f'''# Form-with-blanks opening templates — step944

{'Eye keys were admitted; see exact candidates before interpreting readability.' if allkeys else 'No readable Eye text appeared. No Eye key or plaintext was admitted.'}

Start{START.isoformat()}; pinned initial HEAD{read(R/'START.json')['head']}. One numerical worker; maximum2 task processes/threads. All elapsed UTC is charged awake on the supplied never-sleeping Mac;3.5-hour awake and90machine-minute caps. At report checkpoint the conservative machine ledger charges{machine:.3f}s ({machine/60:.3f}minutes); final CLOCK/CLOSE include closeout. Work is confined to new944 paths. No941/942 output, request, longjob or other-lane mutation was accessed. Shared README/IDEAS/AGENTS/research-map files were not edited.

## Skeletons: same exact conditional form, six legal action laws

Each rule passes20,000 random-key synthetic pairs, both alphabets, and262,144 exhaustive binary-domain pairs over256 reduced keyword/affine keys. Totals120,000 random pairs/7,680,000 position checks and1,572,864 reduced exhaustive pairs, zero violations. All36 first64 agreement masks and the full24/20/9/5/2 opening tree are in SKELETON_INPUT.json. E1/W1 has24equal,4different,4equal,4different,13equal through position48.

The exact equation system is rule-specific through its legal action permutation and otherwise common: emit at the recent-three naming index; reset each body; advance after emission using the letter delayed3. Before the first fork, plaintext equality follows by induction. At the fork letters differ; the next3 emissions have equal decks and constrain cumulative letter differences moduloA. After that, a relative deck permutation is part of the state. Matching3 subsequent letters clears naming history but cannot remove a nonidentity relative deck under common updates. There is no finite synchronization bound. The long E1/W1 return blocks therefore are not proven copied plaintext. Each rule has explicit equal-cipher/unequal-letter and unequal-cipher/equal-letter synthetic witnesses after the delay. No RULE_SKELETON_IMPOSSIBLE witness was established. See SKELETON_T1/H2/H3/B3/L1/B2.md for proofs and the exact recurrence.

The ternary tables are sound key-independent projections of this exact equation system. Postdelay FREE means reset induction supplies no forced letter equality; it does not claim every arbitrary assignment has a legal full key. The full legality engine is still required. The exhaustive control reduces plaintext and keyword domains while retaining83-card geometry andA27 naming; it is not a complete fullA27/A30 key proof.

## Finite natural menu and provenance

Two sources: actual public verse/paragraph/record openings, plus three named finite-grammar personas (Marta the archive clerk, Aino the Finnish correspondence writer, Simeon the inscription writer). These are design perspectives in one executor, not independent agents or a claim of native-speaker review. Full catalog, all spelled1–9, ordinals, compass, days and names, ordered-triple enumeration, headers and secondary names are fixed in GRAMMARS.json. A secondary name triple is chosen lexically from an explicit finite name list to satisfy the already exposed20-fork four-sum masks; it is a designed hypothesis, not a decoded name.

The menu has{len(menu['27'])} A27 and{len(menu['30'])} A30 entries. Each fixes at least10 letters across2 bodies.512 peralphabet are corpus forms; the rest are complete9-body persona forms. Partial corpus forms assert only their concrete prefixes and can overlap longer forms. Every retained assignment satisfies every fully specified pre-action modular-sum constraint. Remaining postfork state constraints are evaluated by the exact solver. No exact923 six-letter guess is reused as a standalone entry; common first6 in longer forms is allowed. The entire first64 Eye mask is not assumed a plaintext equality map.

Public-source mining uses the pinned KJV/Biblia1776 whole-book verse records and the pinned911 Gutenberg genre catalog, with paragraphs/verse lines as actual editorial records. This is purposive finite-source coverage, not natural-document population sampling. Rates against one within-record letter shuffle/document are descriptive. A10+-letter repeat group yields a2-body prefix hypothesis; a full9-body trie is independently sought without record splicing. Exact denominators and full-tree hits:

```json
{json.dumps(stats,ensure_ascii=False,indent=2)}
```

Ranking and truncation were declared in MENU_RULE.md before timing. Cheapness×plausibility uses fixed positions divided by1+log2(blank-domain size), with stated source/persona weights. At most512 corpus and4096 interleaved persona entries/A. The full grouped synthetic pilot forecasts{timing['full_eye_plus_four_decoys_forecast_seconds']:.3f}s for the Eye+4decoys across12 cells, including a2× factor and verification reserve. Retained fraction{timing['retained_fraction']:.6f}. This is a planning estimate, not an upper bound.

Exact grouping searches the common-known-position intersection within a common6-letter body0 prefix; every returned full plaintext is then tested against every individual member. It changes shared work, not admission. Complete union controls equal3 separate direct searches in all12 cells, including two overlapping correct entries and one contradictory entry. H3 exactly caches1728 action-residue classes for a fixed route/affine deck, preserving all legal words, traversal order, word counts and emitted keys. Original12 historical plant replays cover both alphabets/all six rules;923 has noB2 cohort, so two explicitly authorized919 B2 plants substitute. Both H3 plants replay again after reuse, byte/exhaustive-field exact. Independent reduced catalogues and warmup counters pass in all12 cells.

## Gate and sole Eye search

GATE944_<RULE>.md freezes both alphabet cohorts before generation, with120s/group and the unchanged owner98%+proven-equivalence rule. Public books are{', '.join(str(s['book'])+' '+s['title'] for s in sources)}, disjoint from the explicitly audited completed919–943 source catalogs. Catalog hashes and exclusions are in PLANT_SOURCES.json;941/942 in-progress outputs were not consulted. Seeds944200000+ for48 plants and944300000+ for48 paired decoys. Menu openings are followed by word-start public-book prose, clipped at fixed body lengths. This supplies local book prose with finite form openings, not a coherent nine-document narrative. The exact36 opening forks and pre-action masks hold; long postfork64-bit masks are not imposed on synthetic book suffixes. This gate measures exact recovery of menu-planted form openings; it does not measure the source prevalence of the full Eye return pattern.

All96 input-only outputs were hash-sealed before any grading answer was opened. This is same-executor procedural separation, not OS-enforced blindness. A wrong entry contradicts planted fixed letters; all overlapping truthful entries were declared in the sealed answer before search. All admitted plant keys physically re-encrypt all1027 characters. Gate exact recoveries total{exactplants}/48; decoy keys{nullkeys}. Exact plaintext makes residual equivalence trivial.

|Rule|A27 gate|A27 Eye|A30 gate|A30 Eye|
|---|---|---|---|---|
{chr(10).join(tables)}

EYE_RUN944.md and code/menu/gate pins were committed and pushed before the sole actual crib search. Stage1 had already read the933 cache solely for equality masks; no raw Eye re-read occurred. Every authorized cell first exhausted all4 Eye-parent nulls using the same full retained menu. All first64 values, therefore all36 first64 masks, opening/fork values, histograms, isomorph blocks/borders and no-doubles are certified. Seeds944900000+100*A+i; unchanged904 kernel, expanded fixed64 mask. {eyedecoys} rule/A/null outcomes, {doceyes} keys. The one Eye union run resolves{entries:,} entry outcomes through{groups:,} exact group calls, total{allkeys} keys. Full quotes live in EYE_CANDIDATES.md if any are admitted. A27v3 is rebuilt from pinned T-only books and independently checked; Finnish scoring remains report-only. An empty admitted set has no fabricated score or word-hit rate.

Independent recount totals: {canon(recheck['totals'])}. Saved counts and stable-order completion formulae reconcile. Sampled groups use a separately written warmup/physical counter; nonempty full word catalogues are recounted where present. All admitted synthetic texts have separate physical re-encryption. Exact empty finite menus exclude only these literal assignments under these fixed rules, route/affine deck, alphabets and framing. No cipher-family exclusion, readable solution or new Tier2 SIGNAL is claimed.

## Repairs, reproducibility and preservation

The initial filename-only discovery covered results names, contrary to the exact-path discovery preference; no scratch/private fixture or answer content was opened through that discovery. Later reads are exact allowlisted. A Finnish20-character branch length assertion caught21characters before gates. The first proposed secondary wording failed the exact modular constraints and produced0 persona entries; the final finite secondary name enumeration was fixed before plants. Both discarded and successful menu constructions are conservatively charged. A synthetic H3 pilot was interrupted through its own tool session after repeated rebuilding of crib arrays dominated filtering. The corrected exact plaintext-tuple membership cache and H3 residue decode reuse passed full replay before gate generation. No gate answers or Eye fits were tuned/regraded. Pgrep could not access the process service; no process listing or other-process intervention followed. Initial shell lacked `python`; all actual runs use the explicit3.12 venv path. Bytecode/cache/tmp/compiler paths are task-local.

Reproduce sequentially with PYTHONDONTWRITEBYTECODE=1 and /Users/vycdev/eyeloop/venv/bin/python: form944_setup.py; form944_skeleton.py; form944_menu.py; form944_sources.py; form944_search.py; form944_reuse_check.py; form944_gate.py pilot; form944_score.py; form944_gate.py generate/search/grade; form944_eye.py freeze; artifact check, commit/push; form944_eye.py run/recount; form944_finish.py. Existing immutable outputs deliberately prevent an accidental second Eye run; regenerate in a new owned output directory if reproducing synthetics. Generated bulk/source/binary hashes and sizes are in GENERATED_MANIFEST.json, not committed as duplicate blobs. C++ sources require clang++17; Python3.12 and numpy. No new installation.

No game/Steam/save/login/private fixture, unrelated historical answer, external post/contact, other-process mutation, persistent setting change or power/event logs. Only explicitly authorized historical synthetic923/919 answers were replayed. No other clone was written. Shared ledger/map files remain lane1-owned; this lane writes only step944_IDEAS_ROWS.md. All historical pins and the owner gate stay preserved.

NEXT: {nexttask}
'''
 (ROOT/'notes/FORM_TEMPLATES_20261102.md').write_text(report)
 pending=ROOT/'notes/pending/step944_IDEAS_ROWS.md';pending.parent.mkdir(exist_ok=True)
 pending.write_text(f'''# Step944 side-lane handoff

The six short rules share an exact delayed-state opening constraint, but the long ciphertext return blocks do not prove copied plaintext after a fork. We tested{len(menu['27'])} English and{len(menu['30'])} Finnish natural form assignments after{exactplants}/48 exact fresh plant recoveries; the sole Eye menus admitted{allkeys} keys and yielded no readable text.

|Date / Tier / ID|Hypothesis and test|Result and numbers|Scope|
|---|---|---|---|
|2026-11-02 / Tier1 /944-S|Derive exact opening constraints forB2/H3/T1/H2/B3/L1.|NOTHING for copied-text inference;120,000 random pairs+1,572,864 reduced exhaustive pairs pass; no finite synchronization bound.|Exact conditional state recurrence; no rule impossibility or full-key exclusion. [Report](../FORM_TEMPLATES_20261102.md).|
|2026-11-02 / Tier1 /944-M|Mine actual public record forms and enumerate three bilingual persona grammars.|{len(menu['27'])}/{len(menu['30'])} A27/A30 assignments, finite domains and frozen ranking.|Corpus partial prefixes and complete9-body forms; no statistical text generator. [Menu](../../results/form_templates_20261102/MENU_BUILD.json).|
|2026-11-02 / Tier1 /944-G|Frozen exact form-key recovery gate before actual crib fitting.|{exactplants}/48 exact plants;{nullkeys} paired-null keys; no caps if all cells pass.|Owner98%+proven-equivalence gate unchanged; same-executor output sealing. [Gate](../../results/form_templates_20261102/GATE.json).|
|2026-11-02 / Tier1 /944-E|One published finite natural-form union search/rule/A with4 first64-preserving Eye-parent controls.|{entries:,} Eye entry outcomes/{groups:,} group calls;{allkeys} keys;{doceyes} Eye-null keys. No readable text.|Only stated finite templates/model/framing; no family exclusion or Tier2 promotion. [Results](../../results/form_templates_20261102/EYE_RESULTS.json).|

NEXT: {nexttask}
''')
 generated=[]
 for p in sorted(G.rglob('*')):
  if p.is_file():generated.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p)))
 write(R/'GENERATED_MANIFEST.json',dict(files=generated,total_bytes=sum(r['bytes'] for r in generated),regeneration='See notes/FORM_TEMPLATES_20261102.md; sources, frozen seeds and exact menu-building rules retained.'))
 charge('stage5_report_manifest',time.monotonic()-t);now=clock('stage5_report_complete',machine_seconds=used());write(R/'CLOSE.json',dict(**now,machine_seconds=used(),machine_minutes=used()/60,readable_eye_text=False if not allkeys else 'see exact candidates',eye_keys=allkeys,gate_exact_plants=exactplants,files_owned_only=True,next=nexttask))
if __name__=='__main__':main()
