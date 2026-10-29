#!/Users/vycdev/eyeloop/venv/bin/python
"""Post-closure comparison and supplementary state audit; never edits sealed outputs."""
import collections, itertools, json, pathlib, subprocess, time
import rebuild as b
R=b.ROOT; OLD=b.OLD; G=b.GEN
qs=b.load_packets(); rows=[json.loads(s) for s in (G/'pairs.jsonl').read_text().splitlines()]; ws=[json.loads(s) for s in (G/'witnesses.jsonl').read_text().splitlines()]; lookup={(q['trial'],q['id']):q for q in qs}; pairs={(r['trial'],r['arm'],r['i'],r['j']):r for r in rows}; seal=json.loads((R/'CLOSED_SEAL.json').read_text());assert all(b.sha(G/n)==x for n,x in seal['files'].items())
# Every committed historical compact artifact authenticated against completed historical commit.
paths=['MAIN_AGGREGATE.json','MAIN_INDEPENDENT_AGGREGATE.json','MAIN_DISCORDANCE.json','MAIN_WITNESSES.json','MAIN_VALIDATION.json','POSTSEAL_AUDIT.json']; pins={}
for name in paths:
 file=OLD/name;raw=subprocess.check_output(['git','-C',str(OLD),'show','75b25b6c:results/fixed_arm_long_return_census_20261029/'+name]);assert file.read_bytes()==raw,name;pins[name]=b.sha(file)
pins['generated/main285_pairs.jsonl']=b.sha(OLD/'generated/main285_pairs.jsonl');oldseal=json.loads((OLD/'MAIN_CLOSED_SEAL.json').read_text());assert pins['generated/main285_pairs.jsonl']=={x:oldseal['records'][x] for x in ('bytes','sha256')}
oldrows=[json.loads(s) for s in (OLD/'generated/main285_pairs.jsonl').read_text().splitlines()];assert len(oldrows)==len(rows)
# New d24_eligible is a deliberate extra field; everything else must agree.
rowdiff=[]
for i,(new,old) in enumerate(zip(rows,oldrows)):
 diff=b.compare(old,new);rowdiff.extend({'row':i,**x} for x in diff)
oldagg=json.loads((OLD/'MAIN_AGGREGATE.json').read_text());newagg=json.loads((R/'AGGREGATE.json').read_text());aggdiff=[]
for a in b.ARMS:
 for lang in ('all','en','fi'):
  aggdiff.extend({'arm':a,'language':lang,**x} for x in b.compare(oldagg[a][lang],newagg[a][lang]))
newextra=['d24_eligible_pairs','exact13_groups','longer_groups'];oldind=json.loads((OLD/'MAIN_INDEPENDENT_AGGREGATE.json').read_text())['summary'];computed={}
for a in b.ARMS:
 computed[a]={}
 for lang in ('all','en','fi'):
  grouped=collections.defaultdict(list)
  for r in rows:
   if r['arm']==a and (lang=='all' or r['language']==lang):grouped[r['trial']].append(r)
  out={'exact13_groups':0,'longer_groups':0,'strict24_groups':0,'extended_groups':0,'Lmax_hist':collections.Counter(),'N4_hist':collections.Counter(),'N8_hist':collections.Counter(),'group_RF':[]}
  for rs in grouped.values():
   ls=[n for r in rs for _,n in r.get('runs',[])];mx=max(ls,default=0);out['exact13_groups']+=mx==13;out['longer_groups']+=mx>13;out['strict24_groups']+=any(r.get('strict24',False) for r in rs);out['extended_groups']+=any(r.get('extended',False) for r in rs);out['Lmax_hist'][str(mx)]+=1;out['N4_hist'][str(sum(x>=4 for x in ls))]+=1;out['N8_hist'][str(sum(x>=8 for x in ls))]+=1;out['group_RF'].append(sum(x for x in ls if x>=2)/sum(ls) if sum(ls) else None)
  computed[a][lang]=out
inddiff=b.compare(oldind,computed); olddisc=json.loads((OLD/'MAIN_DISCORDANCE.json').read_text()); newdisc=json.loads((R/'DISCORDANCE.json').read_text());translate={'arm0_control0':'neither','arm0_control1':'control_only','arm1_control0':'candidate_only','arm1_control1':'both'};dd=[]
for a in olddisc:
 for e in olddisc[a]:dd+=b.compare(olddisc[a][e],{k:newdisc[a][e][v] for k,v in translate.items()},a+'/'+e)
