"""Stage checkpoints, compact research report and owned physical replay."""
from sk1205_model import *
def table(rows,fields):
 return '\n'.join(['|'+'|'.join(fields)+'|','|'+'|'.join('---'for _ in fields)+'|']+['|'+'|'.join(str(r.get(k,''))for k in fields)+'|'for r in rows])

def report():
 sk=read(R/'SKELETON1205.json');controls=read(R/'CONTROLS1205.json');info=[dict(host=x['host'],level=x['level'],generators=x['nonimplied_generators'],bits=f"{x['nonimplied_nominal_bits']:.6f}")for x in sk['information']];matched=read(R/'MATCHED1205.json')['rows']if(R/'MATCHED1205.json').exists()else[];pilots=[read(p)for p in sorted(R.glob('POWERED_*1205.json'))];gate=read(R/'OWNER_GATE1205.json')if(R/'OWNER_GATE1205.json').exists()else dict(status='NOT_RUN');eye=read(R/'EYE1205.json')if(R/'EYE1205.json').exists()else dict(status='NOT_RUN',readable_Eye=False);now=dt.datetime.now(dt.timezone.utc)
 note=f'''# SKELR — step 1205, lane 1

No readable Eye text appeared. The real messages have not been read or hashed in this step unless an admitted Eye receipt below explicitly says otherwise.

Start **{START.isoformat()}**; hard deadline **{DEADLINE.isoformat()}**. Report checkpoint **{now.isoformat()}**, charged **{(now-START).total_seconds():.3f} awake seconds**. All elapsed time on the nonsleeping Mac is charged. At most two solver children, one library thread each, 6 GiB each. The running shared long job reduces this run to one solver worker; no long job is submitted or other process touched.

The framing drops c0, so cell0 is original c1. Body order is E1,W1,E2,W2,E3,W3,E4,W4,E5, lengths98,102,117,101,136,123,118,119,113. The pinned M1-6 OLD engine and1201 CARRY/A30 hosts retain all period/rank/source-power/multiplier/shift/offset/tau menus. M1-6 has27 letters and6 tau values; CARRY27 letters and3 tau values with predecessor carried across bodies; A30 has `abcdefghijklmnopqrstuvwxyzåäö ` and3 tau values with body reset. Previous-letter memory crosses cell49 in every host. There are no literal letters, word boundaries, source windows or language scores in SK search.

## Skeleton and implication proof

[SKELETON1205](../results/skelr_1205_20261108/SKELETON1205.json) was committed and pushed before validation. It lists explicit `(body,cell)` classes derived only from committed public opening/fork/mask/copied-core facts. No Eye packet or Eye solver output supplied any tie. S1 contains all equality portions of the36 public fork relationships, including the two opening triples. S2 adds E1/W1 mask rejoins28..31 and36..48, and the two34-cell copied-core groups at starts54/57/60 and50/52/54/56/58/60. Literal copies are form hypotheses: ciphertext isomorphism does not itself identify plaintext letters. Wrong-copy and wrong-opening skeletons shift target coordinates by one cell and are never eligible for Eye.

At any fixed incoming phase, source-to-glyph is injective. On reset hosts the common BOS fixes the first letter from its glyph, and equal previous letters fix equal tau phases. Induction makes all S1 ties redundant for M1-6 and A30. CARRY needs eight initial-letter equality hypotheses to connect nine different incoming body states; the rest follows. The two mask rejoin starts need one equality hypothesis each because their preceding letters differ; all15 remaining mask ties then follow by induction. The copied cores contribute34*(2+5)=238 nominal generators because clocks, offsets, charts and glyph names differ between bodies.

{table(info,['host','level','generators','bits'])}

Literal equality ranks are109 for S1 and364 for S2. The table counts only generators remaining after the proved host induction. Bits are the reference cost `generators*log2(alphabet size)` under free uniform letters. **They are not measured conditional entropy, independent ciphertext evidence, a likelihood ratio, or extra key bits.** Special keys or the complete ciphertext can imply further constraints. Local distinct-phase collisions and complete34-cell unequal-source isomorph witnesses prove the absence of uniform structural entailment; they do not enumerate the unopened Eye solution set. This distinction avoids treating redundant opening letters or post-rejoin characters as independent new clues.

All **200/200 fresh** inherited1183-law plants (100EN,100FI;205400characters) satisfy both S1 and S2. Both deliberately wrong skeletons fail200/200. All200 ciphertext structural nulls preserve openings/forks, first49 E1/W1 positions, complete copied spans and one-cell borders, every copied span's equality pattern, body lengths and exact histograms; at least410characters change. Ciphertext nulls have no planted plaintext, so they receive a preservation check, not a fictitious truth grade. The source prior is segmented word-boundary public prose with imposed opening/mask/copied-core edits, not nine continuous natural documents. Validation uses the prior1201 public book bank with fresh seeds; source transfer remains conditional on that bank.

## Exact SK controls

**PASS**: each host has12 complete reduced R/brute versus SK/filtered comparisons, six crossing49;36 puzzles/18 boundary puzzles in total. The finite spaces exhaust two or three active letters, every active tau value, two source shifts, all free text cells, and observed glyph naming; unused naming completions are quotiented. Candidate counts are216864 for M1-6 and27972 for each1201 host. All three supplied-key plants return **1027/1027** and independently reencrypt. Both frozen wrong skeletons reject the exact true key for every host (six UNSAT faults). S1199 still chooses only identity versus the certified power1 reflection, after search; all equality ties survive every common letter bijection. Full-size reflection replay passes for each host; the frozen EN/FI selector tables and A27v3 readability rule are unchanged.

The engine adds domain intersections for equality classes. Assigned class labels enter memo signatures, since the inherited memo omits prefix letters. This is necessary to avoid merging two search states that require different future tied letters. The pinned chronological branching, Hall matching and eight local-support passes are retained. Empty ties give the R baseline; ties never add a language objective.

## Matched search and power

600-second R,S2,S1 calls use the two sealed1199 M1-6 tail inputs; old answers remain unopened. The five-second internal flush reserve is inherited, and each outer child cap is600seconds. Depth is the deepest chronological prefix visited, not recovered text or a witness. Branches count inner DFS calls; nodes count offset DFS; outer settings count completed/entered mechanical settings. Shared-host timings are not controlled CPU-speed comparisons.

{table(matched,['level','language','status','seconds','max_depth','nodes','branches','global_settings'])if matched else'Matched calls are in progress; no complete matched level is sealed yet.'}

The best SK level is chosen by completed plants, then outer settings, then chronological depth, with fixed tie preference S2 over S1. The1800-second fresh pilot uses one EN plant, one FI plant and one structure-preserving ciphertext null. Outputs are sealed before answers. A powered host needs both selected texts at least1007/1027 with legal all-body reencryption certifying every residual; pilot success earns no owner-gate credit.
'''
 for p in pilots:
  note+=f"\nHost **{p['host']}**, skeleton **{p['level']}**, **POWERED1205={p['POWERED1205']}**, NULL1205={p['NULL1205']}. Plant grades: `{[(g['status'],g.get('correct'),g['seconds'])for g in p['grades']]}`.\n"
 note+=f'''\n## Owner gate and Eye boundary

Owner gate **{gate['status']}**. Eye branch **{eye['status']}**. No exclusion or recovery credit is inferred from a capped practice search. Only a fresh3/4-or-better owner gate with at least98% letters, legal exact reencryption certifying every residual and no readable null output can release one frozen Eye call. All eight raw gate outputs must be sealed before answers, and FREEZE1205 must be pushed before Eye bytes. A complete Eye UNSAT would exclude only the frozen host with this skeleton; any legal Eye key would receive immediate independent replay, ALERT receipts and Tier2 handling.

Gate books are reserved disjoint from every explicit book field in accessible committed1180–1204 reservation metadata. Initial unvalidated Finnish IDs failed language headers; source-only catalogue replacements were frozen before any gate plant. Both original receipts remain. Public Gutenberg URLs, raw/body hashes and exact normalization are in GATE_SOURCES1205. A tested request draft is prepared only if the required full-cap gate cannot fit; it is never a long-job submission.

Stage clocks, input/output seals, complete finite controls, source/binary pins and resource receipts are under `results/skelr_1205_20261108/`; bulk stays ignored under `generated/sk1205`. Only owned scripts/results/note and lane1 shared ledger/map/README changes are made. No private fixture, historical Eye answer, game/save/account/login, external research post/contact, global install, system/power setting or power/event-log access occurs. Historical pinned outputs are read-only.

NEXT: Complete the frozen synthetic skeleton power comparison before admitting any owner gate.
'''
 (ROOT/'notes/SKELR_20261108.md').write_text(note)

if __name__=='__main__':report()
