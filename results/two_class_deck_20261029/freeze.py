from common import *
import re
def occupancy(c,m):
 # Uniform two-region mean-field, prior to conditioning fixed legal actions.
 r=(1-(1+41/42)*c)*(1-(1/41+1/42)*c)**m
 return 41/83+42/83*sum(r**t for t in range(115))/115
def main():
 clock('Stage1 before freeze; no TC plant generated');assert not (OUT/'PROTOCOL.json').exists()
 levels=[]
 for j,target in enumerate([.52,.56,.60],1):
  lo,hi=0.,.5
  for _ in range(80):
   mid=(lo+hi)/2
   if occupancy(mid,14)>target:lo=mid
   else:hi=mid
  c=round((lo+hi)/2,9);levels.append(dict(level=j,c=c,target=target,toy_m12=occupancy(c,12),toy_m14=occupancy(c,14),toy_m16=occupancy(c,16)))
 deps=[OUT/n for n in ['common.py','freeze.py','run.py','worker.cjs','independent.py','onset.py']]+[ROOT/'scripts/marathon8b_card_20261029.py',ROOT/'results/marathon8b_20261029/FINGERPRINT_CARD_V2.json',ROOT/'results/static_label_bias_20261029/PROTOCOL.json',ROOT/'results/finite_m_card_s2_20261029/PROTOCOL.json',L1/'scripts/b_decomposition_20261029.cjs']
 todo=[ROOT/'scripts'/x for x in ['s2_robust_null_20261029.cjs','mixing_dial_flatness_20261029.cjs','related_text_models_20261025.cjs','marathon8b_detector_20261029.cjs']];seen=set()
 while todo:
  p=todo.pop().resolve()
  if p in seen:continue
  seen.add(p);s=p.read_text()
  for rel in re.findall(r"require\(['\"](\./[^'\"]+)['\"]\)",s):
   q=(p.parent/rel).resolve()
   if q.suffix in ['.cjs','.js']:todo.append(q)
 deps+=list(seen)
 source=json.loads((ROOT/'results/finite_m_card_s2_20261029/PROTOCOL.json').read_text())['source']
 for book in source['books']:
  f=L1/book['path'];assert pin(f)['sha256']==book['sha256'];deps.append(f)
 p=dict(task='step109 two-class fixed-action deck; synthetic only',start_utc=START.isoformat(),frozen_utc=dt.datetime.now(dt.timezone.utc).isoformat(),cap_seconds=14400,namespace=109000000,owned=['results/two_class_deck_20261029/','notes/TWO_CLASS_DECK_20261029.md','notes/pending/step109_IDEAS_ROWS.md'],levels=levels,source=source,
 encoder=dict(N=83,favorites=41,other=42,read='Unchanged keyed injective read map from K.makeKey; all A readers lie in F region, plus uniformly selected nonread sites to size41. Read frequencies are thus fully covered, without language-dependent site choices.',deck='Independent keyed uniform partition41/42 of labels; F labels occupy all41 F sites, N labels occupy N sites, uniform within regions.',shuffle='Uniform independent within-region permutations, followed by41 disjoint F/N matched pairs, independently swapped with probability c. Expected fraction of F origins crossing =c; N origins =41c/42.',action='Each letter: m transpositions at key time; x uniform83, cross Bernoulli(c), y uniform other region if crossing, else uniform same region except x. T is the ordered product. U[p]=S[T[p]], so apply common S then swaps. Reject whole letter transcript if any reader r has U[r]=read[a]. Fixed accepted U reused for every occurrence.',guard='Same deterministic last-label guard as105, before emit; legal action rejection proves it always inactive. Assert guard fires0 on every encode/decode. Thus complete transition is fixed letter-only. No state-dependent action resampling.',control='Unchanged uniform m-deck factory K.makeKey m12/m16 (single83 common shuffle, uniformly chosen transposition partners, same legal rejection); initial labels are relabeled to F/N placement, which is statistically irrelevant without class-preserving actions.',rng='SHA256 compact JSON [109000000,key,m,level,trial], first32LE to existing Mulberry32. Baseline K factory uses fresh namespace109 trial. No state/time/message-index RNG.',conditioning='All stated crossing probabilities refer to proposal law; universal no-double conditioning changes accepted frequencies. Report realized crossing rates and observed favourite read/output mass.'),toy=dict(equation='q_t=41/83+(42/83)r^t; r=(1-(1+41/42)c)(1-(1/41+1/42)c)^m; mean t0..114. Set targets.52,.56,.60 using m14 midpoint, round c to9 decimals, same c for m12/m16.',limits='Mean-field independent-use calculation before legality rejection and fixed-letter reuse; does not predict exact empirical occupancy. No TC outcome or Eye geometry used.'),
 framing=dict(lengths=LENGTHS,open=OPEN,prefix=json.loads((ROOT/'results/static_label_bias_20261029/PROTOCOL.json').read_text())['prefix']),
 allocation=dict(pilot=109020000,screen=109100000,confirm=109200000,validation_selector=109290001,rule='Half EN half FI, all9 books; trials paired across cells within stage, disjoint stages; no source replacement.'),
 pilot=dict(n=64,cells='TC-m12-L3, TC-m16-L3 plus uniform control per m',gate='For at least one m: TC b and C6 each > matching control at asymptotic one-sided continuity/tie-corrected MW p<.01 AND every structure item >=7/64. Controls must have every item>=7/64 for at least one m, otherwise generator fault. If no TC passes STOP PILOT STOP; no screen/confirm.'),
 screen=dict(n=128,cells='Every level for m that passed pilot, max6',promote='corner>=6 OR triple>=4, AND every structure item>=13/128, zero doubles; max2 by descending triple then descending corner then lower level then lower m.'),
 confirm=dict(n=256,JOINT='All6 cardv2 scalars inside inclusive central95 nearest ranks7/250, every structure item>=26/256, zero doubles, and S2=66 inside central95.',lead='Some confirmed cell corner>=13 and triple>=5 and JOINT',weak='Some screened cell corner>=6 or triple>=4, no JOINT confirmation',none='Every screened cell corner<=5; if overlapping WEAK due triple use WEAK first; unpromoted corner>5 is WEAK.',strata='Report all scalars/structure/S2/C6/E8/corners for EN/FI separately and every leave-one-book-out, thresholds ceil(.1n), central95 ceil(.025n)/ceil(.975n); descriptive.'),
 statistics=dict(corner='b>=110.904 AND S2<=66',triple='corner AND C6>=32.5091324',published_only=dict(b=110.9041095890411,C6=32.5091324,S2=66,E8=.227),E8='Copied fresh step106 onset.recount: sum same-clock hits lags1..8 / S2 lags1..32, first mismatch itself excluded. Eye.227 rank descriptive, direction LATE; no raw Eye computation.',card='Unchanged marathon8b cardv2 detector, scalars, closure threshold69 and six structure thresholds; unknowns do not pass; triangle requires zero timed failures.'),
 validation='Every packet supplied-key roundtrip,1027 chars,0doubles,36prefix relations,guard0,universal key condition. Independent inverse/scatter decoder and all6 scalars+C6/S2/E8 >=32 packets, maxdifference1e-9. >=8packets: compose physical pull permutations on equal plaintext windows at distinct positions/states and require equality. Full structure counters unchanged; Stage0 descriptive.',
 resources='One Python controller plus one awaited single-thread Node child, all numerical pools1; no subagents, no busy waits; no outside-clone writes.',pins=[pin(f) for f in sorted(set(deps))])
 save('PROTOCOL.json',p);(OUT/'PROTOCOL.sha256').write_text(pin(OUT/'PROTOCOL.json')['sha256']+'\n');clock('Stage1 frozen protocol checkpoint')
if __name__=='__main__':main()
