from aseal882 import *
from tables882 import desc
from doors882 import *

def fmt(x,n=2):
 if x is None:return 'NA'
 if isinstance(x,bool):return str(x)
 if isinstance(x,int):return str(x)
 return f'{x:.{n}f}'
def seq(x,n=2):return '/'.join(fmt(q,n)for q in x)
def link(n):return f'[{n}](../results/alphabet_guard_doors_20261102/{n})'
def run():
 checkpoint('delivery_before');vA=read(D/'VERDICT_A.json');vB=read(D/'VERDICT_B.json');th=read(D/'THEORY.json');kr=read(D/'KERNEL_SELECTION.json');best=read(D/'KERNEL_BEST.json');fold=read(D/'FOLD_REPORT.json');power=read(D/'B_POWER.json');gr=read(D/'GUARD_RECHECK.json');tiny=read(D/'TINY_BOUND_EXHAUSTIVE.json');tg=read(D/'TINY_GUARD_BOUND_EXHAUSTIVE.json')
 stages=['mainA','delay0','pilot']+(['mainB']if vB.get('main_ran')else[]);full={};compactz={}
 for st in stages:
  rs=load(st);compactz[st]=read(D/(st.upper()+'_COMPACT.json'));groups={}
  for a in sorted(set(r['id']for r in rs)):
   for lang in ['all','en','fi']:
    vv=[r for r in rs if r['id']==a and(lang=='all'or r['language']==lang)];z=summary(vv);z['weighted_gap23']['outside_869_bound']=None if all(r['control']for r in vv)else any(r.get('route')!='W'or r.get('window',0)<=r.get('d',3)<3 for r in vv if not r['control']);z['weighted_gap23']['scope']='iid W reference only; not a hard restriction on correlated source packets or nulls'
    for ll in ['en','fi']:
     aa=(23 if ll=='en'else 22)if a.startswith(('ALPHA','NAT'))else(27 if ll=='en'else 30);z['weighted_gap23']['by_language'][ll]=desc([2*r['gaps'][0]+r['gaps'][1]for r in vv if r['language']==ll],1000*(4*aa-83)/aa**2)
    groups[a+'/'+lang]=z
  path=G/(st+'_full_tables882.json');write(path,groups);full[st]=dict(path=str(path.relative_to(ROOT)),sha256=sha(path),bytes=path.stat().st_size)
 write(D/'FULL_TABLES.json',full)
 costs={};grid=read(D/'KERNEL_GRID.json')
 for arm,AA in [('ALPHA',range(21,27)),('GUARD',[27,30])]:
  for A in AA:
   bits=math.log2(kr['arms'][arm]['grid_size'])if A in ([22,23]if arm=='ALPHA'else[27,30])else math.log2(len(grid[arm][str(A)]));cs=read(D/('KERNEL_CONFIRM_A'+str(A)+'.json'))
   for q in cs:q['price_bits']=q['action_bits']+bits if q['action_bits']is not None else None
   cheap=[q for q in cs if q['not_built']==0 and q['price_bits']is not None and q['price_bits']<=64]
   costs[str(A)]=dict(closest_under64=min(cheap,key=lambda q:q['loss'])if cheap else None,chosen=best[str(A)])
 write(D/'KERNEL_COST_FRONTIER.json',costs)
 natural=[q for p in sorted(D.glob('NATURAL_KERNEL[01].json'))for q in read(p)];natural.sort(key=lambda q:q['A']);mass=[]
 for q in natural:
  k=q['box_hits'];n=q['accepted_keys'];mass.append(dict(A=q['A'],arm=q['arm'],hits=k,n=n,mass=k/n,observed_bits=-math.log2(k/n)if k else None,upper95=q['exact95_upper'],cost_lower95=q['bits_lower'],not_built=q['not_built']))
 write(D/'MASS_SUMMARY.json',mass)
 bounds=[dict(A=A,finite_1000_guide=1000*(4*A-83)/A**2,proved_conservative_d0=991*(4*A-83)/A**2,proved_conservative_d1=982*(4*A-83)/A**2,proved_conservative_d2=973*(4*A-83)/A**2,second_stationary_G4_cap_at_G2_8=991/A**2*(83-3*A+16*A**2/1009))for A in list(range(21,28))+[30]];write(D/'BOUND_ARITHMETIC.json',bounds)
 pins={}
 for pin in ['A_PRE_MAIN.json','B_PRE_MAIN.json']:
  z=read(D/pin);changed={n:dict(before=h,after=sha(D/n))for n,h in z['code'].items()if sha(D/n)!=h};assert not changed,(pin,changed);pins[pin]=dict(unchanged=True,files=len(z['code']))
 write(D/'FROZEN_CODE_RECHECK.json',pins)
 clocks=list(lines(D/'CLOCK.jsonl'))
 def span(prefix):
  vv=[r for r in clocks if r['stage'].startswith(prefix+'_before_')or r['stage'].startswith(prefix+'_complete_')];return max(r['awake_s']for r in vv)-min(r['awake_s']for r in vv)if vv else 0
 times=dict(A_main=span('mainA'),A_delay0_report=span('delay0'),B_main=span('mainB'),kernel=span('kernel'),elapsed=elapsed());times['all_mains_including_A_report']=times['A_main']+times['A_delay0_report']+times['B_main'];assert times['A_main']+times['A_delay0_report']<1500;assert times['B_main']<1200;assert times['all_mains_including_A_report']<2700;assert elapsed()<12600;write(D/'TIMING.json',times)
 A=compactz['mainA'];DZ=compactz['delay0'];P=compactz['pilot'];B=compactz.get('mainB',{});out=[]
 def add(x=''):out.append(x)
 add('# Alphabet and guard doors — step 882, lane 3')
 add();add(f'No readable unknown text appeared or was sought. **Part A: {vA["label"]}. Theory: {th["label"]}. Part B: {vB["label"]}.** Synthetic-only generator comparison, using the existing 879/K0 implementation, not the concurrent 881 rebuild. No raw Eye read/hash, Eye key fit, recovered plaintext/key, cipher SIGNAL or recovery-gate credit. The owner’s 98% plus proven-equivalence gate remains unchanged and unused.')
 add();add(f'Start **2026-11-02T05:37:11Z**; all UTC elapsed is charged awake on the never-sleeping Mac. At most two numerical workers, one thread per numerical library. Main A {fmt(times["A_main"])}s plus delay-zero report {fmt(times["A_delay0_report"])}s; main B {fmt(times["B_main"])}s; conservative combined mains including that report **{fmt(times["all_mains_including_A_report"])}s <2700s**. Stages and checkpoints: '+link('CLOCK.jsonl')+'; '+link('TIMING.json')+'.')
 add();add('## Part A: rotating names on byte-identical tapes')
 add();add('The 879 pilot is not pooled. Replaying its language-stratified whole-tuple K_SUFFICES alternative gives power **1.00 (2000/2000)**. Its K/W LATE5 counts were F0 SB3L15/18, F0 FSL7/6, F1 SB3L28/31, F1 FSL25/18, each n128. W_NEEDED stays live without its former power gate; first-match rules are FAILED_CONTROL, INCOMPLETE, TAPE_ONLY, K_SUFFICES, W_NEEDED, TAPE_MIXED. F0 is historical TC109, F1 is +1; B1, FIFO3, both texts and the core-8 prior are unchanged. Fresh1024 paired draws/cell, own K-N1 nulls512. '+link('A_POWER.json')+'; '+link('VERDICT_A.json')+'.')
 add();add('|Frame/text|K-N1 LATE5/CMm5/S2 median|W-N1 LATE5/CMm5/S2 median|K vs K-N0 paired p|K vs own null paired p|')
 add('|---|---:|---:|---:|---:|')
 for F in [0,1]:
  for t in TEXTS:
   a=f'A{F}K1_'+t;b=f'A{F}W1_'+t;x=A[a+'/all'];y=A[b+'/all'];pk=vA['pairs'][a+':'+a.replace('K1','K0')+':LATE5']['p'];pn=vA['pairs'][a+':'+a+'_NULL:LATE5']['p'];add(f'|F{F} {t}|{x["events"]["LATE5"]}/{x["events"]["CMm5"]}/{fmt(x["medians"]["S2"])}|{y["events"]["LATE5"]}/{y["events"]["CMm5"]}/{fmt(y["medians"]["S2"])}|{pk:.4g}|{pn:.4g}|')
 add();add('S2 entries above are medians, event counts are out of1024. K and W were built once per draw/frame; N0/N1 tape identity is asserted in generation and independently audited in8192 main groups. Full N0/N1, null and EN/FI metrics are in '+link('MAINA_COMPACT.json')+' and the full-table receipt. The label is a conditional naming/tape contrast, not identification of K0 as the Eye cipher.')
 add();add('### K at its own delay, G(0,3), report only')
 add();add('|Frame/text|n|LATE5|CMm5|S2 median|G2/G4 mean|active/selected guards mean|own-null LATE5/n|')
 add('|---|---:|---:|---:|---:|---:|---:|---:|')
 for F in [0,1]:
  for t in TEXTS:
   a=f'A{F}K1_'+t;x=DZ[a+'/all'];y=DZ[a+'_NULL/all'];add(f'|F{F} {t}|512|{x["events"]["LATE5"]}|{x["events"]["CMm5"]}|{fmt(x["medians"]["S2"])}|{seq([x["gaps"][0],x["gaps"][2]])}|{seq([x["means"]["guards"],x["means"]["selected_guards"]],3)}|{y["events"]["LATE5"]}/256|')
 add();add('Every requested cell was built. No zero is substituted for NOT_BUILT. These rows have no separate generator label. '+link('DELAY0_COMPACT.json')+'.')
 add();add('## Theory and the guard distinction')
 add();add('With iid letters, transport at lag g uses letters t−d through t+g−1−d. The late reader has fresh a[t+g]; when g≤d or w>d the stationary early reader has an independent uniform letter outside that transport. Thus p[g]=h[g]/A², including gaps2 and3 for all three selected low-delay cells. At reset the earlier slots are unset; the first d+1 clocks cannot simply be declared stationary. The residue/site DP counts every such clock separately, as does the million-draw G(0,3) native kernel.')
 add();add(f'Tiny direct-word checks: {read(D/"TINY_THEORY.json")["checks"]}, maximum error {read(D/"TINY_THEORY.json")["max_error"]:.3g}. Exhausting **{tiny["keys"]} legal N5/A2 keys**, all256 length8 words and all five settings finds zero finite-bound failures for w>d. G(1,1) legitimately leaves it ({tiny["cells"][3]["failures"]} failures); G(2,2) has no failure in this finite census, without a universal claim.32 full-size keys per alphabet/route/setting,64 iid packets/key, pass the real encoder comparison; W maximum aggregate Monte Carlo |z|={gr["full_W_max_MC_z"]:.3f}. Native/Python finite-kernel maximum error {th["kernel_max_error"]:.3g}. '+link('THEORY.json')+'; '+link('TINY_BOUND_EXHAUSTIVE.json')+'.')
 add();add('The complete1000(4A−83)/A² inequality passes every requested w>d check. The stationary independence identity is proved; that full finite coefficient is checked rather than claimed as a new universal theorem here. A rigorous conservative reset bound follows by summing four-clock bank-set windows beginning at t=d+1: **2E[G2]+E[G3] ≥ (1000−9(d+1))(4A−83)/A²**. At A27 it is33.99/33.68/33.37 for d0/1/2, and at A30 it is40.74/40.37/40.00, all still above the box maximum31. This removes the claimed low-delay loophole without silently dropping startup.')
 add();add(f'Bonferroni gives **3h1+2h2+h3≥4A−83** for the raw bank chain (all16 binary-window patterns checked), and the corresponding finite raw-return checks pass. **Selected guards are not G1**:27/32 tiny keys have different exact expectations; one has raw G1=1 but selected redirects=.859375 over five clocks. The stronger direct guarded census covers **{tg["keys"]} keys**, all256 words and five settings; replacing G1 by selected redirects also has no tested w>d violation, but equality with raw G1 is false and no general guard-aware kernel proof follows. The guard changes the read site to spare; the unchanged action then transports that different emitted face. It does not change the saved action tape. Active guards, selected redirects and raw bank returns are reported separately. '+link('GUARD_RECHECK.json')+'; '+link('TINY_GUARD_BOUND_EXHAUSTIVE.json')+'.')
 add();add('## Text-free kernel search and frozen laws')
 add();add('Every setting uses one million independent natural bank/action draws and exact finite-reset G(0,3) raw-bank expectations. W never redirects, so its kernel is the physical output kernel. GUARD uses the unredirected candidate-bank kernel for screening; its physical guarded-output mass is not inferred from that raw mass. All search inputs are the fixed box and frozen grid, never text, ciphertext or an Eye map. Screens use16 keys/law;12 leaders/A are checked on128 fresh keys with spectra2–12. '+link('KERNEL_GRID.json')+'; '+link('KERNEL_SELECTION.json')+'.')
 add();add('|A / arm|natural hits /1,000,000|95% upper mass|95% lower cost bits|best/closest sampler bits|mean gaps2/3/4|in box|G4 cap at G2=8|')
 add('|---|---:|---:|---:|---:|---:|---|---:|')
 for m in mass:
  A0=m['A'];q=best[str(A0)];cap=next(z['second_stationary_G4_cap_at_G2_8']for z in bounds if z['A']==A0);add(f'|{A0} {m["arm"]}|{m["hits"]}|{m["upper95"]:.6g}|{fmt(m["cost_lower95"],3)}|{fmt(q["price_bits"],3)}|{seq(q["mean"][1:4],3)}|{q["in_box"]}|{fmt(cap,3)}|')
 add();add('Zero hits give a sampling upper bound, not infinite cost. The second cap is869’s stationary/finite-opportunity guide; actual low-delay selection uses the startup-corrected kernel. '+link('MASS_SUMMARY.json')+'; '+link('BOUND_ARITHMETIC.json')+'.')
 add();add('Banks have uniformly shuffled cyclic gap multisets and a uniform phase. ALPHA parameters are counts n2,n5 (n3 fixed by total83), plus an action-support mode; GUARD parameters are n1,n2,n3, plus that mode, with a final residual gap. The original K0P eight-swap proposal and support are retained. Mode1 additionally rejects every cross-bank transposition. On a K bank with an adjacent bank edge, that mode has empty legal support: preserving the bank leaves S[R] containing some fixed reader, contradicting that letter’s K legality. Capped construction failures are NOT_BUILT, excluded from candidate means and never counted as zero kernels.')
 add();add('Price is log2 of the product of both alphabet menus plus Σletters log2(proposed/accepted), with128 accepted actions/letter in confirmations. It is a proposal-prior price conditional on the declared bank/support law, not full key entropy or recovered bits. Both language alphabets must qualify for a bilingual arm. ALPHA freezes A22 gap counts (n2=1,n3=6,n5=3), A23 (n2=2,n3=5,n5=0), both mode0, at34.445/36.947 bits. GUARD A27 has a52.285-bit box law; A30’s closest point costs141.259 bits and misses G4. The GUARD arm therefore stops NO_KERNEL and is never text-graded. The best≤64-bit guard frontier and all spectra2–12 are in '+link('KERNEL_COST_FRONTIER.json')+' and '+link('KERNEL_BEST.json')+'.')
 add();add('## Folding alone, controls and pilot')
 add();add('English: J→I,Q→K,X→S,Z→S, yielding A23 including space. Finnish: B→P,C→K,F→V,Q→K,W→V,X→S,Z→S,Å→O, yielding A22 including space. The fold is applied after source construction, before encryption, on the same parent draw/book index as A27/A30. It preserves every old equality and adds ties; no per-packet choice. No24 rejection is rerun: **0/128 joint pilot draws rejected**. Added equal-position pairs per packet average SB3L EN/FI484.36/199.22 and FSL451.36/236.83. '+link('FOLD_REPORT.json')+'.')
 add();add('The unchanged passage detector excludes identity maps, so its direct-plaintext R/J/M are all zero for parents and folds and do not measure map preservation. The meaningful cipher comparison is below. Folding alone lowers the short gaps but does not create the target gap4 concentration; NAT’s selected-window JOINT51 forecast is at most1/128 (<2%), so it receives no main. R/M can fail the map: at G33, NAT SB3L median M falls from REF12 to11; FSL median M9 already fails both. Full per-packet map-failure counts are recorded, not hidden by JOINT51.')
 add();add('|Pilot cell/text|n|LATE5/CMm5/JOINT51|S2 median|R/J/M medians|largest/passages medians|G2/G4 mean|')
 add('|---|---:|---:|---:|---:|---:|---:|')
 for a in ['REF','NAT_G0W3','NAT_G3W3','ALPHA_G0W3','ALPHA_G3W3']:
  for t in TEXTS:
   z=P[a+'_'+t+'/all'];add(f'|{a} {t}|128|{seq([z["events"][e]for e in ["LATE5","CMm5","JOINT51"]],0)}|{fmt(z["medians"]["S2"])}|{seq([z["medians"][e]for e in ["R","J","M"]])}|{seq([z["medians"][e]for e in ["largest","passages"]])}|{seq([z["gaps"][0],z["gaps"][2]])}|')
 add();add('All w2/3/4 SB3L pilot rows, first failing clauses, raw bins and language splits: '+link('PILOT_COMPACT.json')+'. Selection is by LATE5, then CMm5, then smaller w, never by JOINT51: ALPHA chooses w3; NAT chooses w4. Only ALPHA G03 and G33 reach the2% main forecast floor. Whole-tuple language-stratified power is1.00 under measured pilot rates. The corrected two-worker time forecast is675.236s; its initial serial/two-worker bookkeeping error and unchanged power are retained in '+link('REPAIRS.json')+'.')
 add();add('The A22/A23 codec and separate inverse-location decoder pass128 full-size keys for each alphabet, law and G02/G03/G04/G33 cell:2048 key/cells,2,103,296 characters, zero adjacent doubles.72 real source→key→codec→decoder→observer→recount/null→final-label controls pass. All eleven faults reach FAILED_CONTROL: fold after encryption; per-packet fold; omitted startup value; sampler text access; counted-but-unapplied guard; omitted grid price; capped closure; W bank edge; dropped S2 in JOINT51; one-sample shared-reference test; grading after NO_KERNEL. All nine Part B labels, including empty selection, are exercised on saved count fixtures. '+link('B_CONTROLS.json')+'.')
 add();add('## Fresh main')
 add();add(f'**{vB["label"]}**. Fresh1024 per selected cell/text and REF, own759-channel nulls512; books rotate exactly as759. The own null keeps its carrier’s ancestry, protected blocks/openings, histograms and no-doubles channel. No pilot row is pooled. First-match labels and rules were fixed before main. '+link('VERDICT_B.json')+'.')
 if B:
  add();add('|Cell/text|LATE5|CMm/CMm5|JOINT51|S2 median|raw bins1–5 medians|E8 median|Omega median / placement|R/J/M medians|largest/passages|raw/merged closures|')
  add('|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|')
  sel=read(D/'B_SELECTION.json')['selected']
  for c in sel+['REF']:
   for t in TEXTS:
    z=B[c+'_'+t+'/all'];mm=z['medians'];ev=z['events'];add(f'|{c} {t}|{ev["LATE5"]}|{ev["CMm"]}/{ev["CMm5"]}|{ev["JOINT51"]}|{fmt(mm["S2"])}|{seq(z["bins"])}|{fmt(mm["E8"],3)}|{fmt(mm["Omega"],3)} / {fmt(z["Omega_placement"],3)}|{seq([mm[e]for e in ["R","J","M"]])}|{seq([mm[e]for e in ["largest","passages"]])}|{seq([mm[e]for e in ["closures","closures_m"]])}|')
  add();add('|Cell/text|mean gaps2–12|G2≤5 / G4≥26 / box / JOINT51 counts|p vs REF|p vs own null|LATE5 / REF LATE5|')
  add('|---|---|---:|---:|---:|---:|')
  for c in sel:
   for t in TEXTS:
    a=c+'_'+t;z=B[a+'/all'];co=vB['corners'][a];add(f'|{a}|{seq(z["gaps"])}|{seq([z["events"][e]for e in ["gap2_le5","gap4_ge26","gap_box","JOINT51"]],0)}|{co["p_REF"]:.5g}|{co["p_null"]:.5g}|{co["LATE5_rate"]:.5f}/{co["REF_LATE5"]:.5f}|')
  add();add('Shares above are single-packet counts/1024, not products of marginal shares. p values are one-sided Fisher exact tests of two2×2 count tables; REF is a sampled group, never a fixed known probability. A source draw is paired across arms; this is the declared two-sample count comparison, not a universal cipher-origin probability. The label needs JOINT51≥2%,≥4×REF, both p<.002 and LATE5≥half REF. Full raw-bin means/distributions, exact closure distributions, nulls, first failing clause and EN/FI splits are preserved in '+link('MAINB_COMPACT.json')+' and '+link('FULL_TABLES.json')+'.')
  add();add('|Cell/text/language|n|LATE5/CMm5/JOINT51|S2 median|G2/G4 mean|R/J/M medians|')
  add('|---|---:|---:|---:|---:|---:|')
  for c in sel+['REF']:
   for t in TEXTS:
    for lang in ['en','fi']:
     z=B[c+'_'+t+'/'+lang];add(f'|{c} {t} {lang}|{z["n"]}|{seq([z["events"][e]for e in ["LATE5","CMm5","JOINT51"]],0)}|{fmt(z["medians"]["S2"])}|{seq([z["gaps"][0],z["gaps"][2]])}|{seq([z["medians"][e]for e in ["R","J","M"]])}|')
 add();add('## Recount, interpretation and exposed choices')
 add();add('Sixteen balanced blocks per cell (eight/language) and every fresh CMm5 and JOINT51 corner are separately recounted with previous-occurrence windows, BFS components and oriented all-nine-body cycles. Every physical parent already passes the separately written inverse decoder. All packet graphs are additionally audited for nine-body cycles. Tables and verdicts are rebuilt once from saved rows. This is one author with separate implementations and shared pinned definitions, not blind independent authorship. '+link('RECOUNT_ALL.json')+'; '+link('FROZEN_CODE_RECHECK.json')+'.')
 add();add('**Post hoc/exposed:** the gap box,2% floor and43-bit limit were chosen with the Eye exposed; the alphabet and guard doors came from reading the bound with the Eye’s19 in hand. Repeating Part A was decided after seeing879’s pilot, which is why only fresh draws count. Pilot-only window selection precedes the fresh main. Books and Eye-derived source sites are reused; a generator escape does not identify a cipher, plaintext, actual language alphabet or a full Eye-map fit. FSL R/M failures and other card failures remain material.')
 add();add('Dropping a letter removes **30.11 nominal action bits/letter**: EN27→23 removes120.44 nominal bits; FI30→22 removes240.88. None is recovered information. Folding loses distinctions and adds equalities; these experiments do not determine whether the original messages used either alphabet.')
 add();add('The targeted IDEAS/map check finds the nearest prior size result in [HOMOPHONES.md](HOMOPHONES.md#complete-partition-eligibility-and-a-24-class-bound), map node `recency-depth-one`: at most24 **observed classes** under a different fixed-pool recency model, not a bound on a language’s full alphabet and not proof of24-class attainability. The October12 [small-alphabet plan](SMALL_ALPHABET_DECK_PLAN_20261012.md) explicitly selected EN27/FI30. [DICE24 step586](DICE24_LANGUAGE_SPLIT_20261030.md) also used A27/A30 despite its name. This scoped ledger/map check found no prior A23/A22 fold study.')
 add();add('The planner applies family-score changes after review; no shared ledger/map/AGENTS file is edited here. All retained task artifacts, study temp/cache and bulk are repository-local; historical dependencies and other clones are read-only. Initial shell compiler TMPDIR was inherited rather than explicitly pinned, so strict transient-write compliance is qualified in REPAIRS. No private fixture, historical answer artifact, game/saves, login, install, contact, external research post, other-process intervention, power/system setting or event-log access occurred. The requested Git push publishes only task-owned code, compact receipts and the pending handoff.')
 add();add('Unbuilt follow-ups; none started:')
 add();add('1. Derive an exact physical guard-aware finite-reset return kernel including spare-site redirection and validate it exhaustively.')
 add('2. Replicate the frozen alphabet law and identical-tape contrast on sources without Eye-derived equality sites and untouched books.')
 add('3. Predict folding’s effect on R/J/M and lost isomorph passages before encryption, with a fresh source-only validation set.')
 add('4. Give the bank-and-support law a complete description code, separating its bank-law cost from conditional action rejection cost.')
 add();add('NEXT: Derive and exhaustively validate the physical guard-aware finite-reset return kernel, including spare-site redirection.')
 (ROOT/'notes/ALPHABET_GUARD_DOORS_20261102.md').write_text('\n'.join(out)+'\n')
 # Exactly two plain-English summary sentences, followed by the owned Tier1 rows.
 pending=[f'Fresh synthetic tests give Part A {vA["label"]}, theory {th["label"]}, and Part B {vB["label"]}; no readable unknown text appeared.', 'The A22/A23 alphabet law costs34.45/36.95 conditional proposal bits and receives fresh tests, while the bilingual guarded arm stops NO_KERNEL; all conclusions retain exposed thresholds, reused sites/books and the distinction between raw bank returns and physical guard redirection.', '', '|Step / tier|Hypothesis and scope|Evidence / result|Limits / next|','|---|---|---|---|',f'|882 / Tier1 A|Rotating naming on unchanged K/W tapes; F0/F1,B1,FIFO3,SB3L/FSL|Fresh1024/cell +own null512; {vA["label"]}. K-N1 LATE5 F0SB3L/FSL96/77, F1271/159 versus W92/75,259/158; power1.00; G03 report512/cell.|No Eye fit or cipher identification; full report notes/ALPHABET_GUARD_DOORS_20261102.md.|',f'|882 / Tier1 theory/kernel|Independent naming window extends iid raw-bank return law; alphabet/guard doors|{th["label"]}; W tiny46656-key exhaustive +32full-size/A/route/cell; selected guards differ from raw G1 in27/32tiny keys. Natural million hits A21..26:282/86/21/2/0/0; K27/30:0/0. A22/A23 law34.445/36.947bits; GUARD A27box52.285,A30closest141.259and misses; bilingual NO_KERNEL.|Raw guard kernel is not physical guarded-output mass; conditional prior prices, no recovered bits. Exact physical guard kernel unbuilt.|',f'|882 / Tier1 B|Fixed EN23/FI22 folds, sampler chosen without text; own759null|Pilot128 balanced; no24 rejects0; NAT below2%forecast; fresh main1024 selected G03/G33,own null512; {vB["label"]}.2048full-key controls,11faults,all label branches,16balanced recounts+everyCMm5/JOINT51corner.|Box/2%/43bits/two doors and A rerun post hoc; source/whole-map failures retained; gate unused, no SIGNAL. Initial compiler transient TMPDIR unverified; timing-only forecast repaired before main.|', '', 'NEXT: Derive and exhaustively validate the physical guard-aware finite-reset return kernel, including spare-site redirection.']
 (ROOT/'notes/pending/step882_IDEAS_ROWS.md').write_text('\n'.join(pending)+'\n');checkpoint('delivery_complete',label_A=vA['label'],label_B=vB['label'],main_seconds=times['all_mains_including_A_report'])
if __name__=='__main__':run()
