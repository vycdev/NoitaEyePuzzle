"""Lane 1 ledger duty and report after a verified empty census."""
from cr1036_common import *
NEXT='Build independently replayable minimal contradiction certificates for the frozen openings across the 27 A4 variants.'
ctx=dict(ROOT=ROOT,subprocess=subprocess,os=os,re=re,hashlib=hashlib)
definitions(ROOT/'scripts/cr1033_close.py',['fold_pending'],ctx)
fold_pending=ctx['fold_pending']
def main():
 clock('close_before')
 c=read(R/'CENSUS1036.json');p=read(R/'PILOT1036.json');v=read(R/'VARIANTS1036.json');pricing=read(R/'PRICING1036.json');ctrl=read(R/'CONTROLS1036.json');rr=read(R/'RECOUNT1036.json');res=read(R/'RESERVATIONS1036.json');pub=read(R/'PROTOCOL_PUBLICATION1036.json')
 assert c['status']=='COMPLETE'and rr['status']=='PASS'
 assert all(s['eye_surviving_entries']==s['null_surviving_entries']==s['unresolved']==0 for s in c['rules'])
 assert read(R/'GATE1036.json')['status']=='NOT_ADMITTED'
 groupmap={r['id']:r['group']for r in v['variants']};groups=collections.defaultdict(list)
 for r in c['rules']:groups[groupmap[r['model']]].append(r)
 group_lines=[];ledger_rows=[]
 for group,rows in groups.items():
  names=', '.join(r['model']for r in rows);n=len(rows)
  group_lines.append(f'|{group}|{n}|0/{1534*n}|0/{1534*n}|1|1/2700|')
  ledger_rows.append(f'|2026-11-05 / Tier 1 / 1036-{group}|One-change A4 {group.lower()} variants: {names}. Frozen 1,534 A27 openings, 151 letters, 729 roots; counts only, matched nulls first. Expected: a corrected rule retains an Eye root and gives paired p<1/2700.|NOTHING / LEGALITY_EMPTY: all {n} variants Eye 0/{1534*n}, null 0/{1534*n}, 0 caps; exact p=1 each versus Bonferroni 1/2700. Pilot 4/4 true roots, median other-variant kill fraction 1.0. No naming, gate, readable text or family exclusion.|')
 ledgerpath=ROOT/'notes/IDEAS.md';ledger=ledgerpath.read_text();assert '<!-- BEGIN_STEP1036 -->'not in ledger
 ledger,folds=fold_pending(ledger);write(R/'LEDGER_FOLD1036.json',dict(count=len(folds),folded=folds))
 daily='''<!-- BEGIN_DAILY_STEP1036 -->
## Daily summary — November 5, 2026 (local date), step 1036

We generated small changes to the puzzle's card rules and kept twenty-seven distinct new versions.
Tests on invented messages kept all four correct rule choices and usually rejected every other choice.
Every one of the 1,534 guessed beginnings then failed under all twenty-seven rules, as did every matched shuffled test.
No readable puzzle text appeared, so no naming search or fresh recovery gate was allowed.
The next useful step is to explain precisely which opening assumptions cause these contradictions.
<!-- END_DAILY_STEP1036 -->
'''
 section='\n<!-- BEGIN_STEP1036 -->\n## Step 1036 — systematic one-change A4 rule sweep\n\n|Date/tier/ID|Assumption and decode test|Result and limits|\n|---|---|---|\n'+'\n'.join(ledger_rows)+f'''\n
[Report](RULE_SWEEP_EYE_20261105.md); [variants](../results/rule_sweep_1036_20261105/VARIANTS1036.json); [pilot](../results/rule_sweep_1036_20261105/PILOT1036.json); [census](../results/rule_sweep_1036_20261105/CENSUS1036.json); [recount](../results/rule_sweep_1036_20261105/RECOUNT1036.json).

NEXT: {NEXT}
<!-- END_STEP1036 -->
'''
 ledgerpath.write_text(daily+section+'\n'+ledger)
 elapsed=(dt.datetime.now(dt.timezone.utc)-START).total_seconds()/60
 primary=len(c['rules'])*1534*2;keywords=primary*729
 rechecks=sum(s['dead_eye']+s['dead_null']+s['surviving_entries']for s in c['rechecks'])
 pilot_table='\n'.join(f'|{r["case"]}|{r["true_variant"]}|{r["true_root"]}|yes|{r["other_variants_killing_opening"]}/26|'for r in p['cases'])
 detailed='\n'.join(f'|{s["model"]}|{groupmap[s["model"]]}|0/1534|0/1534|1|0|'for s in c['rules'])
 report=f'''# One-change A4 rule sweep — step 1036, lane 1

No readable Eye or null text appeared. **31 mechanical edits reduce to 27 new variants; all 27 are admitted and all 27 are LEGALITY_EMPTY** on the frozen 1,534-entry A27 opening menu. The synthetic pilot passes with 4/4 true roots and a median fraction of 1.0 of other variants killing the opening. No naming pilot, fresh gate or fitted Eye run is admitted. This settles only this 151-letter menu and 729-root domain under these exact tables.

## Clock, pins and books

Start **{START.isoformat()}**. Every elapsed UTC second is conservatively charged on the owner's never-sleep Mac. Stage 0 ends at 2.966 minutes, Stage 1 at 11.170 and Stage 2 at 12.045. The remaining checkpoints are in CLOCK1036. Report snapshot: **{elapsed:.3f} charged minutes**, within 200 machine minutes including 20 reserved for closeout and the 240-minute awake cap. One serial numerical worker and one thread; no subagents or persistent helpers. Final timing is in DELIVERY1036.

PINS1036 authenticates the 1033 census wrapper and physical root checker, 1032 action builders and independent physical code, 1019 P1 binary, 1030 protocol/null law, 959 framing/builder, frozen 1013/1019 A27 menu, 1011 checker and 1023 grader. Rebuilt A4 matches the pinned 1033 BASE table byte for byte. The unchanged census uses only forced propagation, without naming branches, language scores or key outputs. The P1 naming binary is copied and pinned but unused.

The freshness audit covers all 15 committed lane heads plus origin/main: **{res['files']} file/ref records, {res['unique_metadata']} unique metadata blobs and {res['explicit_id_fields']} explicit ID fields**. Steps 1004 and 1006–1035 are covered except 1009, whose missing manifest is recorded. Preferred English PG56602/56603/56605/56608 remain reserved and unplanted; no competing actual-use descriptor is found in this snapshot, including lanes 2 and 3. The pilot deliberately reuses already exposed public English books 56600 and 56601. No new book download or gate source is needed.

## Frozen neighbourhood and controls

VARIANTS1036 records every ID, edit, full-table SHA-256 and equivalence hash before Eye access. A4's components are a conditional bank rotation by b+x, a conditional reserve rotation by 3b+x and a common turn by +1, where b=(letter+k) mod 27. The declared finite edit alphabet contains each rotation amount offset by ±1 or ±2, each direction reversal, either adjacent component swap, action-letter indexing +1/−1/negation, zero-letter turn off, literal SPACE turn off, zero-branch shuffle on, reader multipliers 2/4/5/7/8, and each component omitted. Off-by-one, order and direction slips rank first; omissions rank last.

Full-table hashes and anchored action-graph canonicalization test equivalence under output/site relabelling that fixes every named reader, separately at every x,k root. Unanchored roots use exact raw bytes; no unsupported graph merge or keyword-domain reindex quotient is claimed. ORDER_RBT matches A4, READER_M2 matches the already tested READLACE, TURN_MINUS2 matches TURN_REVERSE, and OMIT_T matches TURN_MINUS1. All five 1033 rules are in the exclusion registry. Thus 31 edits leave 27 distinct new tables. This is exhaustive over the declared edit alphabet only.

Pricing uses 20 synthetic nulls per variant. All pricing entries complete all 729 roots within their one-second cap. The serial census projection, including a fourfold margin, is **{pricing['projected_machine_minutes']:.3f} minutes**, below 110; all 27 variants are admitted in frozen order. The actual census cap is 30 seconds per entry. An unfinished entry is UNRESOLVED, never a contradiction.

Soundness passes **{len(ctrl['reduced'])} variants × 12 = {rr['normal_tiny_sets']} complete reduced root sets** against complete-key brute force. This includes a frozen random sample of 10 plus representatives of every distinct generator branch. Reserve fixtures use eight cards/three letters; other fixtures use seven/three. Three brute-selected faults change an answer set and are caught: inverse pull, missing zero-letter turn and shifted action indexing. All **531,441 full-size action rows** match separately written physical-position geometry. Each admitted variant retains two supplied-key truths: **54 keys / {rr['truth_characters']:,} characters**. These checks supply no unknown-key recovery credit.

The first physical-table comparison caught reversed composition in the new checker before any root call. The checker was corrected, its failed derived table was retained under ignored storage, and all controls passed on rerun. SETUP1036 also records the initial unavailable bare-python launcher and singular-menu receipt selection error; neither reached Eye access or scientific outputs.

## Planted-variant pilot

PILOT_PROTOCOL1036 is committed and pushed before generating plants. Seed 1036200000 selects four different admitted variants. Source/key seeds are 1036210000+j and 1036220000+j; each parent has four matched nulls at 1036230000+4*j+i. Each parent is a full 1,027-character public-window English construction with 151 supplied opening letters, 36 opening forks and 18 copied passages. These are joined corpus windows, not nine continuous documents or full Eye-mask plants. The census receives no true variant or key hint. All outputs are sealed before answer-file grading; separation is procedural, not enforced by the operating system.

|Case|True variant|True root|Retained|Other variants killing the opening|
|---|---|---:|---|---:|
{pilot_table}

The frozen pass rule requires at least 3/4 true roots and median other-variant kill fraction at least 0.8. **4/4 and 1.0 pass.** One RESERVE_PLUS2 opening also survives under BANK_MINUS2. Null survival is 0/16 except ORDER_BTR 2/16, RESERVE_REVERSE 1/16, RESERVE_PLUS2 and BANK_MINUS2 each 3/16, and ZERO_TURN_OFF 1/16. None exceeds 25%, so none is LOW_POWER. All 16 pilot nulls use the unchanged 1030 law; the frozen generalized synthetic fallback is unused. No plaintext naming or owner-gate credit is claimed.

## Null-first Eye census

Protocol commit **{pub['commit']}** is pushed before the first Eye payload access. PROTOCOL_PUBLICATION1036 and EYE_ACCESS1036 record this boundary. The variant order, menu, framing, 729 roots, caps and shared null seeds **1036900000+4*j+i, i=0** remain frozen.

Exactly 1,534 matched nulls are built once and shared across variants. The unchanged 1030/959/947/759 law preserves lengths, all 83 labels, body histograms, no doubles, all 36 opening forks, detected blocks/borders, fixed openings/first divergence, at least 30 changes and at least 10% free changes. These are feasibility-conditioned nulls with no mixing guarantee. Every variant seals all null counts before its Eye entries.

For E Eye-only surviving pairs and N null-only surviving pairs, the sole SIGNAL rule is the one-sided exact conditional test **p=P[Binomial(E+N,1/2)≥E] < 0.01/27 = 1/2700**. When E+N=0, p=1. LOW_POWER variants cannot supply SIGNAL. Overlapping openings and conditioned nulls do not support independent population or cipher-family claims.

|Variant group|Variants|Eye entries alive|Null entries alive|Exact p for every variant|Threshold|
|---|---:|---:|---:|---:|---:|
{chr(10).join(group_lines)}

All **{primary:,} entry/variant evaluations and {keywords:,} keyword-root checks** complete: zero caps, survivors, language calls, naming branches or key outputs. Every variant closes LEGALITY_EMPTY. The result proves necessary contradictions for these fixed cribs; it excludes neither the rules with other plaintexts nor broader cipher families.

|Variant|Group|Eye alive|Null alive|Exact p|Unresolved|
|---|---|---:|---:|---:|---:|
{detailed}

Independent physical tables and forward-position propagation recheck **{rechecks} dead entries**, nine Eye and nine null per variant, at all 729 roots. The frozen 20+20 plan uses quota floor(250/27)=9 of each when its total would exceed 500. Every root set agrees. There are no survivors to recheck; SURVIVING_PAIRS1036 is empty.

## Conditional stages and delivery

Stage 4 is NOT_ADMITTED because no eligible Eye root survives. Stage 5's fresh owner gate and fitted Eye run are UNRUN: zero fresh plants, negatives, P1 naming calls or reserved books used. The owner's 98% plus certified ciphertext-equivalence rule remains unchanged. Supplied-source control text is not recovered puzzle text.

RECOUNT1036 authenticates **{rr['calls']} native calls, {rr['packets']} packets and {rr['root_checks']:,} root checks**, re-encrypts all 54 truths, independently recomputes the pilot and every census p-value, and recertifies all 16 pilot plus 1,534 Eye-parent nulls. REGENERATION1036 reconstructs normal tables, every native input packet, four public-source/key seeds and 16 synthetic null seeds without another solver run. Replay adds no power. Bulk outputs stay ignored; GENERATED_MANIFEST1036 supplies hashes, sizes, commands, dependencies and seeds.

Lane 1 folds **{len(folds)} pending handoffs** present at close, preserving received statuses, limits, Git blob/hash provenance and relative links. IDEAS has one Tier 1 row per variant group and five full non-specialist summary sentences. The existing research-map node and short README are updated. No Completed section is added to AGENTS. Map build/tests and the staged artifact budget run before final publication. CASESTENCIL stays held because its queue condition is unmet.

No private fixture, historical Eye answer, game/save/Steam/login, login-dependent download, external research post, contact, global install, other-process intervention, system/power change or power/event-log access occurs. All writes stay in this clone. Other clones are read only for pinned assets and committed metadata. Protected job paths remain untouched. The only Eye access is the authorized frozen legality census and its verification.

NEXT: {NEXT}
'''
 (ROOT/'notes/RULE_SWEEP_EYE_20261105.md').write_text(report)
 mp=ROOT/'data/research-map.json';data=read(mp);node=next(n for n in data['nodes']if n['id']=='short-rule-free-naming-crib')
 addition=' Step 1036: 31 mechanical A4 edits reduce to 27 new variants; 228 complete tiny sets, 3 faults and 54 truths pass. Pilot retains 4/4 true roots, median other-variant kill fraction 1.0, null rates 0–3/16. All 27 frozen 1,534-opening menus have Eye 0/null 0 survivors, 60,387,444 roots, 0 caps; exact p=1 each versus Bonferroni 1/2700. Independent 486 dead-entry checks agree. No SIGNAL, naming, gate or readable text.'
 node['observed']+=addition
 node['limits']+=' Step 1036 covers only the declared finite one-change edit alphabet, 151-letter opening menu and 729 roots. It excludes no broader rule or alternative plaintext. Its exposed English-window pilot is not recovery-gate evidence.'
 node['next']=NEXT
 for label,path in [('Step 1036 one-change sweep','notes/RULE_SWEEP_EYE_20261105.md'),('Step 1036 frozen protocol','results/rule_sweep_1036_20261105/CENSUS_PROTOCOL1036.json'),('Step 1036 independent recount','results/rule_sweep_1036_20261105/RECOUNT1036.json')]:node.setdefault('evidence',[]).append(dict(label=label,path=path))
 # Folded lane results remain discoverable from the map and README as well.
 folded_links=[];folded_summaries=[]
 for fold in folds:
  raw_handoff=subprocess.check_output(['git','cat-file','blob',fold['git_blob']]).decode()if fold['git_blob']else''
  summary=raw_handoff.split('\n\n',1)[0].replace('\n',' ').strip()
  if summary:
   folded_summaries.append(summary);node['observed']+=' Folded '+fold['path']+': '+summary
  for target in re.findall(r'(?:notes/)?[A-Z][A-Z0-9_]+_2026\d+\.md',(subprocess.check_output(['git','cat-file','blob',fold['git_blob']]).decode()if fold['git_blob']else'')):
   path=target if target.startswith('notes/')else'notes/'+target
   if(ROOT/path).is_file()and path not in folded_links:folded_links.append(path)
 for path in folded_links:
  if not any(e['path']==path for e in node['evidence']):node['evidence'].append(dict(label='Folded lane handoff '+Path(path).stem,path=path))
 data['history'].insert(0,dict(date='2026-11-05',summary=addition.strip()));data['updated']='2026-11-05';write(mp,data)
 handoff_summary=' '.join(folded_summaries)
 handoffs=' '.join(f'[Related lane report]({path}).'for path in folded_links)
 (ROOT/'README.md').write_text(f'''# Noita Eye Messages

**Step 1036: all 1,534 frozen openings fail legality under 27 new A4 rule variants. No readable Eye text appeared.**

The systematic one-change sweep starts with 31 edits and keeps 27 distinct new rules. A synthetic pilot preserves all four true roots and rejects a median 100% of other rules. Every Eye and matched-null opening then fails under every variant: 60,387,444 root checks, zero caps, exact p=1 each versus 1/2700. This settles this menu; no naming search or fresh recovery gate is admitted.

Details: [report](notes/RULE_SWEEP_EYE_20261105.md), [variants](results/rule_sweep_1036_20261105/VARIANTS1036.json), [pilot](results/rule_sweep_1036_20261105/PILOT1036.json), [census](results/rule_sweep_1036_20261105/CENSUS1036.json), [ledger](notes/IDEAS.md), [research map](research-map.html). Folded lane handoffs retain their stated limits in the ledger. {handoff_summary} {handoffs}

NEXT: {NEXT}
''')
 clock('close_report_complete',pending_folded=len(folds),groups=len(groups))
if __name__=='__main__':main()
