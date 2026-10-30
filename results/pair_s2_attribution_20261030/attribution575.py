import json, pathlib, hashlib, itertools, time, datetime, math, random, sys, statistics
P=pathlib.Path(__file__).resolve().parent; ROOT=P.parent.parent
L6=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane6/results/lf4_core_strength_dose_curve_20261030')
L8=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane8/results/k0_nat_all_books_transfer_completed_20261030')
F=ROOT/'results/lf4_k0_fresh_replication_20261030'; E=ROOT/'results/eye_first_hazard_schema_safe_recount_20261030/generated/projection.json'
N=['E1','W1','E2','W2','E3','W3','E4','W4','E5']; PAIRS=list(itertools.combinations(range(9),2)); MET=['designated_share','largest_share','long_share','concentration']
def load(p): return json.loads(p.read_text())
def lines(p):
 with p.open() as f:return [json.loads(s) for s in f]
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def clock(stage):
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':stage,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'monotonic':time.monotonic()})+'\n')
def role(i,j):
 if j<=2:return 24
 if i>=6:return 20
 if i==4 and j>=6:return 9
 if i>=3:return 5
 return 2
def count(b):
 rows=[]
 for i,j in itertools.combinations(range(len(b)),2):
  a,c=b[i],b[j];n=min(len(a),len(c));d=0
  while d<n and a[d]==c[d]:d+=1
  eligible=0<d<n; h=o=0
  if eligible:
   for pos in range(d+1,min(d+33,n)):
    o+=1;h+=a[pos]==c[pos]
  rows.append({'i':i,'j':j,'pair':N[i]+'-'+N[j], 'eligible':eligible,'lcp':d,'observed':str(d) if d in (2,5,9,20,24) else 'OTHER','role':str(role(i,j)),'hits':h,'opportunities':o})
 H=sum(r['hits'] for r in rows);O=sum(r['opportunities'] for r in rows)
 def part(key):
  ans={}
  for v in (['2','5','9','20','24','OTHER'] if key=='observed' else ['2','5','9','20','24']):
   rr=[r for r in rows if r[key]==v and r['eligible']];h=sum(r['hits'] for r in rr);o=sum(r['opportunities'] for r in rr)
   ans[v]={'pairs':len(rr),'hits':h,'opportunities':o,'share':h/H if H else None,'rate':h/o if o else None}
  return ans
 long=sum(r['hits'] for r in rows if int(r['role'])>=20)
 return {'pairs':rows,'eligible':sum(r['eligible'] for r in rows),'S2':H,'opportunities':O,'rate':H/O if O else None,'designated_share':rows[0]['hits']/H if H else None,'largest_share':max((r['hits'] for r in rows),default=0)/H if H else None,'long_share':long/H if H else None,'concentration':sum((r['hits']/H)**2 for r in rows) if H else None,'observed':part('observed'),'intended':part('role')}
def sources():
 return {'saved_K0':([L8/'generated/main/raw.jsonl'],L8/'generated/main/scores.jsonl','K0'), 'saved_LF4':([L6/'generated/main_packets.jsonl'],L6/'generated/main_scores.jsonl','LF4-TC6'), 'fresh_K0':([F/'generated/k0_pilot.jsonl',F/'generated/k0_main.jsonl'],None,'K0'), 'fresh_LF4':([F/'generated/lf_pilot.jsonl',F/'generated/lf_main.jsonl'],None,'LF4-TC6')}
def inputs():
 fresh=load(F/'generated/rows.json'); out={}
 for name,(paths,score,fam) in sources().items():
  pk=[x for p in paths for x in lines(p) if name!='saved_LF4' or x.get('id')=='TC6']
  sr=(lines(score) if score else fresh[fam]);sr=[x for x in sr if name!='saved_LF4' or x.get('id')=='TC6'];lookup={x['trial']:x for x in sr};assert len(pk)==len(lookup)==(384 if name=='saved_K0' else 32 if name=='saved_LF4' else 64)
  out[name]=[(x,lookup[x['trial']]) for x in pk]
 return out
