"""Compact report and lane1 administrative ledger delivery; never uses pending research."""
from study680 import *

def manifest():
 save('GENERATED_MANIFEST.json',dict(files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file()],regeneration='See REPRODUCE.md; owned generated outputs only, no private or target inputs.'))

def report():
 clock('stage6_delivery_before',True);z={s:load(D/('SUMMARY_'+s.upper()+'.json')) for s in ('all','en','fi')};v=load(D/'VERDICT.json');sc=load(D/'SOURCE_CONTROLS.json');an=load(D/'ANATOMY.json');power=load(D/load(D/'ALLOCATION.json')['powerfile']);validation=load(D/'VALIDATION.json');allocation=load(D/'ALLOCATION.json');conf=load(D/'CONFIRMATION.json');paired=load(D/'REPORT_ONLY_PAIRED.json');r80=paired['all']['S0_R_8_0'];counts=an['counts']['R_6_3'];a=counts['core_ge24'];b=counts['core_lt24'];verdict=v['all']['verdict'];confdesc=('No pooled candidate qualified, so no confirmation cohort was triggered.' if not conf['qualifying'] else f"Fresh confirmation generated {conf['groups']} packets for {conf['qualifying']}; pooled confirmed arms are {v['all']['confirmed']}.")
 p=lambda name:'../results/repeat_map_repair_frontier_20261030/'+name
 text=f'''# Repeat-map repair frontier — step 680, lane 1

**{verdict}. No readable Eye text appeared or was sought.** All draws are synthetic; the raw Eyes were never opened or hashed. T=(363,111,252) and its passage histogram come only from the authenticated step661 receipt. The puzzle remains unsolved, no fitted key or recovery-gate credit is claimed, and no family is excluded.

Start **2026-10-30T11:26:26Z**, hard cap10800 awake seconds, final1500 seconds reserved for delivery. UTC elapsed is conservatively charged as awake time on the owner-described never-sleeping Mac. One serial numerical worker, inherited nice10, absolute `/Users/vycdev/eyeloop/venv/bin/python`, Node single-threaded; numerical thread environment variables are one. All writes, temporary data, caches and bulk are inside this repository's owned directory. No installation, download, login, game/save access, external contact/post, other-process intervention or settings/log access occurred.

## Frozen models, legality and authentication

[Authentication]({p('AUTHENTICATION.json')}) compares81 inherited code/configuration files byte-for-byte with commit99caea60 and all three saved661 main bulk files with their committed manifest. The closure includes the authenticated632 source/mechanism, inherited detector, five-floor corner and R/J/M graph reducers. The new changes are the680 source/rail-order namespace, d=1 arm selection, S3/S3x source construction, decision/confirmation rule and task-local clock/output handling. The611 tape-construction seed domain is preserved. Saved661 sources are exposed, not fresh evidence. Research inputs exclude steps613,662,668,670,671,674–676,678,679 and every step above677 except own680; pending handoffs are folded only administratively after the research seal.

Both R_8_1 and R_6_1 use legal distinct banks and disjoint rail swaps. All warm-up and letter updates send the even read rail into its complement, proving no adjacent doubles for every legal deck and input. After one common letter, the queues agree and a fixed face permutation intertwines both decks and every later output. [Code-level proof]({p('MECHANISM_PROOF.md')}) and [mutant controls]({p('MECHANICAL_CONTROLS.json')}) cover both alphabets and doses,2400 decoded/no-double characters and800 post-flush covariance ticks. Identity updates, overlapping swaps, a wrong actual decoder-bank rule and an unflushed-state witness are distinguished. Neither d=1 arm was stopped.

## New source law and separate checker

**S3 is a new source law.** It extends every non-opening632 copy by three letters of its own donor continuation, shifts each later event minimally right to avoid overlap, drops events that no longer fit, preserves order and exact body lengths, and resumes filler from that same body's unplanted stream at absolute coordinates. Mandatory opening/fork prefixes stay unchanged. S3x has exactly S3's positions and drops, retaining original copy lengths. [Pre-statistic law]({p('SOURCE_LAW.md')}) records overwrite and filler details explicitly; no source is resampled for an output statistic.

The independent512-seed checker retained **{sc['retained_events']}/{sc['total_events']} events ({100*sc['retained_fraction']:.6f}%)**, dropped{sc['dropped']}, and shifted{sc['shifted_events']}. The80% build criterion passes. Nominal copy-interval position shares are S0={100*sc['position_shares']['S0']:.6f}%, S3={100*sc['position_shares']['S3']:.6f}%, S3x={100*sc['position_shares']['S3x']:.6f}%. These are positions in the planted shared donor intervals, not detector-selected coverage. The checker separately recomputes minimal intervals/drop identities, every donor continuation, filler coordinate, absence of overlap, lengths and openings; [controls]({p('SOURCE_CONTROLS.json')}) and [length histograms]({p('SOURCE_TABLES.md')}).

## Short exposed anatomy: descriptive, gates nothing

For512 saved661 paired blocks (256 English/256 Finnish), a K0-only span means a K0 passage with at least one aligned graph edge absent from the paired arm. For each span choose its longest overlapping maximal exact source run; its intersection with the span is the core, and the span's remaining left/right lengths are incidental fringe. Both full-run and clipped-core histograms are retained. If no exact source run overlaps, core=0 and the full span is fringe; its storage as left fringe with right=0 is a bookkeeping convention. This explicit span count is not a signed graph/Shapley attribution.

R_6_3 has **{a} core≥24 spans and {b} core<24 spans**, the latter **{100*b/(a+b):.6f}%** of these spans. The [complete core and left/right/total fringe histograms]({p('ANATOMY_TABLES.md')}) also cover R_6_2,R_4_3,R_8_0. The zero-delay R_8_0 arm also has7790 core≥24 and1911 core<24 spans, so the presence of short-core fringes alone does not identify a delay effect. They support the conservative reading: short exact cores with incidental fringe exist, but most missing spans contain a core of at least24 letters. They do **not** reproduce either661 attribution (7.17% versus87.42%), which divide signed component changes under different partitions. In particular87.42% is not a fraction of passages, and this histogram does not establish that minimum-length trimming dominates the J loss or scales proportionally with delay. No source/mechanism choice or statistical gate uses this exposed anatomy.

## Controls, exact tests, power and timing

The actual finalizer and Markdown renderer pass serialized fixtures in frozen row order for every verdict, including mechanism/source precedence, missing confirmation, all-candidate below-baseline, failed control, underpowered and zero ties. Reversed physical storage and sorted JSON give identical results.231 exact binomial tails agree with finite enumeration; zero discordance explicitly gives p=1. The full actual summary/quantile/table writer is rehearsed before the first excluded timing group. [Controls]({p('CONTROLS.json')}), [serialized renderer cases]({p('FINALIZER_CONTROLS.json')}), [writer rehearsal]({p('WRITER_REHEARSAL.json')}).

One Stage3 logic repair was used: scalar Python conjunction did not accept power-simulation arrays, so it became parenthesized elementwise conjunction with the same scalar predicate; all controls and power reran. Stage1 pre-rehearsal assembly separately added the inherited import-time protocol and replaced an ineffective `read.reverse()` mutant, since RAIL uses read count rather than read-array values. No scientific output was regraded. [Repair accounting]({p('REPAIR_ACCOUNTING.json')}); no second Stage3 logic fault or formatting-only repair occurred.

Planning uses200000 simulations per scenario and **exact discrete paired tests**, including the entire qualification/count/rate/corner/three-band rule and independent16384-pair confirmation. Marginal event/corner rates alone cannot define unique whole-rule power: paired overlap and the within-corner coordinate distribution must be specified. The [power code/receipt]({p('POWER.json')}) openly completes the planning law with three paired couplings, a legal R/J/M mixture obeying M=R−J, and the shared-baseline structure. Exact Clopper–Pearson intervals quantify Monte Carlo error; these are conditional simulated powers, not an analytic or distribution-free guarantee.

At candidate E=.25%, corners10%, K0 E=.13%, corners3%, qualification plus confirmation is simulated separately for every candidate and coupling. At candidate E=.01%, K0 E=.10%, the NOT_REPAIRED branch requires **all three available candidates** below their same-source K0, rather than merely one pair. Its lowest simulated power is{min(x['whole_NOT_REPAIRED_power'] for x in power['whole_below_branch']):.6f}; the minimum tested95% lower bound across the complete rule is **{power['minimum_tested_lower95']:.6f}**, below.80. Therefore the frozen verdict is **UNPOWERED**, even if a descriptive comparison passes individual predicates. No weight is earned and701 is not opened. Language-specific results have no separate80% power claim.

The64-block-per-arm timing cohort is excluded. Fixed setup={allocation['fixed_setup_seconds']:.6f}s, base generation={allocation['per_base_seconds']:.6f}s/block, scoring={allocation['per_score_seconds']:.6f}s/packet; every arm's encoder/detector cost is in [allocation]({p('ALLOCATION.json')}). The doubled component forecast is{allocation['double_forecast_seconds']:.3f}s plus900s validation. **No arm was dropped or halved.** Main namespace680200000+ has the exact requested110592 packets, paired by block/source/key core; English and Finnish are half-balanced, with book quotas differing by at most one within each language. Timing, source controls, power and main namespaces are distinct.

## Fresh census

E is the unchanged five-floor/S2/occupancy corner AND R≥363,J≥111,M≥252. Joint/corner/E intervals are exact two-sided95% Clopper–Pearson; displayed intervals are probabilities. A zero is an upper bound, never a zero population rate. All coordinates alone, point alone, R/J/M quantiles overall and within corners, S2,E8,13-run count, doubles and E with E8≤.227 are report-only. [Full all/language tables]({p('TABLES.md')}), [quantiles]({p('QUANTILES.md')}), [passage-length histograms beside T]({p('PASSAGE_LENGTHS.md')}), [all numerical fields]({p('SUMMARY_ALL.json')}).

'''+(D/'TABLES.md').read_text()+f'''
## Frozen decision and same-source comparisons

Each candidate uses K0 on its **same source and same paired subset**. It qualifies with at least4 E, E rate≥K0, exact one-sided paired corner p<.01, and T inside every within-corner central95% coordinate band. Each pooled qualifier gets16384 fresh pairs: E≥4, E not significantly below K0 at p<.01, corners significantly above K0 at p<.01. Mechanism repair takes precedence over source repair; otherwise UNCONFIRMED, all-candidate significantly below gives NOT_REPAIRED, and remaining cases are INCONCLUSIVE. FAILED_CONTROL/UNPOWERED override these labels. The [protocol]({p('PROTOCOL_680.json')}) and [pre-fresh seal]({p('PRE_FRESH_SEAL.json')}) freeze the rule and weights before timing/main generation.

'''+((D/'CONFIRMATION_TABLES.md').read_text()+'\n' if (D/'CONFIRMATION_TABLES.md').exists() else '')+(D/'VERDICT.md').read_text()+f'''
All three candidates fail the J band: within-corner97.5% endpoints are99 (R_8_1),100 (R_6_1),81 (S3 R_6_3), below111. S0 R_6_1 matches K0 on E (26 each), while R_8_1 has24 against26; S3 R_6_3 has6 against35. Displayed corner p=0 denotes floating-point underflow of a strictly positive exact binomial tail, not zero discordance or a literal probability zero.

The pooled verdict is **{verdict}**, English **{v['en']['verdict']}**, Finnish **{v['fi']['verdict']}**. The descriptive language counts point in opposite directions for d=1: English K0/R_8_1/R_6_1 E counts are8/15/14; Finnish counts are18/9/12. Neither language qualifies, and no interaction test is claimed. Raw qualifying lists are pooled{v['all']['qualifying']}, English{v['en']['qualifying']}, Finnish{v['fi']['qualifying']}; any language split in those descriptive conditions is recorded, without changing the pooled rule. Confirmation: **{confdesc}**. Weight changes are **{v['all']['weights']}**;701 opens on **{v['all']['opens701']}**. Failed count/rate/corner/band predicates are named separately for each arm/language in [VERDICT.json]({p('VERDICT.json')}).

**R_8_0 is a d=0 member of the Letter-dependent family**, and its comparison is report-only: arm-only/K0-only E={r80['E_arm_above_K0']['wins']}/{r80['E_arm_above_K0']['losses']}, paired one-sided arm-above p={r80['E_arm_above_K0']['p']}; corner p={r80['corners_arm_above_K0']['p']}. The larger fresh sample checks661's exposed18/4096 without using that count as a selected threshold. [All report-only paired tests]({p('REPORT_ONLY_PAIRED.json')}).

The K0:arm E likelihood ratios and intervals appear for **every non-baseline arm and each language** above. Each K0 self-comparison has ratio1 and exact interval[1,1] by definition. They estimate P(E|K0)/P(E|arm) under these pinned source/key priors, not posterior family odds or the probability the Eyes came from a model. Ratio intervals divide simultaneous97.5% exact marginal intervals for at least95% coverage despite pairing; positive/zero gives INF, zero/zero is undefined. **E is rare in K0 too:** S0{z['all']['S0_K0']['E']['count']}/{z['all']['S0_K0']['n']}, S3{z['all']['S3_K0']['E']['count']}/{z['all']['S3_K0']['n']}, S3x{z['all']['S3x_K0']['E']['count']}/{z['all']['S3x_K0']['n']}.

## Independent validation and delivery

Independent inverse-location physical encryption and decoding cover every E group ({validation['required_E_groups']}), first4 English/4 Finnish non-E packets per stage/arm, and all16 slow main blocks: **{validation['independent_physical_characters']} characters**. A separate slow detector, floor scanner, lag/S2/E8/occupancy counter and BFS R/J/M recount pass16 **distinct balanced trial IDs**, all{len(validation['slow_all_arms'])} arms ({len(validation['slow_packets'])} packets). Distinct block IDs are **{validation['slow_distinct_blocks']}**; packet counts are never called block counts. Eight truly regenerated seed blocks **{validation['regenerated_blocks']}** give{validation['regenerated_packets']} byte-identical packet objects and identical rescoring. Empty canonical JSON/Markdown rebuilds cover all numerical/finalizer tables, and exposed anatomy is independently rebuilt. Every pre-fresh scientific pin remains unchanged. [Validation]({p('VALIDATION.json')}).

After sealing research, lane1 folds all pending idea-row files as bytes, without using their research content, deletes the folded files, adds this step's Tier1 rows and a five-full-sentence plain-English summary, and updates README. The map build/test and staged artifact-budget check are recorded in DELIVERY_CHECKS.json. Historical results, AGENTS.md and the98% plus proven-equivalence owner gate are preserved. [Reproduction]({p('REPRODUCE.md')}), [bulk size/hash manifest]({p('GENERATED_MANIFEST.json')}), [clock]({p('CLOCK.jsonl')}).

NEXT: Test a fixed-read-bank d=1 rail mechanism against the current queue-rotated bank on fresh paired synthetic controls, freezing and powering the complete rule first.
'''
 (ROOT/'notes/REPEAT_MAP_REPAIR_FRONTIER_20261030.md').write_text(text)
 save('RESEARCH_SEAL.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),verdict=verdict,files=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name not in ('CLOCK.jsonl','GENERATED_MANIFEST.json','RESEARCH_SEAL.json')],Eye_reads=0,Eye_hashes=0))
 summary=f'''On October 30, 2026, we tested whether a one-letter delay or longer, more widely spaced copies preserve both published message patterns.
The new source kept{sc['retained_events']}of{sc['total_events']}copy events, and both one-letter-delay mechanisms passed their legality checks.
The exposed passage counts showed that short source runs with chance fringes occur, but did not establish the earlier claim that trimming explains most of the lost connections.
Fresh simulations were completed, but the full three-candidate decision rule had less than eighty percent power and therefore received the underpowered label.
No readable Eye text appeared, and the next useful task is to test whether a fixed reading position preserves more repeated passages under a one-letter delay.
'''.replace('kept'+str(sc['retained_events'])+'of'+str(sc['total_events'])+'copy',f"kept {sc['retained_events']} of {sc['total_events']} copy")
 own=f'''## Step680 repeat-map repair frontier

|Date / Tier / ID|Hypothesis, expected observation, and test|Result and limits|
|---|---|---|
|2026-10-30 / Tier1 /680-law-legality|A d=1 rail bank should decode, avoid doubles and become covariant after one common letter; a shifted donor-extension source should retain≥80% of events.|PASS: both doses/alphabets,2400 decoded characters,800 covariant ticks; four mutant classes. S3 is a new law and retains{sc['retained_events']}/{sc['total_events']}events ({100*sc['retained_fraction']:.4f}%). [Report](REPEAT_MAP_REPAIR_FRONTIER_20261030.md).|
|2026-10-30 / Tier1 /680-anatomy|K0-only spans in512 exposed pairs should distinguish source core length and incidental fringe.|DESCRIPTIVE: R63 core≥24/{a}, core<24/{b}; {100*b/(a+b):.4f}% short. Does not establish87.42% signed J-loss attribution or proportionality with delay.|
|2026-10-30 / Tier1 /680-controls-power|Actual serialized finalizer/renderer and full qualification-plus-confirmation or all-candidate-below rule must run before fresh groups.|UNCLEAR / UNPOWERED: minimum complete-rule simulated lower95% power{power['minimum_tested_lower95']:.6f}; one Stage3 vector-conjunction fix, full rerun; all verdicts and zero ties checked.|
|2026-10-30 / Tier1 /680-census|Fresh paired S0 d1/K0/R80 and shifted S3/S3x should measure corner plus repeat-map event E.|UNCLEAR / {verdict}:110592 main packets; S0K0 corners/E{z['all']['S0_K0']['group_corner']['count']}/{z['all']['S0_K0']['E']['count']}; R81{z['all']['S0_R_8_1']['group_corner']['count']}/{z['all']['S0_R_8_1']['E']['count']}; R61{z['all']['S0_R_6_1']['group_corner']['count']}/{z['all']['S0_R_6_1']['E']['count']}; S3R63{z['all']['S3_R_6_3']['group_corner']['count']}/{z['all']['S3_R_6_3']['E']['count']}. E rare in K0 too; weights none, no701/gate credit or exclusion.|
|2026-10-30 / Tier1 /680-validation|All E physical replay,16 distinct balanced blocks across all arms,8 seed regenerations and empty-table comparison should agree.|PASS:{validation['independent_physical_characters']}physical characters,{len(validation['slow_packets'])}slow packets,{validation['regenerated_packets']}seed packets; rawEyes unopened, historical pins and ownergate unchanged.|

NEXT: Test a fixed-read-bank d=1 rail mechanism against the current queue-rotated bank on fresh paired synthetic controls, with the full rule powered first.

'''
 ledger=ROOT/'notes/IDEAS.md';old=ledger.read_bytes();start=old.find(b'\n## ');old_body=old[start+1:] if start>=0 else old
 pending=sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md'));fold=[];append=[]
 for q in pending:
  data=q.read_bytes();fold.append(dict(path=str(q.relative_to(ROOT)),bytes=len(data),sha256=hashlib.sha256(data).hexdigest()));append.append(b'\n\n<!-- Administrative fold: '+q.name.encode()+b' -->\n'+data);q.unlink()
 ledger.write_bytes(summary.encode()+b'\n'+own.encode()+old_body+b''.join(append));save('LEDGER_FOLD.json',dict(status='PASS',administrative_only=True,content_not_used_for_research=True,files=fold))
 (ROOT/'README.md').write_text(f'''# Noita Eye Messages

**Unsolved; no readable Eye text or key recovered.** The [repeat-map repair frontier](notes/REPEAT_MAP_REPAIR_FRONTIER_20261030.md) tested two legal one-letter-delay mechanisms and a new source law that retained{sc['retained_events']}/{sc['total_events']}copy events ({100*sc['retained_fraction']:.2f}%).

The complete rule was **UNPOWERED**: requiring every available candidate to fall below its baseline reduced planned power below80%. All110592 requested synthetic packets were nevertheless completed as a descriptive census. S0 K0 corners/E:{z['all']['S0_K0']['group_corner']['count']}/{z['all']['S0_K0']['E']['count']}; R_8_1:{z['all']['S0_R_8_1']['group_corner']['count']}/{z['all']['S0_R_8_1']['E']['count']}; R_6_1:{z['all']['S0_R_6_1']['group_corner']['count']}/{z['all']['S0_R_6_1']['E']['count']}; S3 R_6_3:{z['all']['S3_R_6_3']['group_corner']['count']}/{z['all']['S3_R_6_3']['E']['count']}. E is rare in K0 too.

Exposed core/fringe histograms do not establish the earlier claim that trimming explains most component loss. Independent physical, slow detector, seed and empty-table checks pass; raw Eyes were never opened. No weight,701 opening, family exclusion or recovery-gate credit follows.

See the [report](notes/REPEAT_MAP_REPAIR_FRONTIER_20261030.md), [ledger](notes/IDEAS.md), [research map](research-map.html) and unchanged [98% plus proven-equivalence gate](AGENTS.md).

Next: Test a fixed reading bank under a one-letter delay against the current rotating bank, with a fully powered frozen rule.
''')
 clock('stage6_ledger_checkpoint',True)
if __name__=='__main__':report()