# Full pre-guard location chart and operation labels retained for every witness comparison.
def traces(q,body):
 k=q['key'];arm=q['id'];reads=k['read'];A=len(reads);base=b.inverse(k['deck']);act=[b.inverse(x) for x in k['actions']];history=[A]*12 if arm=='SR12' else []; deck=base[:];prev=None;spare=min(set(range(83))-set(reads));out=[];cache={}
 for a,c in zip(q['pt'][body],q['S'][body]):
  if arm=='TB3':loc=deck[:]
  elif arm=='RP16':
   loc=base[:]
   for z in history:loc=[act[z][p] for p in loc]
  elif arm=='FA16':
   alpha=1; beta=0
   for z in history:beta=(beta+alpha*k['beta'][z])%83;alpha=alpha*k['alpha'][z]%83
   loc=[(p-beta)*pow(alpha,-1,83)%83 for p in base]
  else:
   z=sum(h*(1<<i) for i,h in enumerate(history))%83
   if z not in cache:cache[z]=b.chart(k,z)
   loc=[cache[z][p] for p in base]
  op=[prev is not None and loc[prev] in reads,None]
  if op[0]:op[1]=loc.index(spare)
  out.append({'h':history[:],'prev':prev,'op':op,'chart':loc[:]})
  if op[0]:loc[prev],loc[op[1]]=loc[op[1]],loc[prev]
  assert loc[c]==reads[a];prev=c
  if arm=='TB3':deck=[act[a][p] for p in deck]
  else:history=(history+[a])[-(12 if arm=='SR12' else 16):]
 return out
cache={};neww=[]
for w in ws:
 q=lookup[w['trial'],w['arm']];i,j=w['pair'];r=pairs[w['trial'],w['arm'],i,j];d=r['d'];start=w['start'];n=w['length']
 for body in (i,j):
  key=(w['trial'],w['arm'],body)
  if key not in cache:cache[key]=traces(q,body)
 x,y=cache[w['trial'],w['arm'],i],cache[w['trial'],w['arm'],j];end=min(len(x),len(y));align=lambda key:next((t for t in range(d+1,end) if x[t][key]==y[t][key]),None)
 neww.append({'trial':w['trial'],'arm':w['arm'],'pair':w['pair'],'first_mismatch':d,'start':start,'length':n,'mask':r['mask'],'plaintext_agreement':[v['plaintext_equal'] for v in w['through']],'history_at_start':[x[start]['h'],y[start]['h']],'previous_at_start':[x[start]['prev'],y[start]['prev']],'guard_at_start':[x[start]['op'],y[start]['op']],'provisional_chart_equal_at_start':x[start]['chart']==y[start]['chart'],'first_history_alignment':align('h'),'first_previous_alignment':align('prev'),'first_guard_operation_alignment':align('op')})
oldw=json.loads((OLD/'MAIN_WITNESSES.json').read_text());wdiff=b.compare(oldw,neww)
# Direct matched source and common key material checks.
for t in set(q['trial'] for q in qs):
 g=[q for q in qs if q['trial']==t];assert all(q['pt']==g[0]['pt'] for q in g);keys=['deck','read','S','actions','pairs','attempts','favorites','regionF','regionN','shuffleCross']
 assert all(all(q['key'][k]==g[0]['key'][k] for k in keys) for q in g)
counts=collections.defaultdict(lambda:collections.Counter())
for w in ws:
 z=counts[w['arm']];z['runs']+=1;z['plaintext_all']+=all(x['plaintext_equal'] for x in w['through']);z['fifo_at_onset']+=w['through'][0]['fifo_equal'];z['previous_at_onset']+=w['through'][0]['previous_equal'];z['guard_flag_at_onset']+=w['through'][0]['guard_equal'];z['full_at_onset']+=w['through'][0]['full_state_equal'];z['full_throughout']+=all(x['full_state_equal'] for x in w['through'])
for w in neww:counts[w['arm']]['guard_operation_at_onset']+=w['guard_at_start'][0]==w['guard_at_start'][1]
result={'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'historical_pins':pins,'row_difference_counts':dict(collections.Counter((x['kind']+':'+x['path']) for x in rowdiff)),'row_differences_examples':rowdiff[:5],'aggregate_difference_counts':dict(collections.Counter(x['kind']+':'+x['path'] for x in aggdiff)),'aggregate_difference_examples':aggdiff[:8],'independent_table_differences':inddiff,'discordance_differences':dd,'witness_differences':wdiff,'state_counts':counts,'source_and_base_key_group_comparisons':64,'historical_validation':json.loads((OLD/'MAIN_VALIDATION.json').read_text()),'historical_postseal_audit':json.loads((OLD/'POSTSEAL_AUDIT.json').read_text()),'historical_exclusive_group_max_summary':computed}
b.dump(R/'COMPARISON.json',result);b.write_jsonl(G/'historical_comparable_witnesses.jsonl',neww);print('row diffs',len(rowdiff),'aggregate diffs',len(aggdiff),'independent diffs',len(inddiff),'discordance diffs',len(dd),'witness diffs',len(wdiff),'state',dict(counts))
