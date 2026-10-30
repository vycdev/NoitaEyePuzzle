import census649 as c,run649 as r
import json,collections,itertools,time,hashlib,subprocess,os,statistics
import numpy as np
c.clock('census_start');assert json.loads((c.D/'PILOT.json').read_text())['pass']; start=time.monotonic()
# Source-closure files pinned by 632, and copied public books.
auth=json.loads((c.ROOT/'results/action_strength_dose_v2_20261030/AUTHENTICATION_621.json').read_text());pins=[]
for x in auth['files']:
 p=c.ROOT/x['destination']; committed=subprocess.check_output(['git','show','50a3a0b0:'+x['destination']],cwd=c.ROOT);assert p.is_file() and p.read_bytes()==committed;pins.append(x['destination'])
assert len(pins)>0
qs=c.load();by={};groups=collections.defaultdict(dict)
for q in qs:
 k=(q['trial'],q['id']);assert k not in by;by[k]=q;groups[q['trial']][q['id']]=q
assert len(groups)==512 and len(by)==2560
for t,g in groups.items():
 assert set(g)==set(c.ARMS)
 assert len({q['source_hash'] for q in g.values()})==1 and len({json.dumps(q['book'],sort_keys=True) for q in g.values()})==1 and len({q['language'] for q in g.values()})==1
 for a,q in g.items():
  assert q['stage']=='confirmation' and q['control']==a.endswith('_NULL') and len(q['S'])==9 and sum(map(len,q['S']))==1027 and q['book']['language']==q['language']
  if not q['control']:
   assert hashlib.sha256(json.dumps(q['pt'],separators=(',',':'),ensure_ascii=False).encode()).hexdigest()==q['source_hash']
   assert hashlib.sha256(json.dumps(q['key'],separators=(',',':'),ensure_ascii=False).encode()).hexdigest()==q['key_hash']
  else:assert q['parent_id']=='R_6_3'
assert collections.Counter(g['K0']['language'] for g in groups.values())=={'en':256,'fi':256}
rows=[];discrepancies=[]
for ix,(t,g) in enumerate(groups.items()):
 for arm in c.ARMS:
  q=g[arm];x=c.measure(q);oracle=r.literal(q)
  if oracle!=(x['support'],x['conflicts'],x['paths']):discrepancies.append([t,arm,'graph',oracle,(x['support'],x['conflicts'],x['paths'])])
  # Independent lag-index order; each opportunity and hit rebuilt directly.
  hit=[];opp=[]
  for lag in range(1,65):
   v=[]
   for aa,bb in itertools.combinations(q['S'],2):
    n=min(len(aa),len(bb));f=0
    while f<n and aa[f]==bb[f]:f+=1
    if 0<f<n and f+lag<n:v.append(int(aa[f+lag]==bb[f+lag]))
   hit.append(sum(v));opp.append(len(v))
  if hit!=x['lag'] or opp!=x['opportunities']:discrepancies.append([t,arm,'lag'])
  decisions=[c.decide(x,z) for z in c.TS]
  for field in ('J','C','J6','C6'):assert decisions[2][field]<=decisions[1][field]<=decisions[0][field]
  rows.append(x)
 if ix%64==0: print('blocks',ix,flush=True)
 if (time.monotonic()-start)>9000:raise TimeoutError('delivery reserve')
(c.G/'rows.json').write_text(json.dumps(rows,sort_keys=True,separators=(',',':'))+'\n')
text,md=r.writer(rows);(c.D/'SUMMARY.json').write_text(text);(c.D/'TABLE.md').write_text(md);summary=json.loads(text);assert summary==r.report(rows) and md==r.markdown(summary)
c.clock('census_recount_complete')
# Detailed losses, joint floor patterns and return observations, including all carrier IDs.
losses=[]
for x in rows:
 for lo,hi in ((23,25),(25,27)):
  dl,dh=c.decide(x,lo),c.decide(x,hi)
  if dl['J'] and not dh['J']:
   losses.append({'trial':x['trial'],'id':x['id'],'language':x['language'],'transition':f'{lo}->{hi}','support':x['support'],'C_lost':dl['C'] and not dh['C'],'failed_floors_at_high':[k for k,v in dh['floors'].items() if not v],'S2':x['S2'],'early':[sum(x['lag'][:4]),sum(x['opportunities'][:4])],'second':[sum(x['lag'][4:8]),sum(x['opportunities'][4:8])]})
(c.G/'losses.json').write_text(json.dumps(losses,sort_keys=True,separators=(',',':'))+'\n')
patterns=collections.Counter((x['id'],x['language'],x['transition'],','.join(x['failed_floors_at_high']),x['C_lost'],x['S2'],tuple(x['early']),tuple(x['second'])) for x in losses)
c.save('LOSS_PATTERNS.json',[dict(id=k[0],language=k[1],transition=k[2],failed_floors=k[3].split(',') if k[3] else [],corner_loss=k[4],S2=k[5],early=list(k[6]),second=list(k[7]),n=v) for k,v in sorted(patterns.items())])
# Matched-block stratified whole-block resampling, same draws for every arm and threshold.
rowmap={(x['trial'],x['id']):x for x in rows};trials=sorted(groups);strata=collections.defaultdict(list)
for i,t in enumerate(trials):
 q=groups[t]['K0'];strata[(q['language'],q['book']['id'])].append(i)
