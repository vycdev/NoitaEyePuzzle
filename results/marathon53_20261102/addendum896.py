from runtime896 import *
clock('catalogue_addendum_before');tic=time.monotonic();prior=read(D/'NEAREST_PRIORS.json');queries=['gcd.*(rank|sort|matching)','greatest.common','binomial.*(rank|sort|matching)','Pascal.*(deck|matching)']
receipt={}
for target in ['notes/IDEAS.md','data/research-map.json']:
 receipt[target]={}
 for q in queries:
  r=subprocess.run(['rg','-n','-i',q,str(ROOT/target)],capture_output=True,text=True);receipt[target][q]=r.stdout.splitlines()
write(D/'CATALOGUE_ADDENDUM.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),original_count=12,original_new_claim=7,correction=dict(L1='extension of IM15-BC bit-reversed crossing',L2='extension of completed Josephus plaintext-selected card action IDEAS63/88'),new_proposals=['T1','T2'],final_count=14,final_new=7,queries=receipt,exposure='original forecasts, null preflight and128-packet positive controls already exposed; pilot/screen not generated; additive catalogue before final freeze; no old row discarded',posthoc=True))
with(D/'PROPOSALS.md').open('a')as f:f.write('''\n## Conservative nearest-prior correction and pre-freeze addendum\n\nReading the detailed search excerpts downgrades L1 to an extension of IM15-BC bit-reversed crossing and L2 to the prior plaintext-selected Josephus count-out family (IDEAS63/88). Five of the original twelve remain scoped NEW. To meet the requested half-new catalogue, two complete arithmetic matching laws are added before pilot/screen and before the final freeze. The original forecasts and128-packet positive control are already exposed; this catalogue expansion is explicitly post hoc. No thresholds or old results move. Both added laws use the existing school-mathematics persona, identical full encoder interface and41.262/42.174-bit key, with no extra fields.\n\n|ID/persona|Complete regional order, paired0/1,2/3,4/5 as before|Nearest prior / novelty|Written forecast before added simulation|\n|---|---|---|---|\n|T1 / school mathematics teacher|Sort i=0..n−1 by(gcd(i+1,a+w[a mod6]+1),(i+w[(a+1) mod6]) mod n,i). Euclidean divisibility creates large tied classes, then a keyword cyclic tie-break.|Nearest IM24 arithmetic powers/apertures and M1 quadratic ranking; no gcd rank matching in ledger/map. NEW scoped nonlinear divisibility-based matching construction.|Repeated deterministic suffix actions retain the map; divisibility ties may collapse alphabet distinctions and overshoot S2. LATE5 at least half REF plausible but uncertain.|\n|T2 / school mathematics teacher|Sort i by(binomial(i+1+(a+w[a mod6]) mod7,1+(a+w[(a+1) mod6]) mod4) mod83,i), taking binomial(n,k)=0 for k>n.|Nearest M1 polynomial rank and IM24 low-degree cycle exponents; no Pascal/binomial ranked matching in ledger/map. NEW scoped shared Pascal-row action construction.|Map likely retained; repeated zero coefficients may alias early letters, with possible early-bin excess. Half-REF LATE5 plausible but uncertain.|\n\nFinal catalogue:14 proposals,7 scoped NEW,7 extensions,4 personas. Added laws receive64 exact encoder roundtrips before their32 REAL/NONE forecasts. Reapply the identical ranking to all14; any newly selected rule must get64 accepted null controls before freezing.\n''')
# Build checks first, with no added-law comparison number.
for law in ['T1','T2']:
 for i in range(64):
  s=source('REAL',896800000+i,i);k=expand(sample(law,896810000+i,s['A']));cipher(s['pt'],k,True)
base=896010000;n=32;sources=read(G/'forecast_sources.json');saved=read(D/'FORECASTS.json');ref=saved['REF'];floor=.5*ref['events']['LATE5']/n
with(G/'forecast_packets.jsonl').open('a')as f:
 for law in ['T1','T2']:
  t=time.monotonic();rs=[]
  for i in range(n):
   assert time.monotonic()-t<120
   k=expand(sample(law,base+i,sources['REAL'][i]['A']))
   for arm in ['REAL','NONE']:
    p=packet(sources[arm][i],k,law,i,'forecast',arm);f.write(canon(p)+'\n');rs.append(p['row'])
  g=groups(rs);r=g[law+'__REAL'];late=r['events']['LATE5']/n;reach=r['S2_band']/n>=.1 and r['all_map_zero']/n<=.9 and late>=floor
  saved['proposals'][law]=dict(groups=g,seconds=time.monotonic()-t,reachable=reach,written_forecast=dict(keeps_map=r['all_map_zero']/n<=.9,LATE5_at_least_half_REF=late>=floor,forecast_S2=r['median']['S2'],forecast_RJM=[r['median'][k]for k in ['R','J','M']],forecast_LATE5=r['events']['LATE5'],REF_LATE5=ref['events']['LATE5']),rank_score=late*(413.90+30*28.5)/bits(law,30),first_failing_clause=next((name for name,fail in [('S2_REACH<10%',r['S2_band']/n<.1),('ALL_MAP_ZERO>90%',r['all_map_zero']/n>.9),('LATE5<half_REF',late<floor)]if fail),'PASS'))
# Preserve original receipts, including the original ranking and null controls.
write(D/'SELECTION_ORIGINAL.json',read(D/'SELECTION.json'));write(D/'FORECASTS_ORIGINAL.json',read(D/'FORECASTS.json'));saved['seconds']+=time.monotonic()-tic;write(D/'FORECASTS.json',saved)
ranked=sorted(IDS,key=lambda law:(-saved['proposals'][law]['rank_score'],law));eligible=[law for law in ranked if saved['proposals'][law]['reachable']];sel=eligible[:6]if eligible else ranked[:2]
write(D/'SELECTION.json',dict(selected=sel,ranked=ranked,eligible=eligible,report_only=not bool(eligible),forecast_REF_rate=ref['events']['LATE5']/n,discards={law:saved['proposals'][law]['first_failing_clause']if not saved['proposals'][law]['reachable']else'RANK_BELOW_TOP6'for law in IDS if law not in sel},addendum=True))
kb=read(D/'KEY_BITS.json')
for law in ['T1','T2']:kb['proposals'][law]=copy.deepcopy(kb['proposals']['H2'])
write(D/'KEY_BITS.json',kb)
prior['proposals']['L1'].update(new=False,nearest='IM15-BC bit-reversed crossing');prior['proposals']['L2'].update(new=False,nearest='IDEAS63/88 plaintext-selected Josephus count-out')
for law in ['T1','T2']:prior['proposals'][law]=dict(new=True,nearest='M1 rank matching; IM24 powers/apertures; new divisibility/Pascal action construction')
write(D/'NEAREST_PRIORS.json',prior)
checkpoint('catalogue_addendum_complete',seconds=time.monotonic()-tic,proposals=14,new=7,selected=sel,new_selected=[x for x in sel if x in ['T1','T2']])
