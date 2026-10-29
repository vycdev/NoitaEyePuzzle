from common import *
from collections import Counter
import itertools

def main():
    clock('0 before source-prior gate freeze')
    src=read('SOURCE_PRIOR.json')['books']; targets=[.25,.375,.5,.625,.75,.875]
    weights=[.5/3 if b['language']=='en' else .5/6 for b in src]
    bucket=[[sum(b['counts'][a] for r,a in enumerate(b['rank']) if r%8==j)/b['n'] for j in range(8)] for b in src]
    masses={m:[sum(v[j] for j in range(8) if m>>j&1) for v in bucket] for m in range(1,255)}
    # Global, strictly nested residue sets. Minimize prespecified source-only
    # language-balanced squared mass error, with lexical mask tie breaking.
    def cost(m,t):return sum(w*(x-t)**2 for w,x in zip(weights,masses[m]))
    dp={m:(cost(m,targets[0]),(m,)) for m in masses}
    for t in targets[1:]:
        dd={}
        for m in masses:
            opts=[(v[0]+cost(m,t),v[1]+(m,)) for s,v in dp.items() if s!=m and s&m==s]
            if opts:dd[m]=min(opts)
        dp=dd
    loss,seq=min(dp.values()); arms=['R25','R375','R50','R625','R75','R875']
    residues={a:[j for j in range(8) if m>>j&1] for a,m in zip(arms,seq)}
    books=[]
    for b in src:
        gates={'CG8':[a for a in range(len(b['counts'])) if a%4==3]}
        for a in arms:gates[a]=sorted(v for r,v in enumerate(b['rank']) if r%8 in residues[a])
        for a,order in [('TOP50',b['rank']),('RARE50',list(reversed(b['rank'])))]:
            n=min(range(1,len(order)+1),key=lambda n:(abs(sum(b['counts'][v] for v in order[:n])/b['n']-.5),n))
            gates[a]=sorted(order[:n])
        gates['K0']=list(range(len(b['counts'])));gates['LF4']=gates['K0']
        freq=[c/b['n'] for c in b['counts']];c=sum(x*x for x in freq)
        pred={}
        for a,G in gates.items():
            h=sum(freq[j] for j in range(len(freq)) if j not in G)
            h2=sum(freq[j]**2 for j in range(len(freq)) if j not in G)
            q=(h*h-h2)/(1-c)
            pred[a]=dict(g_mass=1-h,letter_count=len(G),q_inactive_given_different=q,q13=q**13,four_fork_persistence=q**4)
        books.append(dict(path=b['path'],language=b['language'],gates=gates,predictions=pred))
    save('GATES.json',dict(frozen_before_packets=True,rank_modulus=8,residue_sets=residues,nested=True,source_only_objective=loss,targets=dict(zip(arms,targets)),source_weight='equal EN/FI, equal books within language',exact_CG8_replication_extra_arm=True,explanation='CG8 is alphabet-index gated, not frequency-rank gated; retain it exactly and add a distinct R25 arm to satisfy both requested definitions.',books=books))
    for a in arms+['CG8','TOP50','RARE50']:
        print(a,residues.get(a),round(sum(w*b['predictions'][a]['g_mass'] for w,b in zip(weights,books)),4),flush=True)
    proto=dict(step=328,namespace=[328000000,328999999],workers=1,threads=1,synthetic_only=True,arms=ARMS,
      gates='GATES.json, fixed full-book frequency rank with alphabet-index tie break. Nested rank-mod8 residue sets minimize source-only squared mass error. CG8 extra exact index3mod4 replication. TOP50/RARE50 nearest cumulative .5 mass.',
      theory=dict(toys=[[6,2],[7,3],[8,4],[9,4]],weights=[[6,4],[5,3,2],[4,3,2,1],[4,3,2,1]],covariance='317 exhaustive relative-face permutation checker, all length2 prefix pairs and fixed32 common continuation; all candidate arms zero mismatches before screen. Direct universal guard ejection certified. LF4 burn3.',probabilities='317 exact integer killed pair-state full49 mask and four-different+13-common run DP, extended to source weights. Independent inverse-location DP and short recursive enumeration. Separately enumerate q**13 using binomial multiplicities of unequal pair categories. These source persistence probabilities are sufficient events, not exact natural packet rates.'),
      screen=dict(n=16,en=8,fi=8,start=328000000,source='Unchanged317/295 natural A+BE3 TB3, source EDIT_NAMESPACE271000000, common source/base key for every arm',null='317 block_null.cjs, 2048 feasible transposition proposals, exact opening/fork/histogram/isomorph preservation and no doubles',selection=dict(six_floor_hits_at_least=[2,2,2,2,2,2],floor_order=['passages','extras','max_offsets','closures','noncommuting','triangle_agreements'],coverage_at_least=8,S2_median_at_most=132,run13_at_least=2,null_run13_at_most=1,doubles=0,choose='eligible candidate with greatest run13, then coverage, then lower S2, then ARMS order; at most one. LF4/K0 reference arms cannot be selected'),floor_interpretation='At least317 selection thresholds (each>=2/16), not its realized CG8 counts15/16/16/15/15/6. Realized counts also compared descriptively.'),
      pilot=dict(n=16,en=8,fi=8,start=328050000,rule='Selected arm/LF4/K0 plus nulls. Exact paired test projection at64: multinomial resampling of four observed paired binary outcomes, probability of one-sided exact paired p<.01/2 (conservative Holm over LF4/K0)>=.8 for LF4. Require positive arm-LF4 discordance. Exact distribution enumerated, no fitted threshold.'),
      main=dict(n=64,en=32,fi=32,start=328100000,primary='Any aligned13-run anywhere after first ciphertext divergence. One-sided exact paired binomial test vs LF4 and K0, Holm2, alpha .01.',secondary='six floor hits>=7/64; coverage>=8/10; S2median<=132; zero doubles; candidate run13>null run13. Report masks/E8/F_late.',success='SWEET_SPOT iff both Holm p<.01 and secondary thresholds kept; otherwise FRONTIER. Finalizer JSON round-trip rehearsal on serialized pilot required before main seal.'),
      verdicts=dict(FRONTIER='No arm meets screen or main, with quantified tradeoff and exact source-persistence theory checks. Conditional finite family result, not strict universal exclusion.',THEORY_FAIL='Exact covariance/formula/oracle checks disagree, or frozen directional scaling predictions fail strongly as specified in THEORY.md.',CAPPED='12600-second charged cap prevents required stage.'),
      theory_comparison='source-only q persists equal decks; no claim q alone determines S2 or F_late. Directional approximation should have negative rank correlation of actual gate mass with S2 across six ranked arms; a reversed correlation>=+.5 is THEORY_FAIL. F_late has a conditional source/mixture formula, no universal monotone prediction. Low-dose run rate expected higher, assessed descriptively because16 groups are noisy.',
      access='Task files only; no Eye data, private fixture, running steps291/309/316/322/326 or step327 paths; no shared ledger edits.')
    save('PROTOCOL.json',proto)
    save('BOOK_PINS.json',dict(books=[pin(ROOT/b['path']) for b in src]))
    save('THEORY_FREEZE.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),before_toys_and_packets=True,pins=[pin(OUT/f) for f in ['PROTOCOL.json','GATES.json','SOURCE_PRIOR.json','THEORY.md','encoders.cjs','toy.cjs','toy_inverse.cjs','theory_check.cjs','common.py']]+read('BOOK_PINS.json')['books']))
    clock('0 gate/theory freeze checkpoint')
if __name__=='__main__':main()