def record(x,s):
 z=count(x['S']);assert z['S2']==s['S2'] and z['opportunities']==sum(s['opportunities'][:32]),(x['trial'],z['S2'],s['S2']);return {'trial':x['trial'],'language':x['language'],'book':x['book']['id'],'joint':s['joint'],'cohort':x.get('cohort',None),**z}
def controls():
 ex=load(P/'EXPECTED.json');t=count(ex['toy_three']['bodies']);assert [r['hits'] for r in t['pairs']]==ex['toy_three']['pair_hits'];assert [r['opportunities'] for r in t['pairs']]==ex['toy_three']['pair_opportunities']
 for k in ['distinct','ineligible']:
  z=count(ex[k]['bodies']);assert z['S2']==ex[k]['hits'] and z['opportunities']==ex[k]['opportunities'] and z['designated_share'] is None
 assert count(ex['ineligible']['bodies'])['eligible']==0
 z=count(ex['truncation']['bodies']);assert [z['pairs'][0][k] for k in ('lcp','hits','opportunities')]==[1,1,1]
 assert digest(E)=='f1d9db4b9c6799bb8f144a04cd97393dcd6a150eff821bab7104165ae951dc0d';z=count(load(E));assert [z['eligible'],z['S2'],z['opportunities'],z['pairs'][0]['hits'],z['pairs'][0]['opportunities']]==[36,66,1152,18,32]
 old=load(ROOT/'results/eye_occupancy_rise_jackknife_20261030/COUNTS.json')['none']['pairs'];assert all((r['lcp'],r['hits'],r['opportunities'])==(o['divergence'],sum(q['events'] for q in o['bins'][:4]),sum(q['opportunities'] for q in o['bins'][:4])) for r,o in zip(z['pairs'],old))
 assert (z['S2']-z['pairs'][0]['hits'],z['opportunities']-z['pairs'][0]['opportunities'])==(48,1120)
 save(P/'CONTROLS.json',{'status':'PASS','toys':['three pair','all distinct','duplicate/no prefix','truncation','zero denominator'],'eye_556_pair_checks':36,'eye_totals':[66,1152,18,32,48,1120],'fixes':['Corrected hand-written toy BC expected count 3 to 2; one rerun, counter unchanged','Pilot initially addressed compact 570 ROWS lacking opportunities; switched to producer generated/rows.json, which contains original saved opportunities']});clock('controls_pass')
