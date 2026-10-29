import os,sys
for k in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[k]='1'
sys.dont_write_bytecode=True
from audit import *
import collections,statistics,subprocess
from scipy import stats
onset=type(sys)('unchanged106');exec(compile(read('results/return_onset_20261029/onset.py'),'unchanged106','exec'),onset.__dict__)
cardpath=L2/'scripts/marathon8b_card_20261029.py';card=type(sys)('unchanged_cardv2');card.__file__=str(cardpath)
read(L2/'results/marathon8b_20261029/FINGERPRINT_CARD_V2.json');exec(compile(read(cardpath),str(cardpath),'exec'),card.__dict__)
IDS=['EX16','LD20','SW4','AS','DL','CF20'];EYES=dict(card.SCALARS,S2=66,C6=32.5091324,E8=15/66,P8=9/29)
OPEN=[24,24,24,5,9,5,20,20,20]

def authenticated(folder,name):
 m=obj(folder/'GENERATED_MANIFEST.json');arr=m.get('files',[]) if isinstance(m,dict) else m
 hits=[x for x in arr if x['path'].endswith('/'+name) or x['path']==name]
 if not hits:raise FileNotFoundError('No original manifest entry: '+str(folder/name))
 x=hits[0];f=folder/'generated'/name
 if not f.exists():raise FileNotFoundError(str(f))
 b=read(f);assert len(b)==x['bytes'] and hashlib.sha256(b).hexdigest()==x['sha256'],str(f)+' authentication failed'
 return b

def bc(S):
 rows=[collections.Counter(s[o:]) for s,o in zip(S,OPEN)];ns=[sum(c.values()) for c in rows];N=sum(ns);pooled=sum(rows,collections.Counter())
 b=83*sum(x*x for x in pooled.values())/N-N
 cross=sum(sum(rows[i][a]*rows[j][a] for a in rows[i].keys()&rows[j].keys())-ns[i]*ns[j]/83 for i in range(9) for j in range(i+1,9))
 return dict(b=b,C6=166*cross/N)

def measure_saved(q):
 p=onset.recount(q['S']);v=bc(q['S']);v.update({k:p[k] for k in ['E8','P8','S2','median_onset']})
 old=q.get('values',{})
 for k in ['S2','C6','b']:
  if k in old:assert abs(v[k]-old[k])<1e-8,(k,q.get('trial'),v[k],old[k])
 return v

def summary(vs):
 n=len(vs)
 def count(f):return sum(f(r) for r in vs)
 return dict(n=n,values={k:dist([r.get(k) for r in vs],eye) for k,eye in EYES.items() if k in vs[0]},
  corner=count(lambda r:r['b']>=110.904 and r['S2']<=66),triple=count(lambda r:r['b']>=110.904 and r['S2']<=66 and r['C6']>=32.509),
  onset_corner=count(lambda r:r['b']>=110.904 and r['S2']<=66 and r['C6']>=32.509 and r['E8'] is not None and r['E8']<=.227))

