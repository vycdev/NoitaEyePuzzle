"""Frozen finalizer: precheck stop, generator stop, power stop, margin/scaling."""
from common223 import *
from analysis223 import decision,bits,median,line_fit

def summarize(precheck,generator=None,power=None,margin=None,scaling=None):
    if not precheck.get('passed'):status='PRECHECK_STOP'
    elif generator is None:status='NOT_RUN'
    elif not generator['passed']:status='GENERATOR_PILOT_STOP'
    elif power is None:status='NOT_RUN'
    elif not power['passed']:status='POWER_PILOT_STOP'
    elif margin is None:status='MARGIN_NOT_RUN'
    else:status='MARGIN_PASS' if margin['summaries']['4']['passed'] else 'MARGIN_FAIL'
    return dict(status=status,precheck_passed=precheck.get('passed',False),generator=generator,power=power,margin=margin,scaling=scaling,readable_decryption=False,Eye_access=False,recovery_gate_credit=False)

def report(summary):
    lines=['# Language prior versus complete-consistent wrong classes, step223','',f"Outcome: **{summary['status']}**. No readable decryption appeared. Natural source-book class strings are known synthetic inputs; no Eye body was read, hashed, scored or fitted.",'','The exact212 precheck '+('passed.' if summary['precheck_passed'] else 'failed; all later draws were stopped.')]
    g=summary['generator'];p=summary['power'];m=summary['margin']
    if g:
        lines+=['',f"Generator: simultaneous two- and three-factor complete-preserving random walk, with truth restarts. Productive plants: A4 {g['productive_plants']['4']}/4; A6 {g['productive_plants']['6']}/4. The binding minimum is3/4 at each A, each with at least16 distinct wrong classes generated and independently verified in240 seconds."]
        if 'cases' in g:
            lines+=['','| A | Case | Wrong classes | Proposals | Complete moves | Wrong moves | Seconds | Stop |','|---:|---:|---:|---:|---:|---:|---:|---|']
            for c in g['cases']:
                r=c['counters'];lines.append(f"|{c['a']}|{c['id']}|{c['wrong_classes']}|{r['proposals']}|{r['complete_moves']}|{r['complete_wrong_moves']}|{c['generator_seconds']:.3f}|{r['stop']}|")
    if p:
        lines+=['',f"Geometry power pilot: A4 **{p['scores']['4']['wins']}/64**, A6 {p['scores']['6']['wins']}/64. Binding A4 minimum52/64: {'PASS' if p['passed'] else 'FAIL'}. Tree-token rates and medians are in STAGE2_POWER.json."]
    else:lines+=['','Power pilot: **not run**, because the preceding binding gate did not pass (or has not completed).']
    if m:
        for a in ('4','6'):
            cs=[c for c in m['cases'] if str(c['a'])==a];d=m['summaries'][a]
            lines+=['',f"## A={a} margin suite",'',f"Strict first plants {d['strict_first_plants']}/8; median margin {d['median_plant_margin_nats']} nats; strict first nulls {d['strict_first_nulls']}/4. Uniform-rank probability of at least7 first places from the actual class counts: {d['uniform_rank_probability_at_least7']}.",'','| Case | Type | Wrong classes | Rank | Ties | Margin nats | Fraction beaten |','|---:|---|---:|---:|---:|---:|---:|']
            for c in cs:
                z=c['plus'];lines.append(f"|{c['id']}|{c['kind']}|{c['wrong_classes']}|{z['rank']}|{z['tied_wrong']}|{z['margin_nats']}|{z['fraction_wrong_beaten']}|")
        lines+=['','Measured signed LLR per differing token by Hamming bin is in STAGE4_BITS_SCALING.json. Positive values favor truth. Each complete ciphertext is verified independently; alternatives are sampled local classes, not an exhaustive posterior.']
    else:lines+=['','Eight-plant ranks, median plant margin, matched-null rank result, per-differing-token margin-suite bits, and scaling: **not run under the binding pilot stop rule**. There is no missing implementation or external data blocker.']
    if summary['scaling']:
        lines+=['','Length fits use two balanced A4 plants at0.5x,1x,2x total body length with the opening tree fixed. The signed linear slopes are descriptive. No98%-accuracy length is identifiable from local class-ranking margins; any such projection would be an extrapolation, not a recovery guarantee.']
    lines+=['','## Frozen settings and limits','','Baseline: exact complete-ciphertext consistency; every verified class scores0. Plus: fixed-discount0.75 order3 interpolated Kneser-Ney, with uniform global naming marginal over A! permutations. Each shared prefix transition is scored once; each child continues its own two-token history at the fork; histories reset at body starts. The trie likelihood is evaluated on the fixed tree; no additional label-distinctness rejection normalizer is introduced. The157 motif prior is absent.','','N11; two transpositions per letter; supplied S/readers; A4 primary,A6 secondary; namespace223000000. Nine natural heldout-book windows, lengths13,14,16,13,18,16,16,16,15; exact inherited synthetic opening tree. EN1342 and FI36190 heldout; the seven training books, training quotas and frequency-rank maps are inherited byte-exactly from212.','','The generator proposes exactly2or3 distinct factor-slot replacements, each pair changed, half each; after each proposal a1/8 root restart may be used. Complete legal endpoints alone are accepted. Earliest16 wrong classes for pilots and64 for margin/scaling, target or238 native seconds, one worker. There is no single-factor fallback, action-menu census, score-guided selection, yield resampling or post-pilot tuning. Hamming distance is minimized over global class namings. Bins1,2,4,8,16+ are reported with intermediate bins retained.','','Witness multiplicities are **certified lower bounds**, not full class masses. For each sampled class, up to64 distinct physical action keys are retained. Their exact factorization multiplicities (55 for identity,3 for a3-cycle,2 for disjoint swaps per action) are summed. All sampled representations share supplied S/readers and have legal two-transposition actions. Their log-count is descriptive only.','','Empty contests have no rank or first-place credit. Ties use tolerance1e-10 nats and are listed. Success requires7/8 strict first plants, positive median across all8 finite margins, and at most2/4 null strict firsts. The uniform-rank calculation is a conditional reference, not a calibrated test for this truth-start local sampler.','','## Reproduction, access and preservation','','Run commands in REPRODUCE.md; hashes in SEAL.json and GENERATED_MANIFEST.json; explicit inputs/owned paths in ACCESS_ALLOWLIST.json. All analysis, receipt, verifier and finalizer branches were rehearsed before the seal. One numerical worker/thread; helper process exited after every case. All temporary, cache and bulk writes are under this task\'s ignored generated directory; historical212 copies are preserved. Shared ledgers/maps/README/AGENTS and other pending files were untouched. Forbidden step197 and187 directories, scratch/private fixture, historical Eye answers, game/saves/logins, other processes, system settings, power and event logs were not accessed. No recovery-gate run, exclusion, new cipher SIGNAL or Tier2 promotion follows.']
    return '\n'.join(lines)+'\n'

def main():
    clock('before_finalizer');verify_seal()
    pre=load('STAGE0_PRECHECK.json');g=load('STAGE2_GENERATOR.json') if (ROOT/'STAGE2_GENERATOR.json').exists() else None;p=load('STAGE2_POWER.json') if (ROOT/'STAGE2_POWER.json').exists() else None;m=load('STAGE3_MARGIN.json') if (ROOT/'STAGE3_MARGIN.json').exists() else None;s=load('STAGE4_BITS_SCALING.json') if (ROOT/'STAGE4_BITS_SCALING.json').exists() else None
    summary=summarize(pre,g,p,m,s);save('SUMMARY.json',summary)
    text=report(summary);(REPO/'notes/LM_COMPLETE_ALTERNATIVES_V2_20261029.md').write_text(text)
    save('FINALIZER.json',dict(status=summary['status'],report_sha256=digest(REPO/'notes/LM_COMPLETE_ALTERNATIVES_V2_20261029.md'),checkpoint=clock('finalizer_checkpoint')))
    print(json.dumps(dict(status=summary['status'],report='notes/LM_COMPLETE_ALTERNATIVES_V2_20261029.md')))
if __name__=='__main__':main()
