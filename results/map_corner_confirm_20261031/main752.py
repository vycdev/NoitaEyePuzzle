from core752 import *
from power750 import paired_power,necessary,cutoffs,cp_cached
from scipy.stats import binom

def flags_finalizer(flags,nulls,state):
 arms=list(flags);d={}
 for m,v in flags.items():
  n=len(v);k=int(v.sum());ci=cp_cached(k,n);nn=nulls[m];pa=v[:len(nn)];d[m]=dict(count=k,n=n,rate=k/n,lower=ci[0],upper=ci[1],null_count=int(nn.sum()),null_n=len(nn),vs_null=exact(int((pa&~nn).sum()),int((~pa&nn).sum())))
  for other in arms:
   if m!=other:d[m]['vs_'+other]=exact(int((v&~flags[other]).sum()),int((~v&flags[other]).sum()))
 return decision(state,json.loads(json.dumps(d)))
def power(n=2048,null_n=None,arms=MAIN):
 null_n=null_n or dict(K0=512,R_6_3=1024,IRREG_R6_3=1024);s=sealed_state();s.update(complete=True,instrument_pass=True,powered=True)
 selected=dict(K0=.00195,R_6_3=.0146,IRREG_R6_3=.0107);out={};caps=[]
 for factor in (1.,.5):
  rates={m:selected[m]*factor for m in arms}
  for coupling in ('independent','nested'):
   rng=np.random.default_rng(752091000);counts=collections.Counter()
   for draw in range(2000):
    u=rng.random(n);ff={m:(rng.random(n)<rates[m] if coupling=='independent' else u<rates[m]) for m in arms};nn={m:rng.random(null_n[m])<.001 for m in arms};counts[flags_finalizer(ff,nn,s)]+=1
   out[str(factor)+'/'+coupling]={label:dict(count=counts[label],probability=counts[label]/2000,exact95=cp(counts[label],2000)) for label in LABELS}
  for m in arms:
   if m=='K0':continue
   for coupling in ('independent','nested'):
    caps.append(dict(factor=factor,leading=m,opponent='K0',coupling=coupling,n=n,necessary_cap=necessary(n,rates[m],rates['K0'],coupling),exact_test_power=paired_power(n,rates[m],rates['K0'],coupling),minimum_wins=7,binding=coupling=='independent'))
   caps.append(dict(factor=factor,leading=m,opponent='OWN_NULL',coupling='independent',n=null_n[m],necessary_cap=necessary(null_n[m],rates[m],.001,'independent'),exact_test_power=paired_power(null_n[m],rates[m],.001,'independent'),minimum_wins=7,binding=True))
 prob=out['1.0/independent']['CONTEXT_FAVOURED']['probability'];return dict(n=n,null_n=null_n,whole_rule=out,necessary_tests=caps,powered=prob>=.70,primary_power=prob,selected_rates=selected,null_rate=.001,half_rule='All three arm rates halved; own-null rate unchanged',nested='sensitivity only; neither nesting nor independent-null nesting is guaranteed by mechanism',production_finalizer='same decision function and exact reducers as main, with serialized sufficient primitives; full serialized measurement-row equivalence rehearsed before firstStage1')

def band_cells(rows,arms):
 out={}
 for m in arms:
  if m=='K0':continue
  for suffix in ('','_NULL'):
   a={r['trial']:r for r in rows if r['id']==m+suffix};b={r['trial']:r for r in rows if r['id']=='K0'+suffix};cells={}
   for t in sorted(a.keys()&b.keys()):
    band=lambda r:45<=r['S2']<=95;k=str(int(band(b[t])))+str(int(band(a[t])));z=cells.setdefault(k,dict(n=0,K0_only_CM=0,context_only_CM=0,both_CM=0));z['n']+=1;z['K0_only_CM']+=b[t]['CM'] and not a[t]['CM'];z['context_only_CM']+=a[t]['CM'] and not b[t]['CM'];z['both_CM']+=a[t]['CM'] and b[t]['CM']
   out[m+suffix]=cells
 return out

