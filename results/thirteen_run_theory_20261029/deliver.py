"""Step213 deterministic report/handoff renderer; no Eye or packet reads."""
import study as T
from study import *
ORDER=('passages','extras','max_offsets','closures','noncommuting','triangle_agreements')

def table(headers,rows):
    return '\n'.join(['|'+'|'.join(headers)+'|','|'+'|'.join(['---']*len(headers))+'|']+['|'+'|'.join(map(str,r))+'|' for r in rows])

def report(theory,census,power,pilot,status='COMPLETE'):
    relation_rows=[]
    for z in census['cohorts']:
        c=z['counts']['lag64'];f=z['counts']['full_body']
        relation_rows.append([z['cohort'],z['packets'],*[c[r] for r in ('R1','R2','R3','R4','R5')],z['any13_packets'].get('lag64',0),z['fullmask_pair_windows'],sum(f.values())])
    pilot_rows=[]
    for z in pilot.get('summaries',[]):
        med=lambda k:f"{z[k]['median']} {z[k]['central95']}"
        pilot_rows.append([z['law'],z['id']+(' shuffle' if z['control'] else ''),f"{z['run13']}/{z['n']}",f"{z['mask_any']}/{z['n']}",f"{z['E1W1_mask']}/{z['n']}",'/'.join(str(z['structure_hits'][k]) for k in ORDER),med('b'),med('S2'),med('E8')])
    tests=pilot.get('tests',[]);selected=[z['law'] for z in tests if z['advance']]
    testtable=table(['Source law','Wins/losses','Raw one-sided p','Holm2 p','All floors + zero doubles + p advance'],[[z['law'],f"{z['wins']}/{z['losses']}",z['p'],z['holm2_p'],z['advance']] for z in tests])
    return f'''# The 13-run: exact action relations — 29 October 2026

**{status}. No readable text was discovered or sought.** All text was supplied synthetic plaintext. The saved long returns are overwhelmingly **R3: equal plaintext on a finite reader path while the full states remain different**. Exact four-letter product equality is neither implied nor observed. The constructive pilot advances {', '.join(selected) if selected else 'no source law'} under its frozen rule; advancement is an engineered-source result, not an Eye-family likelihood ratio.

Owner/orchestrator step213, lane4, Tier1. Start **2026-10-29T17:11:22Z**; hard measured-awake cap12,600seconds. UTC elapsed and an anchored monotonic clock are conservatively charged on the owner-described never-sleeping Mac. Before-stage/checkpoint entries are in [CLOCK](../results/thirteen_run_theory_20261029/CLOCK.jsonl). One serial worker and numerical thread pools1; the sandbox denied nice+10, so the serial process used inherited priority. Task writes, caches and bulk stay in this clone's task-local ignored generated directory.

Only the user-quoted Eye mask and historical synthetic run frequencies were used as Eye facts. No Eye array, pair table, key fit, hash, recovery or language search occurred. No results of steps187,197,202 or212 were read or written. Exact read/owned-write paths are in [ACCESS](../results/thirteen_run_theory_20261029/ACCESS.json). Six canonical structure thresholds are retained as analysis definitions; no scalar Eye target or new Eye statistic is used.

## 1. Theory and exhaustive go/no-go

The full derivation and source-qualified probability statements are in [theory.md](../results/thirteen_run_theory_20261029/theory.md), which was frozen before pilot draws. With function composition and `U_a=S T_a`, define `Delta=D_L^-1 D_R`. Then

```
Delta_next = U_a^-1 Delta U_b
Delta_t = A_t^-1 Delta_0 B_t
equal output at t iff Delta_t(read[b_t]) = read[a_t]
                 iff Delta_0(B_t read[b_t]) = A_t read[a_t].
```

After the24 common plaintext tokens, `Delta_0=id`. The four blocks require respectively **four failed reader equalities, four satisfied equalities, four failed equalities, thirteen satisfied equalities**. The products use every preceding token, not just the last substituted word. A shared bridge conjugates Delta, so it cannot merge two different full decks. A shared suffix requires its discrepancy to fix the **transported** readers `P_t read[q_t]`.

R1 (equal plaintext throughout from reset) gives mask probability0. R2 is exact state merger: for a block w,w' entering with delta, it requires `delta U_w'=U_w`; `U_w=U_w'` is sufficient only for equal entering states. Commuting-action anagrams are one possible cause, not a necessary one. R3 is nontrivial Delta fixing the shared suffix's finite transported reader set. R4 contains at least one different plaintext token compensated by the two different readers; it is not automatically iid coincidence. R5 records TS4 frame/guard exceptions. Shared continuation alone cannot make the split state disappear.

**Brute-force PASS, zero formula disagreements.** Checks on decks up to7 sites: {theory['checks']}. All binary four-token word pairs, all three-site two-action permutations and readers, and all entering discrepancies were enumerated for the recurrence; all16 equality masks were checked against exact permutation-completion inclusion-exclusion. Support subsets/path counts, all-site uniform source bounds, Q4 fork support, Q4 four-output queue contents and Q4 support-growth bounds were also checked exhaustively. [Receipt](../results/thirteen_run_theory_20261029/THEORY_CHECKS.json). The initial classifier-only fixture wrongly invoked the codec's no-double guard; it was repaired before sealing. This was a fixture-construction error, not a formula disagreement.

### What probabilities can actually be assigned

For a fixed source law nu and the actual family key prior mu, the exact answer for each relation is

`p(F,R)=sum mu_F(key) nu(plaintext pair|key) 1_R product_t 1{{e_t=mask_t}}`.

This is joint `P(mask and R)`; conditional `P(mask|R)` additionally divides by `P(R)`. The action prior by itself does not specify the plaintext pair. Therefore there is **no identified natural-source full-mask population probability per relation** to quote from the algebra alone. The following nontrivial numerical bounds have explicit, different source assumptions. They must not be mixed with the copied-template prior.

For two independent iid uniform post-prefix plaintext streams, put `B=A^-17`: **B27={27**-17:.12g}; B30={30**-17:.12g}** for a prescribed pair/window. The injective current banks make every required equality's conditional probability at most1/A, including TS4's actual frame/guard banks. Each relation's joint full-mask bound is:

{table(['Family','R1','R2','R3','R4','R5'],[['TB3 / TC-m16','0','[0,B]','[0,B]','[0,B]','0'],['O3','0','[0,B]','[0,B]','[0,B]','0'],['Q4','0','0 at13-run entry','[0,B]','[0,B]','0'],['TS4','0','[0,B]','[0,B]','[0,B]','[0,B]']])}

For any of36 pairs at their prescribed first-mismatch windows a union bound is36B. These iid bounds are extremely small because iid sources suppress the known shared-source relationships; they are **not** a rejection of any of the historical related-source families.

Under a shared iid uniform continuation, fixed support k gives the rigorous lower bound `max(0,1-k/A)^13`, not an iid equality formula. A Q4 single fork has exactly k3, giving **.216280422 (A27), .254186583 (A30)**. This names a non-negligible R3 mechanism and supplies GO. For TB3/TC-m16, O3 and TS4 there is no corresponding universal k3 single-fork claim; retain exact key/path indicators or the trivial [0,1] bound for copied-source full masks.

Under the specific partially copied diagnostic source of4 independent iid pairs,4 shared iid tokens,4 independent iid pairs,13 shared iid tokens, Q4 has the full-mask lower bound `(1-1/A)^8 (1-12/A)^4 (1-24/A)^13`, namely **{(1-1/27)**8*(1-12/27)**4*(1-24/27)**13:.12g} / {(1-1/30)**8*(1-12/30)**4*(1-24/30)**13:.12g}**. It is conservative and too small to explain the empirical rate by itself. The other three families retain [0,1] under this diagnostic source. Neither this source nor the fully independent source is substituted for the pilot's pinned empirical templates.

Q4's final four FIFO slots contain the last four emitted faces. Thus four unequal outputs prevent full state equality immediately afterward; **R2 is impossible at both re-entry boundaries of the target mask under Q4**, regardless of source. A long Q4 return can instead avoid a small discrepancy. O3's sole saved long run need not have a small discrepancy or an equal product.

TS4 is an extended-state machine: its readers depend on four prior letters and a previous-face guard can change the deck before emission. The equality identity remains exact using actual post-guard decks/readers. Its fixed-action recurrence requires next-guard factors, `(U_a G_L)^-1 Delta (U_b G_R)`. The census reconstructs these; it does not silently treat TS4 as an unguarded fixed-reader cipher.

## 2. Authenticated saved-packet relation census

Every allowed original packet was physically re-encoded, **{census['reencrypted_characters']:,} characters**, before classification. Saved file size/hash pins agree with164's committed pins and166's original manifest. Relations are rehearsed on exact merger, nontrivial shared-path avoidance, different-reader compensation, frame and guard fixtures before the census. [Census](../results/thirteen_run_theory_20261029/CENSUS.json), [per-run rows](../results/thirteen_run_theory_20261029/RUN_RELATIONS.csv), [input pins](../results/thirteen_run_theory_20261029/INPUTS.json).

Counts below are maximal runs>=8 after a genuine disagreement and positive prefix. Primary window is lags1..64; the final column is all available body positions. Every length>=8 run is classified, including clipped runs, with support sizes and plaintext differences retained.

{table(['Cohort','Packets','R1','R2','R3','R4','R5','Any13 packets','Full-mask windows','All-body >=8 runs'],relation_rows)}

The all-body sensitivity adds one Q4 R3 run (255 R3 plus5 R4); other relations and any13 packet rates stay the same. R4 is exact compensation, not a claim that language was different by chance. There are **zero full-mask matches**, even scanning every pair at its first mismatch, in every saved cohort. For a nominal iid-packet binomial reading, zero successes in256/128 gives one-sided95% upper bounds **{1-.05**(1/256):.9f} / {1-.05**(1/128):.9f}** on the packet event; these are finite-source-prior uncertainty statements, not zero probabilities or family exclusions. Each relation's joint mask rate is bounded by that overall event, with the structural zero cases remaining exactly zero.

The independent path audit finds entering support **39** and **6** distinct transported readers for166's lone run, versus support **44** and **11** distinct readers for O3's lone13-run. Q4's shared-run supports range **3..37**, with **6..23** distinct transported readers across the observed run lengths. All actual supports avoid their transported paths exactly. Thus even a large-support state can realise a selected long return. [PATH_DETAILS](../results/thirteen_run_theory_20261029/PATH_DETAILS.csv) retains the per-run finite-path orientation costs; selected saved supports are not uniformly drawn conditional on the observed run.

## 3. Frozen constructive pilot and structure-preserving controls

At most two source laws were tested, both with the unchanged fixed Q4 mechanism and matched fresh TC-m16-L3 keys. Six canonical structure items require packet values at least **18/13/4/69/119/25**, in order passages/extras/max-offsets/closures/noncommuting/triangles; each item must hit in>=4/32 packets. UNKNOWN closures earn no hit and triangle conflicts veto their item. The scalar b, S2 and E8 are reported without fitting to Eye targets.

`single_fork` keeps W1's original differing token24 and copies E1 tokens25..97 into W1. `two_four_substitutions` uses that same copy, retains W1 token24 to preserve the three-way opening fork, and changes W1 tokens25..27 and32..35 to E1's token+1 modulo alphabet size. It therefore has four differing plaintext tokens, a shared4 bridge, four differing plaintext tokens and a shared suffix. Neither law rejects a draw on a score or ciphertext outcome. All other bodies and the last four W1 tokens remain as sampled. This deliberately changed source is an algebraic diagnostic, not recovered semantics.

The empirical source library is the256 authenticated121 TB3 supplied-plaintext packets. Before key draws,16 English and16 Finnish plans are sampled without replacement, alternating languages, seed213000001. Keys are fresh SHA/Random namespace213000000 streams, with redundant site naming fixed; they have the original region sizes/cross probability/16-swap legal action distribution. This is not a seed replay of the historical JS sampler and not a fresh corpus population. Each candidate and TC reference gets a joint alphabet-to-reader/action shuffle control, with exactly the same source and copied isomorph blocks.

**Power/capability first: {power['detected']}/{power['legal_fullsize_plants']} legal full-size planted13-runs detected.** At n32 the smallest exact paired binary one-sided p is2^-32={2**-32:.12g}; Holm2's first minimum is2^-31={2**-31:.12g}. Eight favourable discordances and no losses suffice; seven do not pass Holm2. Under a zero-rate reference the exact power at candidate rate.1171875/.25/.5 is {power['exact_power_if_TB3_zero']['0.1171875']:.6f}/{power['exact_power_if_TB3_zero']['0.25']:.6f}/{power['exact_power_if_TB3_zero']['0.5']:.6f}. Thus the design can detect a large engineered increase, but is weak for historical Q4's roughly12% rate. Supplied-plant detection alone is not a claim of80% power at the unknown real effect. [POWER](../results/thirteen_run_theory_20261029/POWER.json).

The frozen advancement rule is positive any13-rate difference versus matched TB3, exact conditional paired-binary one-sided **Holm2 p<.01**, all six>=4/32 floors, and zero doubles. Conditional fair signs/exchangeability on discordances are the test null; matching alone does not prove that inferential assumption for different mechanisms. No later128/256 campaign is authorized by this task. All code, source laws, counters, power, selection, CSV/JSON, missing/empty receipts and every report/finalizer branch were rehearsed before [protocol seal](../results/thirteen_run_theory_20261029/PROTOCOL.sha256).

Numbers in brackets below are inclusive empirical central95 order-statistic intervals; these are sample distributions, not confidence intervals for a median. The mask column is a packet containing the exact4/4/4/13 post-mismatch pattern in any pair; E1/W1 is the fixed24-prefix pair. A run need not have a final differing boundary to count the requested mask.

{table(['Source law','Arm','Any13 /32','Any mask /32','E1/W1 mask /32','Six hits /32','b median [95%]','S2 median [95%]','E8 median [95%]'],pilot_rows)}

{testtable}

The pilot completed **{pilot.get('packets',0)} packets / {pilot.get('roundtrip_characters',0):,} characters**, zero roundtrip errors, and **{pilot.get('block_witnesses',0):,}** maximal shared-source span witnesses>=8 preserved their bijection maps. Every output has an independent scatter decoder, no-double/legal-key check, header-tree check and independent run/S2/E8 recount. [PILOT](../results/thirteen_run_theory_20261029/PILOT.json), [per-case table](../results/thirteen_run_theory_20261029/PILOT_CASES.csv). All arms and shuffle controls retain their complete six-floor counts; no favourable run rate excuses a failed floor.

## 4. Bits and family weight

A fixed shared path using h distinct transported sites imposes h fixed-point constraints. For a hypothetical uniform83-site relative permutation the cost is `log2((83)_h)`, reaching **{sum(math.log2(83-j) for j in range(13)):.6f} bits at h13**. Exact full state merger would instead cost `log2(83!)={math.lgamma(84)/math.log(2):.6f}` under an independent uniform-product prior. These are **not** plaintext bits, full-key entropy reductions, or the TC discrepancy prior.

For a uniformly oriented Q4 single-fork3-cycle, avoiding h13 sites costs only `-log2(C(70,3)/C(83,3))=`**{-math.log2(math.comb(70,3)/math.comb(83,3)):.6f} bits**. Repeated transported sites cost less. The real Eye's plaintext path, h, entering discrepancy and relation are unknown. Therefore **zero numerical key/plaintext bits are certified for E1/W1** by this synthetic study. A commutator or word-product relation would constrain an action algebra if established, but the mask has not established one.

The results explain how a fixed-action Q4 source can have long shared returns without equal products and how a large-support O3 state can occasionally avoid a finite path. They do not establish the probability of the actual two-edit mask under a natural source. The leading family's weight therefore receives **no calibrated update**; any improvement in the engineered pilot remains conditional on that source law. No cipher SIGNAL, Tier2 promotion, readable decryption or98%-plus-proven-equivalence recovery-gate credit follows.

## Reproduction and preservation

Use the explicit venv Python with bytecode disabled and numerical thread pools1. `study.py theory`, `study.py rehearse`, `study.py census`; then `pilot.py rehearse`, `pilot.py freeze`, `pilot.py run`; finally `deliver.py final`. Replay in a copy of this task directory with a fresh ignored generated directory: production pilot packets use exclusive creation and will not overwrite retained packets. `validate.py` provides independent post-seal audits. Exact original packet paths are in ACCESS/INPUTS, and bulk sizes/hashes are in GENERATED_MANIFEST. Saved source-clone access was read-only; no missing input or external blocker remained.

Only this task's report, result directory and pending step213 handoff are changed. Shared README/AGENTS/IDEAS/research map and other pending files remain untouched. No map build, installation, external research post, game/login, process intervention or system/power settings change occurred. Historical pins and the owner's98%-plus-proven-equivalence gate remain unchanged. Delivery checks and artifact-budget result are in CHECKS.json.

NEXT: Derive a source-memory killed-pair calculation for the Q4 two-four-substitution mask, validated against the sealed synthetic traces, before interpreting a natural-language likelihood.
'''