vals=np.zeros((512,5,3,4),dtype=np.int8)
for i,t in enumerate(trials):
 for j,a in enumerate(c.ARMS):
  for k,threshold in enumerate(c.TS):
   d=c.decide(rowmap[t,a],threshold);vals[i,j,k]=[d[x] for x in ('J','C','J6','C6')]
rng=np.random.default_rng(649);boot=np.empty((2000,2,3,4))
for b in range(2000):
 idx=np.concatenate([rng.choice(v,len(v),replace=True) for v in strata.values()]);means=vals[idx].mean(axis=0);boot[b,0]=means[0]-means[2];boot[b,1]=means[0]-means[1]
interval={ref:{str(t):{field:[float(v) for v in np.quantile(boot[:,j,k,m],[.025,.975])] for m,field in enumerate(('J','C','J6','C6'))} for k,t in enumerate(c.TS)} for j,ref in enumerate(('K0','R_6_3_NULL'))}
c.save('BOOTSTRAP.json',{'seed':649,'resamples':2000,'strata':{f'{x[0]}:{x[1]}':len(v) for x,v in strata.items()},'intervals':interval,'interpretation':'pointwise descriptive percentile intervals; shared whole-block draws across arms and thresholds'})
c.clock('bootstrap_complete')
# Compare producer thresholds only after own summary has been written.
expected={'R_6_3':(282,90),'R_6_3_NULL':(337,9),'K0':(239,18),'LF4_TC6':(111,34),'QT_TC6_3':(92,34)}
comparison={a:{'own':[summary['all'][a]['thresholds']['25']['J'],summary['all'][a]['thresholds']['25']['C']],'published':list(v)} for a,v in expected.items()}
for a,v in comparison.items():
 if v['own']!=v['published']:discrepancies.append([a,'published25',v])
c.save('COMPARISON.json',comparison)
# Reproduce sixteen balanced distinct blocks, covering fresh canonical rediscovery and exact null draws.
chosen=[];counts=collections.Counter()
for t in trials:
 lang=groups[t]['K0']['language']
 if counts[lang]<8:chosen.append(t);counts[lang]+=1
 if len(chosen)==16:break
jobs=[{'id':a,'stage':'confirmation','trial':t} for t in chosen for a in ('K0','LF4_TC6','QT_TC6_3','R_6_3')];(c.G/'validation_jobs.json').write_text(json.dumps(jobs)+'\n');env=os.environ.copy();env.update(EDIT_NAMESPACE='632000000',NOITA_DATA_ROOT=str(c.G/'public'))
subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(c.D/'regenerate649.cjs'),str(c.G/'validation_jobs.json'),str(c.G/'validation_packets.jsonl')],env=env,check=True)
originals={}
for line in (c.SRC/'packets.jsonl').open():
 q=json.loads(line)
 if q['trial'] in chosen:originals[q['trial'],q['id']]=q
for line in (c.G/'validation_packets.jsonl').open():
 q=json.loads(line);key=(q['trial'],q['id'])
 if q!=originals.get(key):discrepancies.append([*key,'regeneration'])
 if q['id'] in c.ARMS and c.measure(q)!=rowmap[key]:discrepancies.append([*key,'recount regeneration'])
for t in chosen:
 for arm in ('K0','LF4_TC6','QT_TC6_3','R_6_3'):
  q=groups[t][arm]
  if not all(c.physical(q['key'],p)==s and c.physical(q['key'],s,True)==p for p,s in zip(q['pt'],q['S'])):discrepancies.append([t,arm,'physical'])
  n=originals[t,arm+'_NULL']
  for a,b in zip(q['S'],n['S']):
   if collections.Counter(a)!=collections.Counter(b) or any(b[i]==b[i-1] for i in range(1,len(b))):discrepancies.append([t,arm,'null constraints'])
c.save('VALIDATION.json',{'distinct_blocks':chosen,'languages':dict(counts),'full_regenerated_blocks':16,'regenerated_packet_records':128,'own_arm_rows_recounted':80,'triangle_and_lag_arrays_checked':len(rows),'source_closure_pins':len(pins),'discrepancies':discrepancies,'seconds':time.monotonic()-start,'scope':'canonical passage implementations and source/key factories are shared; 632 slow validation originally only 16 selection blocks; finite null mixing unproved'})
c.clock('validation_complete');print(json.dumps({'seconds':time.monotonic()-start,'discrepancies':discrepancies,'counts':comparison}),flush=True)
