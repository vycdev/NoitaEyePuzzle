"""Frozen32-point quantile/margin LOBO calibration and reachability screen."""
from finnish_gate925_rule import *
from finnish_gate925_books import POOL,HBOOKS
Q=[0.,.001,.005,.01];M=[0.,.05,.10,.25,.50,1.,2.,4.]
OLD=read(ROOT/'results/small_key_longjob2_20261102/READABILITY_V31_A30_FREEZE.json')['rule']
CKINDS=['NONE','WORD_SALAD','DICTIONARY','REFRAIN','NUMBERS']
def order(f):return score31(f,OLD)
def wc(f):return f['unigram_cost']+2*f['oov_chars']
def fixed_reasons(f):
 return [k for k,v in [('ngram',f['score']<BASE30['ngram_floor']),('repeat',f['repeat_trigram_fraction']>OLD['repeat_ceiling']),('ascending',f['ascending_pair_fraction']>OLD['ascending_ceiling']),('numeric',f['numeric_fraction']>OLD['numeric_cap'])] if v]
def reasons(f,r):return fixed_reasons(f)+(['word_cost'] if wc(f)>r['word_ceiling'] else [])+(['order'] if order(f)<r['order_floor'] else [])
def accepts32(f,r):return not reasons(f,r)
def thresholds(nats,ids,q,m):
 return dict(word_ceiling=max(sorted(wc(f) for f in nats[b])[int((1-q)*(len(nats[b])-1))] for b in ids)+100*m,order_floor=min(sorted(order(f) for f in nats[b])[int(q*(len(nats[b])-1))] for b in ids)-m)