def saved():
 clock('Stage1 before saved rescreen');groups=collections.defaultdict(list);skips=[];files=[];examples=[];checks=0
 plans=[(L2/'results/marathon8b_20261029',['b_pilot_packets.jsonl','b_main_packets.jsonl','c_checksum_pilot_packets.jsonl','c_checksum_main_packets.jsonl','c_response_pilot_packets.jsonl','c_response_main_packets.jsonl']),
 (L2/'results/marathon10_20261029',['screen_packets.jsonl','confirm_packets.jsonl']),
 (L3/'results/marathon9_20261029',['pilot_packets.jsonl','main_packets.jsonl']),
 (L3/'results/c3_shape_replication_20261029',['main_packets.jsonl']),
 (L2/'results/route_lock_followup_20261029',['default_data_packets.jsonl','pilot_data_packets.jsonl','historical_packets.jsonl','mechanism_packets.jsonl','replay_S01_packets.jsonl','replay_S02_packets.jsonl']),
 (ROOT/'results/s2_full_rejection_20261029',['reference_T_v2_A_packets.jsonl','reference_T_v2_E_packets.jsonl']),
 (ROOT/'results/t01_tracker_followup_20261029',['ablation_pilot_packets.jsonl','ablation_main_packets.jsonl','confirmation_pilot_packets.jsonl','confirmation_packets.jsonl','feature_pilot_packets.jsonl'])]
 with (GEN/'saved_scores.jsonl').open('w') as output:
  for folder,names in plans:
   for name in names:
    try:b=authenticated(folder,name)
    except (FileNotFoundError,AssertionError) as e:skips.append(dict(folder=str(folder),file=name,reason=str(e)));continue
    count=0
    for line in b.splitlines():
     q=json.loads(line)
     if 'S' not in q:continue
     ident=str(q.get('id',q.get('law',q.get('variant','unknown'))))
     if folder.name=='t01_tracker_followup_20261029' and not (ident.startswith('T') or 'tracker'in ident.lower()):continue
     arm=str(q.get('arm',q.get('source','')))
     cohort='/'.join([folder.name,name.removesuffix('_packets.jsonl'),ident]+([arm] if arm else []))
     v=measure_saved(q);groups[cohort].append(v);count+=1;checks+=1
     output.write(json.dumps(dict(cohort=cohort,trial=q.get('trial'),values=v))+'\n')
     if len(examples)<32 and (len(groups[cohort])==1):examples.append(dict(cohort=cohort,trial=q.get('trial'),S=q['S'],values=v))
    files.append(dict(path=str(folder/'generated'/name),packets=count,sha256=hashlib.sha256(b).hexdigest()))
    print(folder.name,name,count,flush=True)
 summaries={k:summary(v) for k,v in groups.items()}
 for z in summaries.values():z['late']=z['values']['E8']['median'] is not None and z['values']['E8']['median']<=.35
 save('SAVED_RESCREEN.json',dict(status='COMPLETE',cohorts=summaries,authenticated_files=files,skipped=skips,packets=checks,late=[k for k,z in summaries.items() if z['late']],scope='Descriptive saved-cohort rescreen; repeated phases separate,never pooled; no new plants or Eye computation. Initial schema inspection hashes later authenticated unchanged.'))
 (GEN/'saved_validation_packets.jsonl').write_text(''.join(json.dumps(q)+'\n' for q in examples));clock('Stage1 saved rescreen checkpoint')
 for k,z in summaries.items():
  e=z['values']['E8'];print(k,z['n'],round(e['median'],4) if e['median'] is not None else None,e['central95'],e.get('Eye',{}).get('inside'),z['corner'],z['triple'],z['onset_corner'],flush=True)

def pilot():
 clock('Stage3 before binding pilot')
 pp=[json.loads(x) for x in authenticated(ROOT/'results/return_onset_20261029','pilot_packets.jsonl').splitlines()]
 aa=[json.loads(x) for x in authenticated(ROOT/'results/return_onset_20261029','fresh_profiles.jsonl').splitlines()]
 baseline=[q['profile']['E8'] for q in aa if q['cohort']=='96_A0'];assert len(baseline)==192 and len(pp)==64
 es=[onset.recount(q['S'])['E8'] for q in pp];test=stats.mannwhitneyu(es,baseline,alternative='less',method='asymptotic',use_continuity=True)
 z=dict(status='PASS' if test.pvalue<.01 else 'TOO WEAK',U=float(test.statistic),p=float(test.pvalue),pilot_E8=dist(es,15/66),baseline_E8=dist(baseline,15/66),saved_pilot='step106 BE4m8,64; exact packets reused',corner_power=dict(n=64,threshold=3,P_ge3_at_p02=float(stats.binom.sf(2,64,.02)),P_ge3_at_p10=float(stats.binom.sf(2,64,.10))))
 save('PILOT.json',z);clock('Stage3 pilot checkpoint');print(json.dumps(z))

def balanced(base,n):
 en=[];fi=[]
 while len(en)<n//2 or len(fi)<n//2:
  a=en if base%9<3 else fi
  if len(a)<n//2:a.append(base)
  base+=1
 return [t for pair in zip(en,fi) for t in pair]

def verify_pins():
 assert hashlib.sha256(read(OUT/'PROTOCOL.json')).hexdigest()==(OUT/'PROTOCOL.sha256').read_text().strip()
 for x in obj(OUT/'PROTOCOL.json')['pins']:
  b=read(x['path']);assert len(b)==x['bytes'] and hashlib.sha256(b).hexdigest()==x['sha256'],x['path']

