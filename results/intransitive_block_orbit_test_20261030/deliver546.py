"""Owned documentation and compact manifests; no shared-ledger/map mutation."""
from common546 import *
from study546 import rows
import collections, statistics
def support_anatomy():
    qs=rows(G/'pilot/packets.jsonl');out={}
    for name in ARMS:
        counts=collections.Counter()
        for q in qs:
            if q['id']!=name:continue
            k=q['key'];b=[None]*83
            for j,g in enumerate(k['voices']):
                for x in range(g['n']):b[k['D'][g['offset']+x]]=j
            support=collections.defaultdict(set)
            for i,h in enumerate(q['H']):
                for x,y in h['arrows']:
                    if b[x]!=b[y]:support[tuple(sorted((x,y)))].add(i)
            for edge,ii in support.items():
                if len(ii)<2:continue
                hs=[q['H'][i] for i in ii];pairs={(h['i'],h['j']) for h in hs};clocks={(h['i'],h['j'],h['offset']) for h in hs}
                key='one_pair_one_offset' if len(clocks)==1 else 'one_pair_multiple_offsets' if len(pairs)==1 else 'multiple_message_pairs'
                counts[key]+=1
        out[name]=dict(counts)
    save('REPEATED_CROSS_EDGE_ANATOMY.json',dict(scope='Post-pilot description only; no revised support statistic or exclusion. Counts are cross-block edges supported by>=2 canonical windows, summed over independent groups.',arms=out))
    return out