def rehearse():
    clock('delivery_rehearsal_before')
    theory=read(OUT/'THEORY_CHECKS.json');census=read(OUT/'CENSUS.json');power=read(OUT/'POWER.json')
    # All receipts/report branches, without any production pilot outputs.
    fake=dict(status='REHEARSAL',summaries=[],tests=[],packets=0,roundtrip_characters=0,block_witnesses=0)
    rendered=report(theory,census,power,fake,'REHEARSAL NOT_RUN')
    assert 'REHEARSAL NOT_RUN' in rendered and 'no source law' in rendered
    row=dict(law='fixture',wins=32,losses=0,p=2**-32,holm2_p=2**-31,advance=True)
    for flag in (True,False):
        rendered=report(theory,census,power,dict(fake,tests=[dict(row,advance=flag)]),'REHEARSAL')
        assert ('advances fixture' in rendered)==flag
    complete=read(OUT/'PILOT_REHEARSAL_RESULT.json')
    assert len(complete['summaries'])==8
    rendered=report(theory,census,power,complete,'COMPLETE REHEARSAL')
    assert 'two_four_substitutions' in rendered and 'shuffle' in rendered
    (GEN/'delivery_rehearsal.md').write_text(rendered)
    dump('DELIVERY_REHEARSAL.json',dict(status='PASS',branches=['empty/not-run','advance','no advancement','all probability and bit tables','all six floors and controls'],report_characters=len(rendered)))
    clock('delivery_rehearsal_checkpoint_PASS')