def node(mode,jobs,name):
 elapsed=clock(name+' before worker');remaining=12600-elapsed-600;assert remaining>0
 src=GEN/(name+'_jobs.json');dst=GEN/(name+'_packets.jsonl');src.write_text(json.dumps(jobs)+'\n')
 env=dict(os.environ,NOITA_DATA_ROOT=str(ROOT),TMPDIR=str(GEN/'tmp'),XDG_CACHE_HOME=str(GEN/'cache'),PYTHONDONTWRITEBYTECODE='1')
 for p in ['tmp','cache']:(GEN/p).mkdir(exist_ok=True)
 with (GEN/(name+'.log')).open('w') as log:
  subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(OUT/'worker.cjs'),mode,str(src),str(dst),str(time.time()+remaining)],env=env,cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,timeout=remaining,check=True)
 z=[json.loads(x) for x in read(dst).splitlines()];clock(name+' worker checkpoint');return z

def commitment():
 clock('Stage2 before implementation commitment');verify_pins()
 inputs=obj(GEN/'preflight.json.IO.json')['files'];inherited={x['path']:x for x in obj(OUT/'PROTOCOL.json')['pins']}
 for x in inputs:
  if x['path'] in inherited:assert x==inherited[x['path']],x['path']
 own=[]
 for n in ['worker.cjs','run.py','audit.py','IDEAS_CATALOG.json','KEY_BITS.json']:
  p=OUT/n;b=read(p);own.append(dict(path=str(p),bytes=len(b),sha256=hashlib.sha256(b).hexdigest()))
 save('IMPLEMENTATION_COMMITMENT.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),inputs=inputs,implementation=own,protocol_sha256=(OUT/'PROTOCOL.sha256').read_text().strip(),new_plants_so_far=0))
 clock('Stage2 implementation committed checkpoint')

def validate():
 clock('Stage2 before encoder validation');verify_pins()
 jobs=[dict(id=id,trial=t,stage='validation',detect=False) for id in IDS for t in balanced(107000000,4)]
 z=node('validate',jobs,'validation');kills={id:[q['KILL'] for q in z if q['id']==id and 'KILL'in q]for id in IDS}
 save('VALIDATION.json',dict(status='PREFLIGHT_COMPLETE',n=len(z),roundtrip_packets=sum('KILL'not in q for q in z),kills={id:a for id,a in kills.items() if a},surviving=[id for id,a in kills.items() if not a],checks='Exact supplied-key enc/dec,range0..82,lengths,all36openingrelations,0doubles;no score-based resampling. Independent rescoring follows screen.'))
 clock('Stage2 encoder validation checkpoint');print(json.dumps(obj(OUT/'VALIDATION.json')))

def scores(packets,name,full=False):
 rows=[]
 for i,q in enumerate(packets):
  s=card.score(q)[0] if full else card.scalars(q['S'],q['H'])[0]
  p=onset.recount(q['S']);s.update({k:p[k]for k in ['E8','P8','S2','median_onset']});s['C6']=q['values']['C6']
  assert s['S2']==q['values']['S2'] and abs(s['b']-q['values']['b'])<1e-8
  s.update({k:q[k]for k in ['id','trial']});s['book']=q.get('book');s['language']=q.get('language');rows.append(s)
  if (i+1)%32==0:clock(name+' scoring checkpoint '+str(i+1))
 (GEN/(name+'_scores.jsonl')).write_text(''.join(json.dumps(r)+'\n'for r in rows));return rows

def stratified(rows):
 z=summary(rows);z['doubles']=sum(r['doubles']for r in rows)
 z['languages']={lang:summary(a) for lang in ['en','fi']if(a:=[r for r in rows if r['language']==lang])}
 z['books']=dict(collections.Counter(str(r['book']['id'])for r in rows));assert z['doubles']==0 and len(z['books'])==9
 return z

def screen():
 clock('Stage4 before screen');verify_pins();assert obj(OUT/'PILOT.json')['status']=='PASS'
 ids=obj(OUT/'VALIDATION.json')['surviving'];jobs=[dict(id=id,trial=t,stage='screen',detect=True)for id in ids for t in balanced(107100000,64)]
 ps=node('batch',jobs,'screen');ss=scores(ps,'screen');cells={id:stratified([r for r in ss if r['id']==id])for id in ids};bits=obj(OUT/'KEY_BITS.json')
 eligible=[]
 for id,z in cells.items():
  z['eligible']=z['triple']>=3 or(z['corner']>=3 and z['values']['E8']['Eye']['inside']);z['key_bits']=bits[id]
  if z['eligible']:eligible.append(id)
 chosen=sorted(eligible,key=lambda id:(0 if cells[id]['triple']>=3 else 1,-cells[id]['onset_corner'],bits[id]['mean'],IDS.index(id)))
 reading='NONE'if all(z['corner']<=2 for z in cells.values()) and not any(z['values']['E8']['Eye']['inside']for z in cells.values())else'WEAK'
 save('SCREEN.json',dict(status='COMPLETE',cells=cells,eligible=eligible,promoted=chosen[0]if chosen else None,provisional_reading=reading,structure='Full structure scored on8paired null originals/encoder;128fresh full card only if promoted.'))
 clock('Stage4 screen checkpoint');print(json.dumps({id:{k:z[k]for k in ['corner','triple','onset_corner','eligible']}for id,z in cells.items()}),flush=True)

def nulls():
 clock('Stage4 before matched null controls');ps=[json.loads(x)for x in read(GEN/'screen_packets.jsonl').splitlines()];pairs=[]
 for id in obj(OUT/'VALIDATION.json')['surviving']:pairs.extend([p for p in ps if p['id']==id][:8])
 if(GEN/'confirm_packets.jsonl').exists():pairs.extend([json.loads(x)for x in read(GEN/'confirm_packets.jsonl').splitlines()][:16])
 qs=node('null',[dict(packet=p,trial=107300000+i)for i,p in enumerate(pairs)],'matched_null');a=scores(pairs,'null_originals',True);b=scores(qs,'matched_null',True)
 z={}
 for id in IDS:
  ix=[i for i,p in enumerate(pairs)if p['id']==id]
  if not ix:continue
  z[id]=dict(n=len(ix),original=card.summarize([a[i]for i in ix]),null=card.summarize([b[i]for i in ix]),changed=dist([qs[i]['changed']for i in ix]),frozen=dist([qs[i]['frozen_positions']for i in ix]),rejections=sum(sum(qs[i]['rejections'])for i in ix))
 save('MATCHED_NULLS.json',dict(status='COMPLETE',cells=z,packets=len(qs),all_blocks_exact=all(q['all_blocks_exact']for q in qs),all_histograms_exact=all(q['all_histograms_exact']for q in qs),rule=obj(OUT/'PROTOCOL.json')['matched_null'],interpretation='Strong conditional diagnostic,preserves every originaldetected block and canretain structure. No change to frozenLEAD gate; no unreadabletextclaim fromlanguageanalysis.'))
 clock('Stage4 matched null checkpoint')

def confirm():
 clock('Stage4 before confirmation decision');s=obj(OUT/'SCREEN.json');id=s['promoted']
 if not id:
  save('CONFIRM.json',dict(status='NOT_RUN',reason='No encoder meets frozen promotion threshold',reading=s['provisional_reading']));clock('Stage4 no confirmation checkpoint');return
 ps=node('batch',[dict(id=id,trial=t,stage='confirm',detect=True)for t in balanced(107200000,128)],'confirm');ss=scores(ps,'confirm',True);z=stratified(ss);c=card.summarize(ss)
 joint=c['pass']and z['values']['S2']['Eye']['inside'];lead=z['triple']>=4 and z['values']['E8']['Eye']['inside']and joint
 lobo={}
 for book in sorted(z['books']):
  rr=[r for r in ss if str(r['book']['id'])!=book];v=summary(rr);v['b_upper_add_one']=(1+sum(r['b']>=EYES['b']for r in rr))/(len(rr)+1);lobo[book]=v
 perlanguage={lang:card.summarize([r for r in ss if r['language']==lang])for lang in ['en','fi']}
 save('CONFIRM.json',dict(status='COMPLETE',encoder=id,summary=z,card_v2=c,JOINT=bool(joint),reading='LEAD'if lead else'WEAK',LOBO=lobo,per_language_full_card=perlanguage))
 clock('Stage4 confirmation checkpoint');print(json.dumps(dict(encoder=id,triple=z['triple'],onset_corner=z['onset_corner'],JOINT=joint,reading='LEAD'if lead else'WEAK')),flush=True)

if __name__=='__main__':globals()[sys.argv[1]]()