def run():
 checkpoint('stage1_calibration_before');t=time.monotonic();assert sha(R/'DESIGN_V32.md')==read(R/'DESIGN_V32_FREEZE.json')['sha256'];nat={};null={};allrows=[]
 if '--reuse-c' in sys.argv:
  rows=[json.loads(line) for line in (G/'calibration.jsonl').open()];assert len(rows)==5120
  for row in rows:
   if row['kind']=='NATURAL':nat.setdefault(row['book'],[]).append(row['features'])
   else:null.setdefault(row['kind'],[]).append(row['features'])
  assert all(len(fs)==256 for fs in nat.values()) and all(len(fs)==512 for fs in null.values())
 else:
  with (G/'calibration.jsonl').open('w') as out:
   for j,bid in enumerate(POOL):
    nat[bid]=[]
    for i in range(256):
     seed=925100000+10000*j+i;p=natural(30,bid,seed)['plaintext'];f=features31(p);nat[bid].append(f);row=dict(kind='NATURAL',book=bid,index=i,seed=seed,features=f,plaintext=p);out.write(canon(row)+'\n');allrows.append(row)
    print('C NAT',bid,'fixed rejects',sum(bool(fixed_reasons(f)) for f in nat[bid]),'seconds',round(time.monotonic()-t,2),flush=True)
   for j,kind in enumerate(CKINDS):
    null[kind]=[]
    for i in range(512):
     assert time.monotonic()-t<1400,'stage1 numerical allocation'
     seed=925300000+10000*j+i
     p=gibbs(30,seed)[0] if kind=='NONE' else salad(30,seed) if kind=='WORD_SALAD' else structured(30,kind,seed)
     validate_plan(p,30);f=features31(p);null[kind].append(f);row=dict(kind=kind,index=i,seed=seed,features=f,plaintext=p);out.write(canon(row)+'\n');allrows.append(row)
    print('C NULL',kind,'seconds',round(time.monotonic()-t,2),flush=True)
 grid=[]
 for q in Q:
  for m in M:
   rr=thresholds(nat,POOL,q,m);perbook={b:thresholds(nat,[x for x in POOL if x!=b],q,m) for b in POOL};lobo={str(b):sum(not accepts32(f,perbook[b]) for f in nat[b]) for b in POOL};ac={k:sum(accepts32(f,rr) for f in null[k]) for k in CKINDS};naturalcounts={str(b):sum(not accepts32(f,rr) for f in nat[b]) for b in POOL}
   grid.append(dict(q=q,margin=m,rule={**OLD,**rr,'quantile':q,'margin':m},lobo_rejected=lobo,lobo_eligible=max(lobo.values())<=2,C_accepted=ac,C_natural_rejected=naturalcounts,mandatory_nulls_pass=ac['NONE']==0 and max(ac[k] for k in CKINDS[1:])<=1))
 def key(z):return (max(z['C_accepted'].values()),sum(z['C_accepted'].values()),max(z['lobo_rejected'].values()),sum(z['lobo_rejected'].values()),z['rule']['word_ceiling'],-z['rule']['order_floor'],Q.index(z['q']),M.index(z['margin']))
 eligible=[z for z in grid if z['lobo_eligible']];reachable=[z for z in eligible if z['mandatory_nulls_pass']]
 selected=min(eligible,key=key) if eligible else None
 closest=selected or min(grid,key=lambda z:(max(z['lobo_rejected'].values()),sum(z['lobo_rejected'].values()),key(z)))
 fixed={str(b):dict(rejected=sum(bool(fixed_reasons(f)) for f in nat[b]),term_counts=dict(collections.Counter(x for f in nat[b] for x in fixed_reasons(f))),score_min=min(f['score'] for f in nat[b]),score_max=max(f['score'] for f in nat[b]),word_cost_min=min(wc(f) for f in nat[b]),word_cost_max=max(wc(f) for f in nat[b]),order_min=min(order(f) for f in nat[b]),order_max=max(order(f) for f in nat[b])) for b in POOL}
 # Match false acceptances to failed natural packets in the two adjustable coordinates.
 overlap={}
 for k in CKINDS:
  fs=null[k];acc=[f for f in fs if accepts32(f,closest['rule'])]
  overlap[k]=dict(accepted=len(acc),word_cost_range=[min(map(wc,fs)),max(map(wc,fs))],order_range=[min(map(order,fs)),max(map(order,fs))],ngram_range=[min(f['score'] for f in fs),max(f['score'] for f in fs)])
 hist=read(ROOT/'results/small_key_gate2_20261102/COST.json');hh=hist['full_six_symbol_null'];work=dict(old_ceiling=BASE30['word_ceiling'],new_ceiling=closest['rule']['word_ceiling'],enumeration_unchanged=True,stored_A27_null_tested_words=hh['tested_words'],stored_A27_null_word_prunes=hh['word_prunes'],stored_A27_null_completed_tokens=hh['completed_token_checks'],historical_A30_rate=hist['post_pilot_full_forecasts']['30']['rate_including_label_overhead'],forecast='Key enumeration unchanged. A looser ceiling can only remove word prunes. The sole stored full-null probe pruned1 of472977408 word checks, but it is A27 and cannot estimate A30 runtime inflation. Stored A30 pilot counts give baselines; paired full chunks are required for timing if this rule passes.',historical_A30_full_plant_word_counts=hist['pilot_measured']['30']['PLANT'])
 label='CALIBRATION_PASS' if reachable else 'READABILITY_FAILS'
 result=dict(label=label,selected=selected,closest=closest,grid=grid,reachable_grid_points=len(reachable),lobo_eligible_grid_points=len(eligible),rows_natural_per_book=256,rows_per_null=512,pool_fixed_term_failures=fixed,natural_null_overlap=overlap,search_work_forecast=work,design_sha256=sha(R/'DESIGN_V32.md'),source_rows_sha256=sha(G/'calibration.jsonl'),seconds=time.monotonic()-t)
 write(R/'CALIBRATION.json',result)
 rule=closest['rule'];md='# Finnish readability v3.2 A30 — step925\n\n'+('SELECTED; reachability pilot passed.\n' if reachable else 'READABILITY_FAILS at the predeclared reachability pilot. The diagnostic closest rule below is NOT eligible for H, gate, or job use.\n')+'\nThe feature definitions and unchanged constants are in DESIGN_V32.md.\n\n```json\n'+json.dumps(rule,indent=2,sort_keys=True)+'\n```\n'
 (R/'READABILITY_V32_A30.md').write_text(md);sources=[p for p in (ROOT/'scripts').glob('finnish_gate925_*.py')];write(R/'READABILITY_V32_A30_FREEZE.json',dict(ready=bool(reachable),rule=rule,rule_sha256=sha(R/'READABILITY_V32_A30.md'),design_sha256=sha(R/'DESIGN_V32.md'),files={str(p.relative_to(ROOT)):sha(p) for p in sources},T_pins={n:sha(O/n) for n in ['text13662.txt','text13691.txt','lm30.npy','lex30.json']},utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),H_and_validation_scored=False))
 charge('stage1_calibration',time.monotonic()-t);checkpoint('stage1_calibration_complete',label=label,reachable=len(reachable),selected=selected,closest_q=closest['q'],closest_margin=closest['margin'])
if __name__=='__main__':run()
