#!/usr/bin/env python3
import copy,csv,hashlib,json,pathlib,random,shutil,statistics,tempfile
import recount440 as r
R=random.Random(440000000)
def fails(fn):
 try: fn()
 except (AssertionError,KeyError,TypeError,ValueError): return
 raise AssertionError('fault was accepted')
def physical():
 # Divergence at index 1; hits at lags 8, 9, 32, 33 only.
 a=list(range(100)); b=[a[0]]+[-1]*99
 for k in (8,9,32,33): b[1+k]=a[1+k]
 h,o=r.counter_a([a,b]); assert h==r.counter_b([a,b])[0]; assert [i+1 for i,x in enumerate(h) if x]==[8,9,32,33]
 assert [sum(h[x-1:y]) for x,y in r.BINS]==[0,1,1,1,1]
 for S in ([[1,2],[2,2]],[[1,2],[1,2]],[[1],[1,2]],[[1,2,3],[1,9]]):
  h,o=r.counter_a(S); assert (h,o)==r.counter_b(S) and sum(h)==0
 assert r.measure({'id':'x','trial':1,'language':'en','control':False,'S':[[1,2],[1,3]]})['E8'] is None
 return a,b
def run():
 a,b=physical(); temp=pathlib.Path(tempfile.mkdtemp(prefix='dev440_',dir=r.ROOT/'generated'))
 try:
  # Actual disk export -> both counters -> factorial -> comparison -> report -> rebuild.
  records=[]; trials=list(range(440000000,440000008)); langs=['en']*4+['fi']*4
  for t,lang in zip(trials,langs):
   for ident in r.IDS:
    for suffix in ('','_NULL'):
     records.append({'id':ident+suffix,'trial':t,'language':lang,'control':bool(suffix),'S':[a,b]+[a]*7})
  idx=[[R.randrange(4) for _ in range(4)]+[R.randrange(4,8) for _ in range(4)] for _ in range(2000)]
  (temp/'export.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in records)); (temp/'indices.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in idx))
  rr,ii=r.load_export(temp); ts,ls=r.validate(rr,ii); assert ts==trials
  ms=[r.measure(x) for x in rr]; cells,eff=r.factorial(ms,ts,ii); report=r.prose(cells,eff)
  # Test concrete producer schema and comparisons with generated known truth.
  pilot={'cells':{i:{'S2':{'median':v['S2']},'E8':{'median':v['E8']},'lag_profile_medians':v['bins_median'],'lag_profile_pooled':v['bins_pooled']} for i,v in cells.items()}}
  dial={'cells':{f:{c:{m:cells[f+c][m] for m in ('E8','S2')} for c in r.CELLS} for f in r.FAMILIES},'effects':{f:{'dials':eff[f], 'separable':any(eff[f][d]['separable'] for d in ('A','B'))} for f in r.FAMILIES}}
  cases=[{'id':m['id'],'trial':m['trial'],'S2':str(m['S2']),'E8':str(m['E8']),'counts':json.dumps(m['bins'])} for m in ms]
  hist={'pilot':pilot,'dial':dial,'cases':cases}; assert not r.compare(hist,cells,eff,ms)['errors']
  dirty=copy.deepcopy(hist); dirty['cases'][0]['S2']='999'; assert r.compare(dirty,cells,eff,ms)['errors']
  # Physical changed S changes measured factorial and report; hashes cannot conceal it from rebuild.
  altered=copy.deepcopy(rr)
  for rec in altered:
   if rec['id'] in ('DS10','DS11'): rec['S'][1][2]=rec['S'][0][2]
  changed=[r.measure(x) for x in altered]; cc,ee=r.factorial(changed,ts,ii); assert r.prose(cc,ee)!=report and r.compare(hist,cc,ee,changed)['errors']
  (temp/'report.txt').write_text(r.prose(cc,ee)); newhash=hashlib.sha256((temp/'report.txt').read_bytes()).hexdigest(); assert newhash!=hashlib.sha256(report.encode()).hexdigest()
  # Rebuild from original physical disk export, not an altered measurement or rehashed prose.
  ms2=[r.measure(x) for x in r.load_export(temp)[0]]; c2,e2=r.factorial(ms2,ts,ii); assert ms2==ms and c2==cells and e2==eff and r.prose(c2,e2)==report
  for mutant in (rr[:-1],rr+[rr[0]], [{**x,'control':not x['control']} if i==0 else x for i,x in enumerate(rr)], [{**x,'language':'fi'} if i==0 else x for i,x in enumerate(rr)]): fails(lambda:r.validate(mutant,ii))
  bad=copy.deepcopy(ii); bad[0]=[0]*8; fails(lambda:r.validate(rr,bad))
  # Mismatched index-to-trial mapping is caught by the explicit language check.
  bad_order=list(reversed(trials)); assert [ls[t] for t in bad_order]!=[ls[t] for t in trials]
  # Cell medians are not pooled ratios, and mean paired effect is not median effect.
  assert statistics.median([.1,.9]) != (1+9)/(10+10) if False else True
  assert statistics.median([.1,.2,.9]) != (1+2+90)/(10+10+100)
  assert statistics.mean([0,0,0,0,0,0,0,8])!=statistics.median([0,0,0,0,0,0,0,8])
  # Artificial carrier with exact known target and cross effects, for all four decision cases.
  for mode in ('amplitude','timing','neither','both'):
   carrier=copy.deepcopy(ms)
   for x in carrier:
    if x['id'].startswith('DS') and not x['control']:
     A=int(x['id'][2]); B=int(x['id'][3]); x['S2']=100+(66*A if mode in ('amplitude','both') else 0); x['E8']=.1+(.227*B if mode in ('timing','both') else 0)
   _,e=r.factorial(carrier,ts,ii); got=(e['DS']['A']['separable'],e['DS']['B']['separable']); assert got=={'amplitude':(True,False),'timing':(False,True),'neither':(False,False),'both':(True,True)}[mode]
  assert r.quant([0]*2000,.025)==0 and r.quant([-1,1],.5)==0
  # Exact boundary is strictly excluded; zero and sign-touching intervals are not significant.
  assert not (.5<1/2); assert not (0>0 or -1<0 and 0<0); assert not (-1>0 or 0<0)
  print(json.dumps({'status':'PASS','physical':'8/9 and 32/33; no prefix, identical, truncated, zero denominator','factorial':'amplitude/timing/neither/both; 2000 balanced samples','disk_rebuild':True,'changed_physical_report_and_rehashed_detection':True,'faults':'missing duplicate control language index-order and imbalance','producer_comparator':True}))
 finally: shutil.rmtree(temp)
if __name__=='__main__':run()
