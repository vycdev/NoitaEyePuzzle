"""Declare kernel, group split, validation, and conditional later stages before fitting."""
from common import *
def main():
    clock('Stage1 before input authentication and protocol freeze')
    paths=[S0,S234,GRID,PILOT,
           ROOT/'results/joint_corner_encoder_20261029/GENERATED_MANIFEST.json',
           S234.parents[1]/'GENERATED_MANIFEST_V2.json',
           ROOT/'results/source_agreement_inversion_20261029/GENERATED_MANIFEST.json',
           ROOT/'notes/SOURCE_AGREEMENT_INVERSION_20261029.md',
           ROOT/'notes/S2_PROVENANCE_ATTRIBUTION_20261029.md',
           ROOT/'AGENTS.md']
    pins=[pin(p) for p in paths]
    for p,manifest in [(S0,paths[4]),(S234,paths[5]),(GRID,paths[6]),(PILOT,paths[6])]:
        entries=json.loads(manifest.read_text())['files']
        match=[x for x in entries if x['path'].replace('\\','/').endswith('/'+p.parent.name+'/'+p.name)]
        # Full generated/path suffix, never basename-only selection.
        assert len(match)==1,(p,len(match))
        actual=pin(p);assert all(actual[k]==match[0][k] for k in ['bytes','sha256']),(p,actual,match[0])
    protocol=dict(namespace=260000000,utc=dt.datetime.now(dt.timezone.utc).isoformat(),
        sources='239 uses saved229 TB3-S0 study only (32);234 TB3 arm only (256). No alphabet controls or T0 training. Saved252 main28x16 candidate cells are external prospective-to-this-fit validation, historically exposed aggregates, not new blind draws.',
        split='Within study/language, sort groups by SHA256(canonical([260000000,study,trial])); first half training, remainder held out. All pairs/positions from one source/key group stay together. Verify no identical action/read key or plaintext across split.',
        clock='fork d=first plaintext mismatch, proven identical to first ciphertext mismatch for reset and injective reads; require0<d<end; lags1..32.',
        covariates='agree at current lag; j_pre counts disagreements d..t-1 INCLUDING fork, j_current also includes t; gap=t-last prior disagreement for current agreement,0 otherwise. Full fixed count F and reader-bank restricted count F_R are measured diagnostics only.',
        kernel='Six parameters. If disagree p=sigmoid(b_diff). If agree p=q+(1-q)*sigmoid(b_early-exp(b_decay)*(j_pre-1)+b_gap*log1p(gap)+b_lag*log(lag)), q=sigmoid(b_samefloor).',
        bounds=[[-9,-2],[-9,-1],[-8,8],[-5,2],[-2,2],[-2,2]],
        initial=[-4.4,-4.4,0,-.5,0,0],
        fit='Single deterministic L-BFGS-B binomial maximum likelihood, all training opportunities equal weight; fixed ridge .01*sum(beta^2)/2 except baseline intercepts, convergence tol1e-9,maxiter1000. No model or seed selection, no held-out refit.',
        forecasting='Source-only public API takes plaintext and six frozen coefficients, no key, F, reader, ciphertext or saved scores. Sum hazards per packet for S2/bins; E8=first8 expected mass / total expected mass; cell median over16 packet predictions. E8 is ratio of expectations, not expectation of random ratio.',
        external_gate='PASS iff predicted median S2 within20% observed AND predicted median E8 within.05 observed in >=22 of28 cells. Freeze model coefficients and all forecasts before outcome aggregation. Failure KERNEL FAIL stops Stages2/3/4 (all stages gated on previous).',
        heldout='Report packet errors, calibration and median errors pooled and bystudy/language; no extra selected pass criterion; external gate remains binding.',
        diagnostics='Conjugation preserves global F on equal actions; restricted F_R need not be preserved. Measure changes on disagreements including gains. Compare F_R/A and F/83 with observed returns descriptively; never feed either to kernel.',
        drift='All5 L12 e-level zero/negative drift contrasts separately for4 saved pilot and16 main groups. Show final fork-relative agreement bins, disagreements through8/16/32, gaps, number of changed pair windows and final plaintext positions; per-packet median late-share deltas distinguish masks from return response.',
        inversion_if_pass=dict(burst_lengths=list(range(0,17)),burst_laws=['fixed','geometric'],late_agreement=[.5,.6,.7,.8,.9,.95,1],secondary_start_rates=[0,.01,.03,.06],secondary_lengths=[1,2,4],
            analysis='Exact distribution propagation on32-step pair histories, initial fork mismatch. Parameters define initial disagreements then agreeing/nonagreeing late Bernoulli background with independent geometric secondary bursts. No physical packet draws. Qualify expected36-pair S2 50..85,E8<=.30,late17..32>=25.',
            realizability='Published opening tree and positional substitutions only. Pair equality must form an equivalence relation at every clock; nested forks can impose conflicting pair burst demands. Provide concrete nine-body construction before any draw, or INFEASIBLE BY KERNEL.',
            plausible_band=dict(repeat_positions=[290,436],repeat_classes=[89,133],plaintext_X2_per_postopening_token=[.3,3.0],
                qualification='Repeat-map bands +/-20% rounded outward around363/111; X2/N is a broad natural-language plausibility guard, not an Eye plaintext target, whose value is unknown. Same passage-only detector as252. Frozen before any packet draw.')),
        capability_if_prior_pass='Eight fresh EN/FI paired packets, burst8 then full agreement versus S0; predicted direction is candidate E8 lower; median paired delta<=-.10 required. Planned binding main n32 has exact all-decrease sign floor2^-32<.01 (n16 floor2^-16 also<.01). Failure CAPABILITY STOP.',
        fresh_if_prior_pass='Select up to3 realizable laws in lexicographic order of initial burst mean, then highest late agreement, then lower secondary rate/length.16 fresh packets per law,8EN8FI, paired unchanged TB3-S0.252 feasibility:S2 central95 contains66,E8 contains.227,medianE8<=.30,b>=110.904,zero doubles. Report all bins,C6,six floors,repeat map,X2. If feasible select first lexicographic law for32-pair binding pilot:E8 one-sided exact sign p<.01,S2 containment66,six floors each>=ceil(.1n),b>=110.904,zero doubles. Else NONE.',
        scope='Synthetic only, published Eye reference scalars only; no actual Eye run, no recovery credit, no step256 reads; one serial worker. Group dependence prevents treating opportunities as independent replicates.')
    save('INPUTS.json',dict(status='PASS',files=pins))
    save('PROTOCOL.json',protocol)
    (OUT/'PROTOCOL.sha256').write_text(sha((OUT/'PROTOCOL.json').read_bytes())+'\n')
    clock('Stage1 authenticated inputs and protocol frozen checkpoint')
if __name__=='__main__':main()