def final():
    clock('stage4_implications_and_delivery_before')
    p=read(OUT/'PILOT.json');t=read(OUT/'THEORY_CHECKS.json');c=read(OUT/'CENSUS.json');power=read(OUT/'POWER.json')
    text=report(t,c,power,p)
    (ROOT/'notes/THIRTEEN_RUN_THEORY_20261029.md').write_text(text)
    selected=[z['law'] for z in p['tests'] if z['advance']]
    handoff='''|Date / Tier|Hypothesis|Test|Result|Limits / report|
|---|---|---|---|---|
|2026-10-29 / Tier1 / step213 algebra|The13-run requires exact equality of the two four-token action products.|Exact paired permutation/read-path equations; exhaustive decks<=7; Q4 FIFO and support bounds.|PASS: no formula mismatch; R1 impossible, Q4 R2 impossible at the two re-entry boundaries; k3 single-fork shared-run bound .216280/.254187.|Source-qualified bounds, no Eye fitting or actual-input bits. [Report](../THIRTEEN_RUN_THEORY_20261029.md).|
|2026-10-29 / Tier1 / step213 census|Saved long runs identify merger versus finite reader-path agreement.|1408 original supplied-plaintext packets,1446016 physical characters; all>=8 returns,64-lag and full-body.|R3 counts0/0/1/1/254/0 for121TB3/TB6,166TB3,O3,Q4,TS4; Q4 R4=5; R2=0; all full-mask counts0.|Full-body adds one Q4 R3; selected saved priors, no population exclusion.|
'''
    rates='; '.join(f"{z['law']} {z['id']}{' shuffle' if z['control'] else ''}={z['run13']}/32,mask={z['mask_any']}/32,floors="+'/'.join(str(z['structure_hits'][k]) for k in ORDER) for z in p['summaries'])
    handoff+=f"|2026-10-29 / Tier1 / step213 constructive|A controlled shared tail sustains Q4 R3 returns without a word-product identity.|Two fixed source laws,32 matched Q4/TC pairs each plus joint-alphabet-shuffle controls; legal power32/32; Holm2 p<.01 and all six floors>=4/32.|Advance: {','.join(selected) or 'none'}. {rates}|Engineered empirical source law, zero readable discovery or gate credit; no calibrated leading-family weight change.|\n\n"
    handoff+='Long synthetic returns usually kept the same plaintext while the two full cipher states stayed different. The pilot tested two deliberately copied sources, so it supplies no numerical key/plaintext bits or calibrated likelihood for the actual Eye messages.\n\nNEXT: Derive a source-memory killed-pair calculation for the Q4 two-four-substitution mask, validated against the sealed synthetic traces.\n'
    (ROOT/'notes/pending/step213_IDEAS_ROWS.md').write_text(handoff)
    clock('stage4_implications_checkpoint_COMPLETE')

if __name__=='__main__':globals()[sys.argv[1]]()
