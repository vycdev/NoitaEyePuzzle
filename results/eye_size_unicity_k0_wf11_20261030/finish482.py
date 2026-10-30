"""Post-seal audit, descriptive aggregation and report. No new plants."""
import collections, datetime as dt, itertools, json, math, os, random, re, statistics, sys, unicodedata
from pathlib import Path
import study482 as s
import finalizer_audit482 as decision
H=s.HERE; G=s.GEN; R=s.ROOT

def entropy_audit():
 rows=[]
 for name,p in s.SOURCES.items():
  pi=s.stationary(p)[0]
  for L in range(1,8):
   probs=[]
   for w in itertools.product(range(3),repeat=L):
    q=pi[w[0]]
    for a,b in zip(w,w[1:]):q*=p[a][b]
    if q:probs.append(q)
   total=sum(probs);ent=-sum(q*math.log2(q) for q in probs);expected=s.entropy(pi)+(L-1)*s.source_meta()[name]['h'];assert abs(total-1)<1e-11 and abs(ent-expected)<1e-10
   rows.append({'source':name,'L':L,'normalization_error':abs(total-1),'entropy_error':abs(ent-expected)})
 # Exact forbidden ternary branch and the separately declared exception law.
 for parent in range(3):assert sum(math.prod(s.SOURCES['NR'][parent][x] for x in v) for v in itertools.permutations(range(3)))==0
 s.dump(H/'SOURCE_AUDIT.json',{'finite_checks':rows,'NR_ternary_support':0,'fork_exception_normalizer':6/6,'note':'pure NR framing is impossible; fork-exception diagnostic is a different finite tree source'})

def load_counts(name):return {r['id']:r for n in (4,5) for r in map(json.loads,(G/f'{name}_N{n}.jsonl').read_text().splitlines())}

def ci_curve(rows,field='accepted',minimum=0):
 rng=random.Random(482000098);values=[]
 for _ in range(2000):
  chosen=rng.choices(rows,k=8);curves=[s.exact_pair_counter({'accepted':r[field],'planted_typical':r['planted_typical']}) for r in chosen]
  v=next((l for l in range(minimum,len(curves[0])) if statistics.median(x[l] for x in curves)==0),math.inf);values.append(v)
 values.sort();return [None if math.isinf(values[i]) else values[i] for i in (49,1950)]