def main():
    clock('delivery_before_documentation',True);checkfreeze();gate=read(D/'PILOT_GATE.json');assert not gate['pass_gate']
    support=support_anatomy();s=read(D/'PILOT_SUMMARY.json')['summary'];an=read(D/'ACCIDENTAL_ANATOMY.json')['arms']
    den=sum(s[a]['guaranteed_edges']+s[a]['accidental_edges'] for a in ARMS);acc=sum(s[a]['accidental_edges'] for a in ARMS);cross=sum(s[a]['cross_block_arrow_occurrences'] for a in ARMS)
    save('VERDICT.json',dict(verdict='NOT_SEPARABLE',pilot=gate,main='NOT RUN: frozen pilot stop rule',stage4='NOT APPLICABLE: no main cohort authorized',stage5='NOT RUN: frozen pilot stop rule; zero Eye reads/hashes/fits',Bstar=None,labelling_bits_removed=None,Eye=dict(a_historical_task_context=81,a_recomputed=None,b=None),total_intransitive_arrows=den,strict_uncertified_arrows=acc,strict_uncertified_share=acc/den,cross_block_arrows=cross,cross_block_share=cross/den,unknown_readable_text=False,recovery_gate_credit=0))
    table=['|Arm|a min / median / max|b min / median / max|Strict guaranteed / uncertified arrows|Uncertified share|Cross-block arrows / unique edges / repeated edges|a≥published81|','|---|---|---|---|---:|---|---:|']
    for name in ARMS+['K0']:
        z=s[name]
        dist=lambda k:' / '.join(str(z[k][v]) for v in ('min','median','max'))
        table.append(f"|{name}|{dist('a')}|{dist('b')}|{z['guaranteed_edges']} / {z['accidental_edges']}|{100*z['accidental_share']:.2f}%|{z['cross_block_arrow_occurrences']} / {sum(z['c']['values'])} / {sum(z['c_multi']['values'])}|{an[name]['at_or_above_published_81']}/8|")
    support_table=['|Arm|One pair, one offset|One pair, multiple offsets|Multiple message pairs|','|---|---:|---:|---:|']
    for name in ARMS:
        z=support[name];support_table.append(f"|{name}|{z.get('one_pair_one_offset',0)}|{z.get('one_pair_multiple_offsets',0)}|{z.get('multiple_message_pairs',0)}|")
    proof='''For a partition P preserved setwise block by block by every covariance relabelling C, a guaranteed arrow x→C(x) has both endpoints in the unique block containing x. Every path in a union of such arrows stays in one block, so its largest component is at most the largest block; dropping edges preserves the bound. Merely permuting blocks would not suffice. For the523 registers, paired states g,f give blockwise left multiplication f_j g_j⁻¹, unchanged by common right updates. The bounds are24,18,32,42 for DICE24,LOCK18,HARP83,DUET83 respectively. [THEORY](../results/intransitive_block_orbit_test_20261030/THEORY.md) states all assumptions and proves the result.'''
    report=f'''# Intransitive block-orbit test — step546, October30,2026

**NOT_SEPARABLE. No readable unknown text appeared or was sought.** The frozen eight-group pilot fails: one-sided exact paired signed-rank p={gate['endpoints']['a']['exact_rank']['p']} for the full union (a), and p={gate['endpoints']['b']['exact_rank']['p']} after singly supported edges are dropped (b). Neither statistic has strict separation. The authorized stop rule ends the experiment here: no32-group main, Stage4 main seal, block-family bound or Stage5 Eye reading. **B* and its labelling-bit reduction are unavailable.** Eye(a)=81 is prior context supplied by the task, not a recomputation; Eye(b) remains unread and unavailable. No family exclusion follows.

## Scope, clock and preservation

Owner/orchestrator Tier1, lane3, one serial worker and numerical pools1. Conservative start **2026-10-30T06:42:43Z**, three-hour10,800-second measured-awake cap, with1,200seconds reserved for delivery. The owner describes this Mac as never sleeping, so UTC elapsed is conservatively charged as awake, including two transient interruption gaps. [CLOCK](../results/intransitive_block_orbit_test_20261030/CLOCK.jsonl) records before/checkpoint entries for every executed stage. Controls/freeze finished07:08:00UTC, the lemma was added and pinned before any pilot packet at07:24:18UTC, pilot completed07:24:20UTC, and the independent replay finished07:27:42UTC. Closeout remains under the original cap.

The input allowlist pins523's unchanged source, prototypes, encoders, all loaded code and nine public books. All task writes, caches and bulk remain in this repository; large FAMILY tables live in ignored generated/ via a tracked relative symlink. No Eye input, map array or hash was opened, fitted or decoded; no private fixture, scratch search, historical answer, game/save/login, download/install, contact/external research post, other-process inspection/intervention, system/power setting or event log was used. Lane15's538 dihedral provenance paths were not touched. Shared ledgers,README,AGENTS and research maps are unchanged; only this task's pending handoff is written.

## Lemma and frozen measurement

{proof}

All canonical i<j detections are used: the unchanged523/PMG two-sided maximal bijective windows, length≥24, strength≥3, literal equalities≤one quarter, and the same prefix trimming. On the historic Eye this is the18-map set including13 extras; synthetic groups are not forced to have18 maps. Statistic(a) is the largest undirected union component on all83 labels. Statistic(b) retains an unordered edge only if at least2 distinct canonical windows support it; reversed copies do not count, but overlapping windows can. Statistic(c) is the number of unique unordered cross-block edges under the true synthetic partition. Directed arrows are counted once per passage for the guarantee/accident anatomy; these denominators differ from(c).

The pre-packet [PROTOCOL](../results/intransitive_block_orbit_test_20261030/PROTOCOL.json) and [FREEZE](../results/intransitive_block_orbit_test_20261030/FREEZE.json) fix all settings and verdict rules. Eight paired source groups per arm (4EN/4FI), fresh namespace546100000+, use523's exact TB3/A+BE3 source, reader/action tables and key algorithms. The source's EDIT_NAMESPACE deliberately stays523000000, with new trial numbers. K0's guards are verified inactive. The power gate is strict DICE24-below-K0 range separation, or one-sided exact paired signed-rank p≤.01, for(a) OR(b). Ties receive midranks and zero differences are omitted; no statistic was substituted after observing the pilot.

The six frozen cyclic arms have sizes B+(83−B), B∈{{41,55,66,72,76,79}}; their actual largest blocks are42,55,66,72,76,79. Reader counts are round-half-up(A·B/83) and the remainder, with DUET's fixed routing shuffle and uniform legal right-step rules. BLOCK41 reproduces DUET's prototype exactly at A27/A30. Their32-group study was conditional on a passing pilot and was not run.

The planned main verdict would exclude an original arm only if both marginal reaches of the sealed Eye(a),(b) were≤1/32. INTRANSITIVE_EXCLUDED requires all4 and an available B*;1–3 yields PARTIAL_EXCLUSION; no eligible exclusion yields NOT_SEPARABLE. B* was frozen as the smallest tested largest block whose inclusive add-one joint upper tail is≥.05. The requested bits would be log₂(83!/(B*!(83−B*)!)) for relative permutations of a **known** partition. An arbitrary D still has83! possibilities: these are not recovered key bits. No interpolation, monotonicity theorem or universal bound follows from finite-prior samples.

## Required pre-packet controls and exporter rehearsal

All [CONTROLS](../results/intransitive_block_orbit_test_20261030/CONTROLS.json) pass. A hand-built alternating two-strip packet has25 canonical passages and union exactly K2,2: a=b=4, four edges and79 isolated vertices. A separate support oracle checks reversal suppression, loops and a=4,b=2. A planted common-input cyclic fixture gives a=42, the largest block, with zero accidental/cross-block arrows. A planted different-input two-C24 fixture yields K24,24: a=48,c=576, all arrows cross-block and accidental. A full-label permutation leaves graph statistics unchanged.

Before the pilot, the actual serializer→aggregator→verdict→Markdown/prose route is rehearsed on every actual name (four originals,K0,six BLOCK arms), covering INTRANSITIVE_EXCLUDED, two PARTIAL_EXCLUSION cases, NOT_SEPARABLE, FAILED_CONTROL, the1/32 boundary and an unavailable-bound branch. A fresh empty second tree copies every changed pre-packet source file and reproduces the scientific controls and every serialized fixture/report byte for byte. An injected off-by-one component bug is rejected semantically. The first rehearsal caught arm ordering after JSON key sorting; this was corrected before freezing or generating pilot packets, and the failed preparation is preserved in generated/control_preparation_first with [correction receipt](../results/intransitive_block_orbit_test_20261030/CONTROL_PREPARATION_CORRECTION.json).

## Pilot distributions and accidental bridges

{chr(10).join(table)}

These are eight-group pilot summaries, not32-group main results. Complete distributions and per-group c counts are in [PILOT_SUMMARY](../results/intransitive_block_orbit_test_20261030/PILOT_SUMMARY.json) and [FEATURES](../results/intransitive_block_orbit_test_20261030/PILOT_FEATURES.csv). DICE24(a) spans3–82 versus K0's41–83, and DICE24(b) spans1–79 versus K0's36–80. Exact rank tails are73/256 and25/256. The frozen direction and p≤.01 condition both fail; no fresh Eye comparison is authorized.

Across the four intransitive arms there are **{den:,}** detected per-passage arrows:8,871 strictly guaranteed and10,764 uncertified under the frozen passage-start rule (**54.82%**). That conservative label must not be mistaken for a pure chance rate. Of those uncertified arrows,9,073 have a local equal-input witness under a different current covariance. Only**1,691/19,635=8.61%** lack any equal-input witness. A detected window can straddle a source edit and then a common suffix; the latter arrows need not agree with its starting-state map even though their local equal-input explanation is exact. We retain the frozen categories and separately disclose this anatomy without regrading or changing the pilot.

The unambiguous bridges are **1,148/19,635=5.85% cross-block arrow occurrences**, making**950 unique cross-block edges** summed over32 independent intransitive groups. Every cross-block arrow aligns unequal plaintext and cannot be guaranteed by a block-preserving covariance. Even after the support≥2 rule,**171 cross-block edges** remain (DICE39,LOCK58,HARP39,DUET35). Their support sources are below. Repeated windows on one pair/offset are not independent passages of source evidence; 133 of these 171 edges use only one pair/offset.

{chr(10).join(support_table)}

The guaranteed-only graph maxima are exactly24,18,32,42, as the lemma requires. Detected full unions nevertheless reach the published81 threshold in1/8,0/8,3/8,2/8 respectively. This answers the title question affirmatively for DICE,HARP,DUET under these frozen priors; LOCK attains80 in this small pilot, not an exclusion.

## Independent replay and delivery

The second supplied-key physical encoder re-encrypts/decodes all40,**41,080characters** exactly. A separately written physical-deck covariance calculation and independent BFS reproduce all**26,086detected arrow classifications** and every(a),(b),(c), support histogram and guaranteed/accidental subgraph. All guaranteed graphs respect their true blocks. A new empty output directory regenerates the same40 public-source packets, jobs and scores byte for byte, and the numerical summary, report and pilot gate agree exactly; independently enumerated signed-rank tails agree. IO receipts differ only by the intentional jobs-directory location, normalized in the [replay receipt](../results/intransitive_block_orbit_test_20261030/REPLAY.json); the initial literal-IO comparison failure and correction are documented without changing any scientific output.

The main and Eye stages are **stopped by the frozen procedural rule**, not blocked by missing implementation, data or time. No Stage4 seal is asserted and no Eye(b) value is invented. The98%+proven-equivalence recovery gate is unchanged, with zero recovery credit, Tier2 promotion or cipher SIGNAL. Compact receipts and source are committed; ignored bulk has a size/SHA256 manifest and exact [reproduction command](../results/intransitive_block_orbit_test_20261030/REPRODUCE.md). Delivery runs whitespace and staged artifact-budget checks, commits only owned files, and pushes origin main with rebase if needed.

NEXT: Validate an overlap-disjoint passage-support filter on fresh synthetic DICE24/K0 groups before any Eye reading.
'''
    # Keep prose readable while preserving exact model IDs and file paths.
    replacements={'step546':'step 546','October30,2026':'October 30, 2026','no32-group':'no 32-group','Stage4':'Stage 4','Stage5':'Stage 5','Tier1':'Tier 1','lane3':'lane 3','pools1':'pools 1','three-hour10,800-second':'three-hour 10,800-second','with1,200seconds':'with 1,200 seconds','finished07:':'finished 07:','at07:':'at 07:','completed07:':'completed 07:','pins523':'pins 523','Lane15':'Lane 15','523 registers':'523 registers','the523':'the 523','are24,18,32,42':'are 24, 18, 32, 42','the18-map':'the 18-map','including13 extras':'including 13 extras','have18 maps':'have 18 maps','all83 labels':'all 83 labels','least2 distinct':'least 2 distinct','use523':'use 523','all4':'all 4','available B*;1–3':'available B*; 1–3','have83!':'have 83!','below32':'below 32','are42,55,66,72,76,79':'are 42, 55, 66, 72, 76, 79','Their32-group':'Their 32-group','has25 canonical':'has 25 canonical','and79 isolated':'and 79 isolated','four originals,K0,six':'four originals, K0, six','the1/32':'the 1/32','not32-group':'not 32-group','spans3–82':'spans 3–82',"K0's41–83":"K0's 41–83",'spans1–79':'spans 1–79',"K0's36–80":"K0's 36–80",'are73/256':'are 73/256','arrows:8,871':'arrows: 8,871','and10,764':'and 10,764','arrows,9,073':'arrows, 9,073','Only**':'Only **','making**':'making **','over32 independent':'over 32 independent','rule,**':'rule, **','DICE39,LOCK58,HARP39,DUET35':'DICE 39, LOCK 58, HARP 39, DUET 35','exactly24,18,32,42':'exactly 24, 18, 32, 42','published81':'published 81','in1/8,0/8,3/8,2/8':'in 1/8, 0/8, 3/8, 2/8','attains80':'attains 80','all40,**41,080characters**':'all 40 groups, **41,080 characters**','all**26,086detected arrow classifications**':'all **26,086 detected arrow classifications**','same40':'same 40','The98%':'The 98%','Tier2':'Tier 2','every(a),(b),(c)':'every (a), (b), (c)'}
    for old,new in replacements.items():report=report.replace(old,new)
    (ROOT/'notes/INTRANSITIVE_BLOCK_ORBIT_TEST_20261030.md').write_text(report)
    pending='''Step546 proves that guaranteed passage arrows cannot cross fixed covariance blocks, but the eight-group pilot fails to separate DICE24 from K0 (a p=.28515625,b p=.09765625). Accidental bridges can join small blocks into81–82-label components, so the frozen rule stops main/Eye work with NOT_SEPARABLE and no exclusion or readable unknown text.

|Tier|ID / hypothesis|Test and numerical result|Disposition / reference|
|---|---|---|---|
|1|IBO-lemma: guaranteed block-preserving covariance arrows stay inside blocks.|Setwise-block proof; native bounds24/18/32/42; physical-deck audit40groups and26,086arrows passes.|NOTHING for an unconditional detected-map bound; [report](../INTRANSITIVE_BLOCK_ORBIT_TEST_20261030.md).|
|1|IBO-power: union component(a) or support≥2 component(b) separates DICE24 from K0.|8paired groups/arm,4EN4FI; medians a/b DICE68.5/40.5,LOCK76/42,HARP78.5/50,DUET79.5/71,K067/60; exact rank73/256,25/256.|UNCLEAR / NOT_SEPARABLE. Main, bound B* and Eye reading stopped by frozen gate.|
|1|IBO-accidents: accidental cross-block detected arrows can merge voices.|4arms19,635arrows;1,148cross-block(5.85%);950unique edges,171survive support≥2; largest detected a82/80/82/82 versus guaranteed24/18/32/42.|NOTHING for direct intransitive exclusion; local equal-input anatomy distinguishes54.82%strict uncertified from8.61%without any equal-input witness.|

NEXT: Validate an overlap-disjoint passage-support filter on fresh synthetic DICE24/K0 groups before any Eye reading.
'''
    (ROOT/'notes/pending/step546_IDEAS_ROWS.md').write_text(pending)
    save('GENERATED_MANIFEST.json',dict(files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file()],regeneration='python -B results/intransitive_block_orbit_test_20261030/reconstruct546.py --output generated/reconstruction_fresh',family_symlink='FAMILY.json -> generated/FAMILY.json; setup/family function deterministically regenerates this ignored bulk table',scope='Includes preserved failed preparation, graph/exporter fixtures, two complete same-seed pilot packet trees and reconstruction.'))
    save('PRESERVATION.json',dict(frozen_files_unchanged=True,Eye_reads=0,Eye_hashes=0,Eye_fits=0,other_processes_touched=0,shared_files_modified=[],readable_unknown_text=False,all_bulk_under_generated=True,stage3_4_5_stopped_by_frozen_pilot=True))
    clock('delivery_documentation_checkpoint',True)
if __name__=='__main__':main()