def fixture(spread):
 b=[[0,i+1]+[1000+i*100+k for k in range(32)] for i in range(9)]
 for k in range(12):
  i,j=([(0,1),(2,3),(4,5),(6,7)][k//3] if spread else (0,1));b[j][2+k]=b[i][2+k]
 return b
def pilot(data):
 t=time.monotonic();checked={k:sum(bool(record(x,s)) for x,s in v[:16]) for k,v in data.items()};a=count(fixture(False));b=count(fixture(True));assert a['S2']==b['S2']==12 and a['opportunities']==b['opportunities']==1152
 assert [a['designated_share'],b['designated_share'],a['concentration'],b['concentration']]==[1,.25,1,.25]
 elapsed=time.monotonic()-t;projection=elapsed*sum(map(len,data.values()))/64*2+120;assert projection<7000
 save(P/'PILOT.json',{'status':'PASS','checks_per_set':checked,'fixture_sample_sizes':[384,32,64,64],'fixed_total':12,'designated_shift':.75,'concentration_shift':.75,'no_change':0,'seconds':elapsed,'projection_with_rebuild_and_120s_reserve':projection});clock('pilot_pass')
def quant(vals):
 a=sorted(x for x in vals if x is not None);return [a[max(0,math.ceil(len(a)*p)-1)] for p in (.025,.5,.975)] if a else None
def summarize(rs,eye,bootstrap=True):
 z={'n':len(rs),'eligible_groups':sum(r['S2']>0 for r in rs),'pooled_hits':sum(r['S2'] for r in rs),'pooled_opportunities':sum(r['opportunities'] for r in rs),'metrics':{},'pairs':{},'partitions':{}}
 for m in MET+['rate']:
  vals=[r[m] for r in rs if r[m] is not None];v=eye[m];z['metrics'][m]={'quantiles':quant(vals),'eye_midrank':(sum(x<v for x in vals)+.5*sum(x==v for x in vals))/len(vals) if vals and v is not None else None}
 for i,p in enumerate(PAIRS):
  hits=sum(r['pairs'][i]['hits'] for r in rs);ops=sum(r['pairs'][i]['opportunities'] for r in rs)
  z['pairs'][N[p[0]]+'-'+N[p[1]]]={'hits':hits,'opportunities':ops,'rate':hits/ops if ops else None,'group_hits_quantiles':quant([r['pairs'][i]['hits'] for r in rs]),'group_opportunities_quantiles':quant([r['pairs'][i]['opportunities'] for r in rs]),'group_rate_quantiles':quant([r['pairs'][i]['hits']/r['pairs'][i]['opportunities'] if r['pairs'][i]['opportunities'] else None for r in rs]),'group_share_quantiles':quant([r['pairs'][i]['hits']/r['S2'] if r['S2'] else None for r in rs])}
 for typ in ('observed','intended'):
  z['partitions'][typ]={}
  for key in eye[typ]:
   h=sum(r[typ][key]['hits'] for r in rs);o=sum(r[typ][key]['opportunities'] for r in rs)
   z['partitions'][typ][key]={'hits':h,'opportunities':o,'rate':h/o if o else None,'group_share_quantiles':quant([r[typ][key]['share'] for r in rs]),'group_rate_quantiles':quant([r[typ][key]['rate'] for r in rs])}
 if bootstrap and rs:
  strata={}
  for r in rs:strata.setdefault((r['language'],r['book']),[]).append(r)
  rng=random.Random(57520261030);draws={m:[] for m in MET}
  for _ in range(2000):
   samp=[rng.choice(v) for v in strata.values() for _ in v]
   for m in MET:
    v=[r[m] for r in samp if r[m] is not None]
    if v:draws[m].append(statistics.fmean(v))
  z['bootstrap_mean_share_95']={m:quant(v)[::2] for m,v in draws.items()}
 return z
def compute(data):
 eye=count(load(E));rows={k:[record(x,s) for x,s in v] for k,v in data.items()};summary={}
 for name,rs in rows.items():
  subsets={'all':rs,'joint_selected':[r for r in rs if r['joint'] is True]}
  for lang in sorted(set(r['language'] for r in rs)):subsets['language_'+lang]=[r for r in rs if r['language']==lang]
  for book in sorted(set(r['book'] for r in rs)):subsets['book_'+str(book)]=[r for r in rs if r['book']==book]
  for k,v in list(subsets.items()):
   if k.startswith(('language_','book_')):subsets[k+'_joint_selected']=[r for r in v if r['joint'] is True]
  summary[name]={k:summarize(v,eye,bootstrap=True) for k,v in subsets.items()}
 # matched pairs and paired stratified bootstrap of mean differences
 a={r['trial']:r for r in rows['fresh_K0']};b={r['trial']:r for r in rows['fresh_LF4']};assert a.keys()==b.keys();blocks=[]
 for t in sorted(a):
  x,y=a[t],b[t];assert (x['language'],x['book'])==(y['language'],y['book']);blocks.append({'trial':t,'language':x['language'],'book':x['book'],'difference_K0_minus_LF4':{m:x[m]-y[m] if x[m] is not None and y[m] is not None else None for m in MET}})
 strata={}
 for r in blocks:strata.setdefault((r['language'],r['book']),[]).append(r)
 rng=random.Random(57520261030);bs={m:[] for m in MET}
 for _ in range(2000):
  sample=[rng.choice(v) for v in strata.values() for _ in v]
  for m in MET:
   v=[r['difference_K0_minus_LF4'][m] for r in sample if r['difference_K0_minus_LF4'][m] is not None]
   if v:bs[m].append(statistics.fmean(v))
 changes={}
 for fam in ('K0','LF4'):
  changes[fam]={}
  for m in MET:
   v=eye[m];q1=summary['saved_'+fam]['all']['metrics'][m]['quantiles'];q2=summary['fresh_'+fam]['all']['metrics'][m]['quantiles'];place=lambda q:'below' if v<q[0] else 'above' if v>q[2] else 'inside';changes[fam][m]=[place(q1),place(q2)]
 verdict='ATTRIBUTION_UNSTABLE' if any(x[0]!=x[1] for d in changes.values() for x in d.values()) else 'ATTRIBUTION_MEASURED'
 return {'eye':eye,'groups':rows}, {'sets':summary,'matched_fresh':{'blocks':blocks,'bootstrap_mean_difference_95':{m:quant(v)[::2] for m,v in bs.items()}},'placement_saved_fresh':changes,'verdict':verdict}
def save_outputs(dest,rows,summary):
 def slim(r):
  return {k:v for k,v in r.items() if k not in ('pairs','observed','intended')} | {'pairs':[[p['lcp'],int(p['eligible']),p['hits'],p['opportunities']] for p in r['pairs']]}
 compact={'pair_order':[N[i]+'-'+N[j] for i,j in PAIRS], 'pair_fields':['actual_lcp','eligible','hits','opportunities'], 'eye':slim(rows['eye']), 'groups':{k:[slim(r) for r in v] for k,v in rows['groups'].items()}}
 (dest/'ROWS.json').write_text(json.dumps(compact,sort_keys=True,separators=(',',':'))+'\n')
 for k,v in summary['sets'].items():
  (dest/('SUMMARY_'+k+'.json')).write_text(json.dumps(v,sort_keys=True,separators=(',',':'))+'\n')
 save(dest/'SUMMARY_COMPARISON.json',{k:v for k,v in summary.items() if k!='sets'})
 return ['ROWS.json']+['SUMMARY_'+k+'.json' for k in summary['sets']]+['SUMMARY_COMPARISON.json']
def main():
 clock('before_inputs'); data=inputs();controls();pilot(data);clock('before_main'); t=time.monotonic();rows,summary=compute(data);names=save_outputs(P,rows,summary);clock('main_complete')
 files=[E,ROOT/'results/eye_occupancy_rise_jackknife_20261030/COUNTS.json',F/'ROWS.json',F/'generated/rows.json',F/'JOBS.json',L8/'FREEZE.json',L8/'generated/main/sealed.json',L6/'GENERATED_MANIFEST.json']
 for paths,s,f in sources().values():files.extend(paths);files.extend([s] if s else [])
 manifest=[{'path':str(p),'bytes':p.stat().st_size,'sha256':digest(p)} for p in dict.fromkeys(files)]
 seal=load(L8/'generated/main/sealed.json');assert digest(L8/'generated/main/raw.jsonl')==seal['raw'] and digest(L8/'generated/main/scores.jsonl')==seal['scores']
 lm={x['path']:x for x in load(L6/'GENERATED_MANIFEST.json')['files']}
 for n in ['generated/main_packets.jsonl','generated/main_scores.jsonl']:assert digest(L6/n)==lm[n]['sha256']
 save(P/'INPUTS.json',{'files':manifest,'producer_seals_checked':True});clock('before_rebuild')
 d=P/'generated/rebuild';d.mkdir();rr,ss=compute(inputs());assert save_outputs(d,rr,ss)==names
 for n in names:
  assert json.dumps(load(P/n),sort_keys=True,separators=(',',':'))==json.dumps(load(d/n),sort_keys=True,separators=(',',':'))
 save(P/'REBUILD.json',{'status':'PASS','from':'original packets and saved scores','outputs':names,'comparison':'parsed JSON round-trip and sorted canonical serialization','seconds_main_plus_rebuild':time.monotonic()-t});clock('rebuild_pass')
if __name__=='__main__':main()