def aggregate_pilot():
 jobs=s.load(G/'jobs.json');primary=load_counts('counts');physical=load_counts('physical');cells=[]
 assert set(primary)==set(physical)
 for name,r in primary.items():
  for k in ['accepted','half_accepted','planted_typical']:assert r[k]==physical[name][k],(name,k)
 s.dump(H/'PHYSICAL_AUDIT.json',{'PASS':True,'plants':len(jobs),'exact_prefix_comparisons':sum(len(r['accepted'])*3 for r in primary.values()),'same_solution_counts_all_lengths':True,'independent_route':'fixed-key inverse card locations; normalized delta table never read','code_sha256':s.sha(H/'physical_audit482.cpp'),'post_freeze_supplement':True})
 for n in (4,5):
  for source in s.SOURCES:
   for framed in (False,True):
    js=[j for j in jobs if (j['N'],j['source'],j['framed'],j['half'])==(n,source,framed,False)];rr=[primary[j['id']] for j in js];a=s.aggregate(rr);E=js[0]['edges'];K=js[0]['K_eff'];Hsource=js[0]['entropy'];res=[]
    for L in range(10,len(E)):
     pred=math.log2(K)-E[L]*math.log2(3)+Hsource[L];med=a['median_spur'][L]
     res.append({'L':L,'edges':E[L],'pred_log2_expected_spur':pred,'median_spur':med,'residual_bits':math.log2(med)-pred if med>0 else None})
    cell={'N':n,'source':source,'framed':framed,'fork_exception':framed and source=='NR','n':8,'K_eff':K,'median_spur':a['median_spur'],'mean_spur':[statistics.mean(s.exact_pair_counter(r)[L] for r in rr) for L in range(len(E))],'planted_typical_n':[sum(r['planted_typical'][L] for r in rr) for L in range(len(E))],'median_unrestricted_spur':[statistics.median(physical[j['id']]['unrestricted'][L]-1 for j in js) for L in range(len(E))],'unique_edges':E,'source_entropy':Hsource,'Lstar_first_observed':a['Lstar'],'Lstar_first_ge10':next((L for L in range(10,len(E)) if a['median_spur'][L]==0),None),'Lstar_bootstrap_95':ci_curve(rr),'Lstar_ge10_bootstrap_95':ci_curve(rr,minimum=10),'last_median_spur':a['median_spur'][-1],'validation_rows':res,'max_absolute_positive_residual_bits':max(abs(x['residual_bits']) for x in res if x['residual_bits'] is not None)}
    if a['Lstar'] is not None:cell['median_spur_after_first_zero_max']=max(a['median_spur'][a['Lstar']+1:],default=0)
    cells.append(cell)
 onebit=[]
 for n in (4,5):
  js=[j for j in jobs if j['N']==n and j['half']];rr=[primary[j['id']] for j in js];vals=[]
  for field in ('accepted','half_accepted'):
   aa=s.aggregate([{'accepted':r[field],'planted_typical':r['planted_typical']} for r in rr]);vals.append({'support':'full' if field=='accepted' else 'half','K_eff':js[0]['K_eff']//(1 if field=='accepted' else 2),'Lstar':aa['Lstar'],'CI':ci_curve(rr,field),'last_median_spur':aa['median_spur'][-1]})
  finite=all(v['Lstar'] is not None and all(x is not None for x in v['CI']) for v in vals)
  detectable=bool(finite and abs(vals[0]['Lstar']-vals[1]['Lstar'])>=1 and (vals[0]['CI'][1]<vals[1]['CI'][0] or vals[1]['CI'][1]<vals[0]['CI'][0]))
  onebit.append({'N':n,'bits_difference':1,'curves':vals,'detectable_Lstar_shift':detectable})
 s.dump(H/'PILOT_CURVES.json',{'cells':cells,'onebit':onebit,'full_comparison_power':False,'secondary_onebit_power':any(x['detectable_Lstar_shift'] for x in onebit),'validation_full':False,'validation_N5_single_stream':all(c['max_absolute_positive_residual_bits']<=2 for c in cells if c['N']==5 and not c['framed']),'precedence':'Full required domain fails before pilot/model verdicts; independent K0 diagnostics do not repair WF11 geometry or pure-NR framed support.'})
 return cells,onebit

def growth():
 import numpy as np
 rows=s.load(H/'KEY_COUNTS.json');lookup={(x['N'],x['A']):math.log2(x['K_eff']) for x in rows};train=[(3,2),(4,2),(4,3)];hold=[(5,2),(5,3)];forms=[lambda n,a:[1,n,a],lambda n,a:[1,math.lgamma(n+1)/math.log(2),a*math.lgamma(n+1)/math.log(2)]];out=[]
 for name,f in zip(s.load(H/'FREEZE.json')['growth_forms'],forms):
  X=np.array([f(n,a) for n,a in train]);y=np.array([lookup[n,a] for n,a in train]);coef=np.linalg.solve(X,y);pred=[{'N':n,'A':a,'pred_bits':float(np.dot(coef,f(n,a))),'actual_bits':lookup[n,a]} for n,a in hold]
  for x in pred:x['error_bits']=x['pred_bits']-x['actual_bits']
  out.append({'form':name,'coefficients':coef.tolist(),'training_cells':train,'heldout':pred,'uncertainty_bits':max(abs(x['error_bits']) for x in pred),'N83_evaluated':False})
 s.dump(H/'GROWTH_FITS.json',{'K0':out,'WF11':{'fit':None,'reason':'required N4/N5 empty; every legal A3 small-N cell has one key, while N83 introduces 6806 affine decks and new geometry'},'extrapolation_permitted':False});return out

def books_order2():
 import numpy as np
 base=Path('/Users/vycdev/code/NoitaEyePuzzle/data')
 specs=[('EN',5186,base/'reference_texts/kalevala_english_pg5186.txt','e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017'),('FI',7000,base/'reference_texts/kalevala_finnish_pg7000.txt','23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631'),('FI',45046,base/'raw/gutenberg_45046_finnish.txt','b386d3d4aefce523a7e35f6401dce9441b0c4825234516b0d1bbeb3b2ab6bab2')]
 out=[]
 for lang in ('EN','FI'):
  alpha='ABCDEFGHIJKLMNOPQRSTUVWXYZ'+('ÄÖÅ' if lang=='FI' else '');mapping={c:i for i,c in enumerate(alpha)};A=len(alpha);unigram=np.zeros(A,dtype=np.int64);bigram=np.zeros(A*A,dtype=np.int64);held=[];pins=[]
  for ll,bid,path,expected in specs:
   if ll!=lang:continue
   assert s.sha(path)==expected;raw=unicodedata.normalize('NFC',path.read_text(encoding='utf-8-sig')).upper();start=re.search(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG[^\n]*\n',raw);raw=raw[start.end():] if start else raw;end=re.search(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG',raw);raw=raw[:end.start()] if end else raw
   seq=np.fromiter((mapping[c] for c in raw if c in mapping),dtype=np.int64);cut=int(.6*len(seq));end=int(.75*len(seq));train=seq[:cut];test=seq[cut:end];unigram+=np.bincount(train,minlength=A);bigram+=np.bincount(A*train[:-1]+train[1:],minlength=A*A);held.append(test);pins.append({'book':bid,'path':str(path),'sha256':expected,'normalized_letters':len(seq),'training_end':cut,'heldout_end':end})
  uc=(unigram+.5)/(unigram.sum()+.5*A);bc=bigram.reshape(A,A)+.5;bc/=bc.sum(axis=1,keepdims=True);loss=0.;total=0;per=[]
  for seq in held:
   costs=-np.log2(bc[seq[:-1],seq[1:]]);bits=-math.log2(uc[seq[0]])+float(costs.sum());loss+=bits;total+=len(seq);per.append(bits/len(seq))
  out.append({'language':lang,'A':A,'order2_cross_entropy_bits_per_letter':loss/total,'D_source_alphabet':math.log2(A)-loss/total,'heldout_letters':total,'per_book_cross_entropies':per,'pins':pins,'normalization':'NFC uppercase; Gutenberg headers removed; retain only A-Z (EN) or A-Z ÄÖÅ (FI), no spaces','fit':'pooled 60% training, following15% heldout per book; add-half bigram prior; order2 means one predecessor','limits':'three pinned436 books available under authorized data root; cross-entropy estimate, not a proven entropy rate or population interval'})
 s.dump(H/'FULL_ALPHABET_ORDER2.json',out);return out

def edge_count_original():
 fr=s.load(s.FRAME);total=sum(fr['published_lengths']);dup=0
 for f in fr['forks']:
  members=sum(f['groups'],[]);parent_depth=max([g['published_depth'] for g in fr['forks'] if g['published_depth']<f['published_depth'] and set(members)<set(sum(g['groups'],[]))]+[0]);dup+=(len(members)-1)*(f['published_depth']-parent_depth)
 assert total==1027 and dup==109
 return total-dup

def capacity(books):
 hproxy=1.1279573683108186;fixed=math.lgamma(84)/math.log(2);unique=edge_count_original();rows=[]
 for A,lang in [(26,'EN'),(29,'FI')]:
  book=next(x for x in books if x['language']==lang)
  for label,h in [('436_three_class_order5_proxy',hproxy),('436_three_class_order2_proxy',1.2745676460111732),('actual_full_alphabet_order2',book['order2_cross_entropy_bits_per_letter'])]:
   for E in (867,918,1027):
    for basis,q in [('source_alphabet',math.log2(A)),('no_double_83_face_ciphertext',math.log2(82))]:
     B=E*(q-h);rows.append({'A':A,'language':lang,'entropy_basis':label,'h':h,'edges':E,'constraint_basis':basis,'D':q-h,'total_key_bits_capacity':B,'max_bits_per_letter_no_overhead':B/A,'max_update_bits_per_letter_after_83_factorial':(B-fixed)/A,'fixed_label_bits':fixed,'claim':'conditional random-cipher capacity arithmetic only; not a sufficient condition for unique decipherment'})
 s.dump(H/'CAPACITY.json',{'original_unique_edges':unique,'original_duplicated_opening_edges':109,'protected_characters_in_1027_minus_867':160,'protected_unique_edges':51,'rows':rows,'WF11_N83_support_convention':'all legal selectors, not the finite32-bit seed image', 'WF11_exact_N83_key_bits':{str(a):math.log2(6806)+a-3 for a in (26,29)},'WF11_exact_count_proof':'beta is reset emission of0; reset1 emission determines alpha since83 is prime and read1=2; for each a the outputs of a followed by83 anchor0 inputs expose D U_a on every site, distinguishing generator/inverse. Therefore distinct tuples are distinct named maps. This is a direct engine theorem, not a small-N extrapolation.'});return rows

def main():
 s.verify();decision.audit();s.clock('before post-seal independent audit and aggregation');entropy_audit();cells,onebit=aggregate_pilot();fits=growth();books=books_order2();cap=capacity(books);s.clock('Stage2 checkpoint: physical replay, growth holdout, source audits and capacities complete')
 wf=s.load(H/'WF_DOMAIN_CONTROL.json');control=all(r['legal'] for r in wf['rows'] if r['N'] in (4,5));v=decision.finalizer(control,False,False,[(0,0),(0,0)]);assert v=='FAILED_CONTROL'
 verdict={'verdict':v,'enumerator_controls':'PASS; both physical routes agree','required_domain_control':'FAIL: unchanged WF11 N4/A3 and N5/A3 have empty legal support','pilot_power':False,'model_validation':False,'stage3_run':False,'N83_L_uni':{'K0':None,'WF11':None},'L_uni_intervals':None,'precise_blocker':'The required unchanged WF11 engine cannot generate legal plants at either mandatory N. A source with zero probability for adjacent equal letters also has zero support on the A3 ternary framing. Replacing readers, affine-label prior or no-repeat fork law would change the frozen models. Independent K0 curves and explicitly labelled fork-exception diagnostics were still completed.','extra_diagnostics':'K0-only power fails; heldout random-cipher prediction fails independently; no extrapolation is authorized','readable_text_appeared':False,'Eye_symbols_read':False,'owner_gate_credit':0}
 s.dump(H/'VERDICT.json',verdict)
 table=[]
 for c in cells:
  source=c['source']+(' fork exception' if c['fork_exception'] else '');kind='tree' if c['framed'] else 'stream';sm=s.source_meta()[c['source']];pred=math.log2(c['K_eff'])/sm['D_A'];table.append(f"|{c['N']}|{source}|{kind}|{pred:.3f}|{c['Lstar_first_observed'] if c['Lstar_first_observed'] is not None else 'not reached'}|{c['Lstar_first_ge10'] if c['Lstar_first_ge10'] is not None else 'not reached'}|{c['last_median_spur']:g}|{c['Lstar_bootstrap_95']}|")
 keyrows='\n'.join(f"|{x['N']}|{x['A']}|{x['coordinate_keys']:,}|{x['K_eff']:,}|{math.log2(x['K_eff']):.6f}|{x['physical_sample']} / {x['physical_distinct_maps']}|" for x in s.load(H/'KEY_COUNTS.json'))
 caprows=[]
 for x in cap:
  if x['entropy_basis']=='436_three_class_order5_proxy' and x['constraint_basis']=='no_double_83_face_ciphertext':caprows.append(f"|{x['language']} ({x['A']})|{x['edges']}|{x['total_key_bits_capacity']:.2f}|{x['max_bits_per_letter_no_overhead']:.2f}|{x['max_update_bits_per_letter_after_83_factorial']:.2f}|")
 actualrows=[]
 for b in books:
  vals=[x for x in cap if x['A']==b['A'] and x['entropy_basis']=='actual_full_alphabet_order2' and x['constraint_basis']=='no_double_83_face_ciphertext'];actualrows.append(f"|{b['language']}|{b['order2_cross_entropy_bits_per_letter']:.6f}|"+'|'.join(f"{x['max_update_bits_per_letter_after_83_factorial']:.2f}" for x in vals)+'|')
 # The report is generated entirely from receipts and explicit theory.
 report=f'''# Eye-size key ambiguity: K0 versus pinned WF11 — step482, lane2

**Verdict: {v}. No readable text appeared or was sought.** The required WF11 N4/A3 and N5/A3 domains are empty under the unchanged frozen engine. This is a genuine incompatibility between the requested sizes and the imported law, not an implementation timeout. We completed the independent K0 science: five exact key-space counts, 80 exhaustive planted ambiguity curves, a second full physical count of every curve, held-out growth fits, and conditional key-bit budgets. Neither a K0/WF11 unicity comparison nor an Eye-length family classification is established. **N83 L_uni and its intervals are unestimated for both families; Stage3 was not run.**

Start **{s.START.isoformat()}**, four-hour awake cap, one serial worker. UTC elapsed is conservatively charged as awake on the owner-described nonsleeping Mac. Stage checkpoints are in [CLOCK.jsonl](../results/eye_size_unicity_k0_wf11_20261030/CLOCK.jsonl). No other process, system setting, Eye symbols or hashes were accessed. All new files are owned; shared ledgers/maps were left to lane1.

## Quantities and frozen design

`K_eff(N,A)` counts distinct named input-to-named-face maps on **all finite words**, after the step388 physical site-coordinate gauge. Factorized recipes, duplicate complete-action tuples and duplicate maps are different objects. Named input permutations and output-face labels are not silently quotiented away. `Spur(C)` is the number of legal `(map class, plaintext)` pairs producing C, excluding the planted pair. `Spur_S(C)` restricts alternatives to the frozen source threshold. Fixed-key deterministic decoding gives at most one candidate plaintext per key class, making complete key enumeration an exact pair count.

The requested random-cipher prediction is `log2 E[Spur_S] ≈ log2 K_eff − L D_S`, with `D_S = log2(A) − h_S`, hence `L_uni ≈ log2 K_eff / D_S`. On a tree, shared reset-prefix edges contribute once: `log2 E[Spur_S] ≈ log2 K_eff − [E log2(A) − H_S(tree)]`; asymptotically use E in place of duplicated body length. This is an expectation heuristic, not a theorem about the median, monotonic uniqueness or a particular key family. The requested validation compares that heuristic with the median empirically. Because ciphertext is an N-face no-double stream, the support-aware alternative uses `log2(N−1)−h_S`; it agrees with the source-alphabet denominator only when `N−1=A`. These two denominators must not be conflated.

[FREEZE.json](../results/eye_size_unicity_k0_wf11_20261030/FREEZE.json) was written before any new plant or key count. It pins source matrices, exact stationary distributions, threshold, seeds, framing, both growth forms, all code and input bytes, sample sizes, gates, and unreachable-domain disclosures. Before counts, K0 predictions used the complete-action gauge-count upper bound, which happens to equal the eventual A3 K_eff at N4/N5. HR has stationary probabilities **76/179, 53/179, 50/179**, entropy rate **{s.source_meta()['HR']['h']:.9f} bits/character** and D={s.source_meta()['HR']['D_A']:.9f}; NR has uniform off-diagonal transitions, exact rate **1 bit/character**, D={s.source_meta()['NR']['D_A']:.9f}. Source probability is tested against `2^[-H_exact(prefix)−0.15 E]`; the true pair is subtracted only if it passes the same threshold. All sequences use anonymous symbols 0,1,2, never natural-language plaintext.

The actual counter adapter → aggregator → finalizer → numerical report route was rehearsed with serialized synthetic totals for every verdict, both instability criteria, and kill-branch precedence. A positive 8-row, 2-character, nonoverlapping-CI power fixture passes. These are arithmetic branch tests, not plants or population power evidence. A post-freeze boundary audit found that the original ABOVE consumer used1027 after its instability test used867; an interval wholly between867 and1027 could therefore land in the wrong category. The corrected consumer uses867, and every branch was replayed with that boundary included. Original freeze/code and all scientific outputs are preserved, and FAILED_CONTROL and the pilot/model stops are unchanged. Detailed curve aggregation and report layout were implemented after the pilot seal under the frozen definitions; this is not a claim of a fully preimplemented passing extrapolation gate. Finite source probabilities and entropies independently normalize through all 3^7 words; [SOURCE_AUDIT.json](../results/eye_size_unicity_k0_wf11_20261030/SOURCE_AUDIT.json) records numerical errors.

## Unchanged engines and the size/source obstructions

K0 uses the pinned step388/402 legal complete-action support: distinct ordered readers, `D <- D U_a`, and `U_a(r_b) != r_a` for all a,b, with all action parities equal. At N≤5 the TC4/TC8 radius covers all required even relative permutations, so this support is exact, rather than a sampler estimate. Current-deck normalization builds the closed union-of-keys transducer `r' = U_a r`, `U_b' = U_a U_b U_a^-1`. Input-labelled partition refinement counts encryption maps; ciphertext-language equivalence is never substituted.

The original WF11 `keys437.cjs` and dependency closure were imported unchanged. At N4/A3, readers **[0,2,4]** include an out-of-range site. The original constructor does not reject this range defect, but explicit range validation does. At N5/A3 its identity anchor has `U_0(4)=0=r_0`, and the original constructor throws **universal no-double**. Both legal supports therefore have **K_eff=0**, meaning an empty family, not a zero-bit usable key. The independently constructed small geometry agrees wherever the original returns; it independently identifies the N5 violation. N6 through N12 are legal and have **one map each** at A3, because all three choices are fixed anchors and alpha/beta are hardcoded to 1/0 for N≠83. Known-key physical decode and no-double checks pass **13,440 characters** over those seven legal sizes.

For every legal WF11 key, its three distinct readers give an injective letter-to-face map in every permutation deck. Hence it is deterministically decodable exactly as K0: find the one read site carrying the face, or reject, then apply that input's fixed update. An arbitrary letter-dependent guard would need another proof; none is imported here. The invalid N4/N5 parameterizations do not become valid by appealing to this conditional theorem.

The A3 tree itself remains the valid 402 topology: **261 body characters /231 unique edges**, five forks of arity 2,3,2,3,3, and **7,776** legal fork assignments. However, a strictly no-adjacent-repeat **plaintext** source has only two choices after any previous letter, so a ternary fork has exactly zero probability. That source is negative-only on this topology. The separately marked diagnostic replaces every fork by a uniform injective assignment; ordinary edges retain the Markov law, and exact branch entropy is added once. It preserves the tree and asymptotic rate, but **is not** the unmodified NR framed source and earns no full validation credit. Framed HR uses the same explicitly frozen fork-assignment construction. No positive quota was imposed on A2 or another empty support; neither readers nor the engine were repaired behind the result.

## Exact key-space growth

|N|A|Coordinate representatives|K_eff|Bits|Physical sample /distinct maps|
|---:|---:|---:|---:|---:|---:|
{keyrows}

The entire physical census independently agrees at N3/A2, N4/A2 and N4/A3. At N5, independently minimized fixed-key deck machines agree on the exact partition of subsamples, including duplicate map classes in A2. Those machines use fixed physical decks and canonically serialized minimal rooted transducers, rather than conjugated states or hash-only equality. The old **51,600** N5/A2 result is independently reproduced. Full key and class tables are ignored generated artifacts with hashes.

N6/A3 would require **1,399,680,000** coordinate states. Twice-linear runtime from N5 forecasts {s.load(H/'N6_FORECAST.json')['twice_linear_seconds']:.1f}s, but the binary keys/colors/transitions alone need **33.59 GB**, before refinement and indexes, exceeding the frozen 2 GB working allowance. This optional cell was skipped; no count or runtime is imputed.

Both predeclared growth forms were trained on N3/A2,N4/A2,N4/A3 and held out both N5 cells. Maximum absolute held-out errors are **{fits[0]['uncertainty_bits']:.6f}** and **{fits[1]['uncertainty_bits']:.6f} bits**, respectively. Coefficients and individual residuals are in [GROWTH_FITS.json](../results/eye_size_unicity_k0_wf11_20261030/GROWTH_FITS.json). They are diagnostics, not N83 forecasts. Tiny-N TC4/TC8 covers complete parity classes; at N83 bounded transposition support no longer does. WF11 additionally changes its affine-deck prior and geometry at N83. Thus extrapolating either tiny model without the requested validation would be unjustified.

A useful independent theorem is available for **the declared legal N83 WF11 selector family**: its exact named-map count is `6806 × 2^(A−3)`, namely **35.733591 bits at A26 /38.733591 bits at A29** (the exact machine values are in CAPACITY.json). This is a direct parameter-identifiability proof, not a fitted extrapolation: reset input0 determines beta, reset input1 determines alpha modulo83, and input a followed by 83 anchor0 inputs exposes every entry of its complete action. Distinct generator/inverse choices therefore define distinct maps. This counts all legal alpha/beta/choice tuples as the family, just as the K0 census counts legal actions; it does not enumerate the image of the sampler’s finite32-bit PRNG seeds. An unrestricted 83! labelling overhead is not part of this WF11 prior. This theorem alone does not imply unique plaintext under a source or award a recovery gate.

## Eight-plant pilot curves and the failed scaling test

![Exact ambiguity curves](../results/eye_size_unicity_k0_wf11_20261030/PILOT_CURVES.svg)

There are **64 primary K0 plants** (8 per source ×N×framing) and **16 additional paired one-bit-support plants**. Every complete map class is counted at every prefix. Both routes agree exactly on **{s.load(H/'PHYSICAL_AUDIT.json')['exact_prefix_comparisons']:,}** serialized count/true-membership prefix cells across all80 plants. The physical route additionally counts unrestricted alternatives and never reads the normalized delta table. The original engine bytes, scalar frame receipt and all source/code pins still match.

|N|Source|Framing|Random-cipher L_uni point prediction, stream units|First zero median, all measured prefixes|First zero at L≥10|Final median Spur_S|Bootstrap95 first-zero interval|
|---:|---|---|---:|---:|---:|---:|---|
{chr(10).join(table)}

A tree's prediction column is the **pre-count stream point prediction**, not a claim that tree depth equals edge count; every tree residual instead uses its actual E and exact finite entropy. Tree endpoints are depth34 /231 edges; streams end at60. `None` in an interval means the corresponding quantile is right-censored beyond the measured range. Full medians, means, typical-membership counts and unrestricted counts are in [PILOT_CURVES.json](../results/eye_size_unicity_k0_wf11_20261030/PILOT_CURVES.json).

The first-zero metric exposes a finite typical-set problem: HR first hits median zero at **8 (N4)** and **7 (N5)**, then rises again to **4** and **57.5** by60. At early zero crossings most planted texts themselves fail the threshold. Restricting the search to the requested10–60 range gives first zero **23** at N4 and none at N5. These transient zeros do not establish a uniquely deciphered planted key. Unrestricted N4/A3 ambiguity is exactly **971** at every positive length: the first face leaves972 of1296 maps, and the read bank thereafter has N−1 sites. Its universal no-double law makes it precisely the complement of the last output face, so every remaining map decodes every no-double continuation.

NR supplies a stronger obstruction: its law and threshold are invariant under all six input renamings, while these are distinct named key classes. Every accepted plant therefore has **at least five** spurious named key/plaintext pairs at every length. This floor is certified by symmetry, rather than inferred from the plateau. Its stream medians at60 are **23 (N4)** and **5 (N5)**; both L* values remain censored. Consequently the random-cipher finite points **17.679** and **35.323** cannot identify the named key in this source. Ciphertext-equivalent plaintexts and key ambiguity need not prevent the owner's 98%-plus-equivalence recovery criterion; this experiment does not change that gate.

At held-out N5, the requested 2-bit validation fails: maximum positive-median residual is **{next(c for c in cells if c['N']==5 and c['source']=='HR' and not c['framed'])['max_absolute_positive_residual_bits']:.3f} bits for HR**, **{next(c for c in cells if c['N']==5 and c['source']=='NR' and not c['framed'])['max_absolute_positive_residual_bits']:.3f} for NR**, with separately reported tree residuals. The extra one-bit support experiments do not produce a qualifying finite, nonoverlapping L* shift. Thus the independent K0-only pilot would stop for power and rejects the proposed scaling on its diagnostics even without the earlier WF11 domain failure. Shared-edge accounting alone does not fix named-key source symmetries, typical-set nonmonotonicity, source correlations or the unequal ciphertext/plaintext alphabets. There is no deterministic-decoding defect in either legal engine.

## Scoreboard deliverable: conditional bits per letter

The published original lengths sum to **1,027**, but their opening tree contains **918 unique edges**. Counting every shared opening once removes109 duplicated edges. The supplied867 unprotected characters exclude160 per-body protected characters, corresponding to51 unique protected edges. The three budgets below therefore mean:867 with no opening credit;918 with opening credit once;1027 with repeated opening credit, which overstates independent constraints.

For any assumed entropy h and ciphertext-information rate q, the random-cipher budget is **B≈E(q−h)** total effective key bits. A model with fixed labelling cost B0 and A independently charged letter updates can spend at most **(B−B0)/A** bits per letter in this approximation. Setting B0=log2(83!)={math.lgamma(84)/math.log(2):.6f} gives the K0-style scoreboard comparison; B0=0 gives the ceiling before allocating label bits. These are arithmetic capacities under stated assumptions, **not sufficient conditions for determinability**, and they carry no validated family-specific confidence interval.

Using exactly the task’s source-alphabet convention `D=log2(A)−1.127957`, and reserving83! label bits, the conditional update caps are **103.21 EN /97.24 FI bits per letter at867**, and **125.19 EN /117.82 FI at1027**. These are the requested proxy scoreboard values. With the actual full-alphabet order2 estimates, that same source-alphabet convention instead gives **23.22 EN /27.73 FI at867**, and **30.45 EN /35.48 FI at1027**.

For comparison, the requested h=1.127957 proxy and the no-double83-face ciphertext ceiling q=log2(82) give:

|Alphabet|E|Total key-bit capacity|Bits/letter, no label overhead|Update bits/letter after83! labels|
|---|---:|---:|---:|---:|
{chr(10).join(caprows)}

**Entropy provenance correction:** the 436 order5 value is a pooled **three-class vowel/consonant/space cross-entropy**, not a measured26- or29-letter language entropy. Its order2 value1.274567646 has the same limitation. Transplanting either into full-alphabet formulas is a requested conditional proxy, not empirical natural-language redundancy. Likewise the source-alphabet choice q=log2(A) gives smaller budgets than the actual no-double83-face ciphertext ceiling. CAPACITY.json supplies both choices, all E values, both436 proxies and the full-alphabet order2 baseline.

As a conservative descriptive language baseline, we read only three exactly pinned436 books under lane1's **data** root, in read-only mode: English5186 and Finnish7000/45046. Pooled add-half bigram models used each book's first60% for training and next15% held out, preserving only26 English or29 Finnish letters. Their actual full-alphabet cross-entropies and corresponding ciphertext-aware update budgets are:

|Language|Held-out order2 bits/letter|Max update bits/letter E867|E918|E1027|
|---|---:|---:|---:|---:|
{chr(10).join(actualrows)}

These are cross-entropy estimates from a small pinned source prior, without population intervals. They are materially different from the three-class number. No book data, plaintext corpora or bulky tables are committed. No invalid random-cipher model was extrapolated to yield K0 or WF11 L_uni against867/1027; both intervals remain **unestimated**.

## Scope, reproduction and handoff

[REPRODUCE.md](../results/eye_size_unicity_k0_wf11_20261030/REPRODUCE.md) records exact commands, dependencies, seeds and post-freeze supplemental verification. [GENERATED_MANIFEST.json](../results/eye_size_unicity_k0_wf11_20261030/GENERATED_MANIFEST.json) records only owned generated files. The freeze and original80 outputs are preserved. The domain/source restrictions were disclosed before plants; fork-exception rows are always marked and no historical result is regraded. This run is complete through all independently executable science; the full required comparison and Stage3 are blocked by the unchanged WF11 law at the required sizes, followed independently by failed power/validation. No missing implementation, Windows artifact, external data or elapsed cap is presented as a blocker.

No Eye symbols, private fixture, historical Eye answer, forbidden live-step path, game/save/login, external research post/contact, global installation, global setting, power/event log or other process was accessed. One worker, no spawned agents, repository-local temp/cache/bulk, and no helper remains running. Matplotlib3.11.2 and its public wheel dependencies were installed only into the authorized owner venv for the exported SVG; pip/temp/font caches remain under this task’s generated directory. The own-process nice request was denied by the sandbox; computations remained serial at default priority. The 98%-plus-proven-equivalence owner gate is unchanged; this is no cipher SIGNAL, family exclusion or recovery-gate credit. Lane1's pending handoff is notes/pending/step482_IDEAS_ROWS.md.

NEXT: Define a parameter-consistent WF11 toy prior at legal sizes and measure source-asymmetric plaintext ambiguity separately from named-key uniqueness before attempting an Eye-length extrapolation.
'''
 # Fill exact NR prediction numerals from the frozen computations rather than hand arithmetic.
 report=report.replace('35.733591 bits at A26 /38.733591 bits at A29',f"{math.log2(6806)+23:.6f} bits at A26 /{math.log2(6806)+26:.6f} bits at A29")
 pred=s.load(H/'FREEZE.json')['predictions_before_counts'];nr=[x['L_uni_requested_D'] for x in pred if x['family']=='K0' and x['source']=='NR' and x['N'] in (4,5)];report=report.replace('17.679** and **35.323',f'{nr[0]:.3f}** and **{nr[1]:.3f}')
 (R/'notes/EYE_SIZE_UNICITY_K0_WF11_20261030.md').write_text(report)
 pending=f'''# Step482 lane2 handoff

Tier1 synthetic-only exact K0 counts are 1,296 at N4/A3 and 1,658,880 at N5/A3; all80 ambiguity curves agree with independent physical enumeration, but the required unchanged WF11 law has empty legal support at both sizes. NR ambiguity remains at median23/5 by60 and the scaling/power diagnostics fail, so no Eye-length unicity interval is issued; conditional scoreboarding capacities and corrected full-alphabet order2 entropy estimates are reported.

|Tier|Idea / test|Result|Scope / next|Report|
|---|---|---|---|---|
|1|482: K0/WF11 A3 framed unicity|FAILED_CONTROL required WF11 domain; independent K0 key census and80 ambiguity curves complete|N4/N5 K_eff 1296/1658880; WF11 legal counts0/0, N6 A3 count1. NR L* censored at60; no valid N83 extrapolation.|[Report](../EYE_SIZE_UNICITY_K0_WF11_20261030.md)|
|1|482: scoreboard bit capacity and entropy provenance|Conditional arithmetic only;436 h=1.128 is3-class cross-entropy|Use E867/918/1027, correct ciphertext denominator, label overhead and actual full-alphabet bigram baseline separately; no family exclusion or owner-gate credit.|[Report](../EYE_SIZE_UNICITY_K0_WF11_20261030.md)|

NEXT: Define a parameter-consistent WF11 toy prior at legal sizes and measure source-asymmetric plaintext ambiguity separately from named-key uniqueness before attempting an Eye-length extrapolation.
'''
 (R/'notes/pending/step482_IDEAS_ROWS.md').write_text(pending)
 print(json.dumps({'verdict':v,'plants':len(s.load(G/'jobs.json')),'order2':books,'growth':fits},indent=2))

if __name__=='__main__':main()