def tables(rows,arms,expected=None):
 z=finalizer(rows,arms=arms,expected=expected);z['groups']=stats(rows);z['common_block_S2_band_2x2']=band_cells(rows,arms)
 z['paired']={a+'_vs_'+b:paired([r for r in rows if r['id']==a],[r for r in rows if r['id']==b]) for a in arms for b in arms if a!=b}
 z['own_null_paired']={m:paired([r for r in rows if r['id']==m],[r for r in rows if r['id']==m+'_NULL']) for m in arms}
 z['CM_overshoot']={}
 for m in arms:
  v=[r for r in rows if r['id']==m and r['CM']];z['CM_overshoot'][m]=dict(CM=len(v),overshoot_T=sum(r['overshoot_T'] for r in v),by_coordinate={f:dict(above=sum(r[f]>t for r in v),equal=sum(r[f]==t for r in v),below=sum(r[f]<t for r in v),signed_difference=qs([r[f]-t for r in v])) for f,t in [('R',363),('J',111),('M',252)]})
 z['paired_by_language']={}
 for lang in ('en','fi'):
  vv=[r for r in rows if r['language']==lang];z['paired_by_language'][lang]=dict(arms={a+'_vs_'+b:paired([r for r in vv if r['id']==a],[r for r in vv if r['id']==b]) for a in arms for b in arms if a!=b},own_null={m:paired([r for r in vv if r['id']==m],[r for r in vv if r['id']==m+'_NULL']) for m in arms})
 return z

def pilot():
 clock('stage2_before');t0=time.monotonic();rr,meta=run('pilot',jobs(128,752200000,'pilot',null_n={m:32 for m in MAIN}),600)
 aa=[dict(r,bin1=sum(r['lag'][:4])) for r in rr if r['id']=='K0'];bb=[dict(r,bin1=sum(r['lag'][:4])) for r in rr if r['id']=='R_6_3'];d=delta(aa,bb,'bin1');instrument=d['p']<.01 and d['positive']>d['negative'];save('INSTRUMENT.json',dict(label='INSTRUMENT_OK' if instrument else 'INSTRUMENT_WEAK',paired_bin1=d));seal(instrument_pass=instrument)
 pp=power();save('POWER.json',pp);seal(powered=pp['powered']);save('PILOT_TABLES.json',stats(rr));save('STAGE2_CHECKPOINT.json',dict(status='PASS',seconds=time.monotonic()-t0,limit=900,pilot_CM_gates_nothing=True));clock('stage2_checkpoint')

def main():
 clock('stage3_before');t0=time.monotonic();pilotmeta=load(P/'PILOT_CHECKPOINT.json');per=pilotmeta['seconds']/(128*3+32*3);forecast=per*(2048*3+1024*2+512)*1.15
 n=2048;arms=MAIN[:];nulln=dict(K0=512,R_6_3=1024,IRREG_R6_3=1024);steps=[]
 if forecast>4500:
  arms=['K0','R_6_3'];nulln=dict(K0=512,R_6_3=1024);steps.append('IRREG_R6_3 and own null NOT_RUN');forecast=per*(2048*2+1024+512)*1.15
 if forecast>4500:
  n=1536;nulln=dict(K0=512,R_6_3=768);steps.append('shrink1536/768');forecast=per*(1536*2+768+512)*1.15
 allocation=dict(n=n,arms=arms,null_n=nulln,forecast_seconds=forecast,formula='pilot seconds per measured row times planned rows times1.15',shrink=steps,IRREG_status='RUN' if 'IRREG_R6_3'in arms else 'NOT_RUN',frozen_before_first_main=True);save('MAIN_ALLOCATION.json',allocation)
 # Power must correspond to the actual allocation. Same frozen rule.
 if steps:
  pp=power(n,nulln,arms);save('POWER_ALLOCATION.json',pp);seal(powered=pp['powered'])
 rr,meta=run('main',jobs(n,752300000,'main',arms,nulln),max(1,4500-(time.monotonic()-t0)-180));seal(complete=True)
 # Preserve exact contemporaneous ledger and seal for canonical replay.
 save('CONTROL_LEDGER.json',load(P/'CONTROL_LEDGER.json'),G/'main');save('CONTROL_STATE_SEAL.json',load(P/'CONTROL_STATE_SEAL.json'),G/'main')
 z=tables(rr,arms,load(G/'main/expected.json'));save('MAIN_TABLES.json',z);(P/'MAIN_TABLES.md').write_text(renderer(z));save('STAGE3_CHECKPOINT.json',dict(status='PASS',seconds=time.monotonic()-t0,limit=4500,label=z['label'],not_run=allocation['shrink']));clock('stage3_checkpoint');print(z['label'],flush=True)
if __name__=='__main__':
 if sys.argv[1]=='pilot':pilot()
 elif sys.argv[1]=='main':main()
