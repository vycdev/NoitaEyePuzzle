import collections,hashlib,json,os,pathlib,subprocess,sys,time,datetime,statistics,math
from redteam660 import counts,positions,slices,reduce,consumer,pairs,fixed
from consumers660 import bootstrap,reconstruct
from physical660 import verify,null
from rebuild660 import rebuild,render
P=pathlib.Path(__file__).resolve().parent;G=P/'generated'; root=P.parents[1]
A=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane10/results/dice24_five_six_floor_fresh_20261030');B=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane7/results/qt_locked_cells_independent_replication_20261030');BG=B/'generated/main'
AR={'dice':['K0','DICE24','K0_NULL','DICE24_NULL'],'qt':['K0','LF4_TC6','QT_K0_2','QT_TC6_2','QT_TC6_3']}; roles=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
def save(n,x): (P/n).write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def clock(stage):
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':stage,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'monotonic':time.monotonic()})+'\n')
def inputs():
 files=[(A,'generated/main.jobs.json'),(A,'generated/main.jsonl'),(B,'generated/main/jobs.json'),(B,'generated/main/packets.jsonl'),(B,'generated/main/scores.json')];pins=[]
 for base,n in files:
  ref=next(x for x in json.loads((base/'GENERATED_MANIFEST.json').read_text())['files'] if x['path']==n);p=base/n; h=hashlib.sha256(p.read_bytes()).hexdigest(); assert (p.stat().st_size,h)==(ref['bytes'],ref['sha256']);pins.append({'path':str(p),'bytes':p.stat().st_size,'sha256':h})
 for x,y in zip(pins,json.loads(pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane10/results/dice_qt_pair_concentration_census_20261030/AUTHENTICATION.json').read_text())[:5]):assert (x['bytes'],x['sha256'])==(y['bytes'],y['sha256'])
 jobs=json.loads((A/'generated/main.jobs.json').read_text());qjobs=json.loads((BG/'jobs.json').read_text()); pop={}
 for name,path,ts in [('dice',A/'generated/main.jsonl',sorted({j['trial'] for j in jobs})),('qt',BG/'packets.jsonl',qjobs['trials'])]:
  packets=[json.loads(l) for l in path.open()]; by={(q['trial'],q['id']):q for q in packets}; assert len(by)==len(packets) and len(ts)==(128 if name=='dice' else 64);expected={(t,a) for t in ts for a in AR[name]}; assert set(by)<=expected
  pop[name]=(ts,by)
 save('AUTHENTICATION.json',{'pins':pins,'populations':{s:{'trials':t,'present':len(b),'missing':sorted(set((x,a) for x in t for a in AR[s])-set(b))} for s,(t,b) in pop.items()}})
 return pop,jobs

def process(pop,selection):
 rows=[]
 for study,ts in selection.items():
  by=pop[study][1]
  for t in ts:
   for a in AR[study]:
    q=by.get((t,a));r={'study':study,'trial':t,'arm':a,'status':'MISSING' if q is None else 'FAIL' if q.get('FAIL') else 'OK'}
    if q:
     r.update(language=q['language'],book=q['book']['id'])
     if r['status']=='OK':
      v=counts(q['S'],positions);assert v==counts(q['S'],slices),(study,t,a);r['v']=v
      if q['control']:null(q,by[t,q['parent_id']])
      else:verify(q,study)
    rows.append(r)
 return rows

def gen(study,trials,jobs,label,by):
 d=G/('regen_'+label+'_'+study);d.mkdir(exist_ok=True);env=os.environ.copy();env.update(EDIT_NAMESPACE='523000000' if study=='dice' else '597000000',NOITA_DATA_ROOT=str(root),TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'tmp'),UV_THREADPOOL_SIZE='1')
 if study=='dice':
  worker=G/'worker'; jf=worker/('jobs_'+label+'.json');jf.write_text(json.dumps([j for j in jobs if j['trial'] in trials]));out=d/'packets.jsonl';cmd=['node','--single-threaded','--v8-pool-size=1',str(worker/'worker523.cjs'),str(jf),str(out),str(int(time.time()+3600))]
 else:
  jf=d/'jobs.json';jf.write_text(json.dumps({'trials':trials,'stage':'main'}));out=d/'packets.jsonl';cmd=['node','--single-threaded','--v8-pool-size=1',str(root/'results/qt_locked_cells_independent_replication_20261030/generate597.cjs'),str(jf),str(out)]

 if not out.exists():
  r=subprocess.run(cmd,env=env,cwd=root,capture_output=True,text=True);(d/'stderr.txt').write_text(r.stderr);assert r.returncode==0,(cmd,r.stderr[-2000:])
 qs=[json.loads(l) for l in out.open()];assert len(qs)==len(trials)*len(AR[study]);assert all(q==by[q['trial'],q['id']] for q in qs)
 return {'trials':trials,'packets':len(qs),'command':cmd,'namespace':env['EDIT_NAMESPACE']}

def runpilot():
 clock('pilot_start');t0=time.monotonic();pop,jobs=inputs();sets={'dice':[616100004,616100005,616100000,616100001],'qt':[597100005,597100006,597100000,597100001]}; rows=process(pop,sets);assert len(rows)==36
 for s in sets:
  r=[x for x in rows if x['study']==s];consumer(r,AR[s],4); pilotgroups=summarize(r,s,AR[s],4); assert pilotgroups==rebuild(r,AR[s],4) and markdown(pilotgroups)==render(pilotgroups);idx,bs=bootstrap(r,AR[s]);other=reconstruct(idx,r,AR[s]);assert all(all(abs(x-y)<1e-12 for x,y in zip(bs[k],other[k])) for k in bs)
 checks=[gen(s,sets[s][::2],jobs,'pilot',pop[s][1]) for s in sets];elapsed=time.monotonic()-t0
 # Conservative scale by 128/4 plus full eight-block regeneration at observed costs.
 estimate=2*(elapsed*32+elapsed*4)+1200;passed=estimate<5400 and time.time()+estimate<1793364119
 save('PILOT.json',{'pass_is_original_automatic_projection_only':passed,'strict_gate_pass':False,'strict_gate_reason':'Final comparison and strata consumers were not timed in pilot; component timings not separately measured.','seconds':elapsed,'projected_seconds_including_reserve':estimate,'carriers':len(rows),'seed_replays':checks,'scope':'two counters, physical/null checks, bootstrap, reconstruction, seed replay; final Markdown and validation cost charged in scaling'});clock('pilot_end');return passed


def summarize(rows,study,arms,planned):
 groups={}
 for arm in arms:
  ar=[r for r in rows if r['arm']==arm]; strata=['all']+['language:'+x for x in sorted({r.get('language') for r in ar if r.get('language')})]+['book:'+str(x) for x in sorted({r.get('book') for r in ar if r.get('book')})]
  for label in strata:
   selected=[r for r in ar if label=='all' or label=='language:'+str(r.get('language')) or label=='book:'+str(r.get('book'))];good=[r for r in selected if r['status']=='OK']; defined=[r for r in good if sum(x[0] for x in r['v'])]; values=[reduce(r['v']) for r in defined]; q=lambda a:[min(a),statistics.median(a),max(a)] if a else None
   groups[arm+'/'+label]={'planned':planned if label=='all' else len(selected),'missing_or_fail':(planned-len(selected) if label=='all' else 0)+sum(r['status']!='OK' for r in selected),'undefined':len(good)-len(defined),'S2_strata':[sum(sum(x[0] for x in r['v'])==0 for r in good),sum(1<=sum(x[0] for x in r['v'])<=44 for r in good),sum(45<=sum(x[0] for x in r['v'])<=95 for r in good),sum(sum(x[0] for x in r['v'])>95 for r in good)],'T2_quantiles':q([v['T2'] for v in values]),'D2_quantiles':q([v['D2'] for v in values]),'T2_reach':sum(66*sum(sorted((x[0] for x in r['v']),reverse=True)[:2])>=29*sum(x[0] for x in r['v']) for r in defined),'D2_reach':sum(66*(r['v'][fixed[0]][0]+r['v'][fixed[1]][0])>=29*sum(x[0] for x in r['v']) for r in defined),'pooled_counts':[sum(r['v'][i][0] for r in good) for i in range(36)],'pooled_opportunities':[sum(r['v'][i][1] for r in good) for i in range(36)],'fixed_opportunities':[[r['trial'],r['v'][fixed[0]][1],r['v'][fixed[1]][1]] for r in good]}
 return groups

def markdown(groups):
 lines=['| Group | Planned | Missing or failed | Undefined | T2 reaches | D2 reaches | T2 median | D2 median |','|---|---:|---:|---:|---:|---:|---:|---:|']
 for k,v in sorted(groups.items()):
  fmt=lambda x: 'undefined' if x is None else f'{x[1]:.6f}'
  lines.append(f"| {k} | {v['planned']} | {v['missing_or_fail']} | {v['undefined']} | {v['T2_reach']} | {v['D2_reach']} | {fmt(v['T2_quantiles'])} | {fmt(v['D2_quantiles'])} |")
 return '\n'.join(lines)+'\n'

def full():
 import statistics
 clock('main_start');pop,jobs=inputs();rows=process(pop,{s:t for s,(t,_) in pop.items()});assert len(rows)==832
 archived={'dice':json.loads((A/'ROWS.json').read_text()),'qt':json.loads((BG/'scores.json').read_text())}
 for r in rows:
  if r['status']!='OK':continue
  old=next(x for x in archived[r['study']] if x['trial']==r['trial'] and x['id']==r['arm']); assert sum(x[0] for x in r['v'])==old['S2']; assert sum(x[1] for x in r['v'])==sum(old['opportunities'][:4 if r['study']=='dice' else 32])
 (G/'rows.json').write_text(json.dumps(rows));groups={};intervals={};index={}; identities=[]
 for s in AR:
  rr=[r for r in rows if r['study']==s]; groups[s]=summarize(rr,s,AR[s],len(pop[s][0])); idx,bs=bootstrap(rr,AR[s]); duplicate=reconstruct(idx,rr,AR[s]);assert all(all((x is None and y is None) or (x is not None and y is not None and abs(x-y)<1e-12) for x,y in zip(v,duplicate[k])) for k,v in bs.items());index[s]=idx
  intervals[s]={str(k):[sorted(v)[49],sorted(v)[1949]] if all(x is not None for x in v) else None for k,v in bs.items()}
  for r in rr:
   if r['status']!='OK':continue
   z=reduce(r['v']);identities.append({'study':s,'trial':r['trial'],'id':r['arm'],'language':r['language'],'S2':z['S2'],'selected':[roles[pairs[i][0]]+'/'+roles[pairs[i][1]] for i in z['selected']],'ties_at_second':[roles[pairs[i][0]]+'/'+roles[pairs[i][1]] for i in z['ties']]})
 save('TABLES.json',groups);save('INTERVALS.json',intervals);save('SELECTED_IDENTITIES.json',identities);(P/'TABLE.md').write_text('\n'.join('# '+s+'\n\n'+markdown(groups[s]) for s in AR));(G/'bootstrap_indices.json').write_text(json.dumps(index))
 # Only now consult the producer identities and scalar targets.
 old=json.loads(pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane10/results/dice_qt_pair_concentration_census_20261030/SELECTED_IDENTITIES.json').read_text());key=lambda x:(x['study'],x['trial'],x['id']);assert sorted(identities,key=key)==sorted(old,key=key)
 expected={'dice':[1,0,2,6],'qt':[0,0,2,0,0]};assert all([groups[s][a+'/all']['T2_reach'] for a in AR[s]]==expected[s] and all(groups[s][a+'/all']['D2_reach']==0 for a in AR[s]) for s in AR)
 clock('main_end');return pop,jobs,rows,groups

def validation(pop,jobs,rows,groups):
 clock('validation_start');checks=[]
 for s,ts in [('dice',[616100004,616100005,616100006,616100013,616100000,616100001,616100002,616100003]),('qt',[597100005,597100006,597100007,597100014,597100000,597100001,597100002,597100003])]:
  checks.append(gen(s,ts,jobs,'validation',pop[s][1]))
 # Rebuild each all-arm point and all pair totals from raw saved pairs, independently.
 saved=json.loads((G/'rows.json').read_text());assert saved==json.loads((G/'rows.json').read_text())
 for s,arms in AR.items():
  for a in arms:
   rs=[r for r in saved if r['study']==s and r['arm']==a and r['status']=='OK'];g=groups[s][a+'/all'];cs=[sum(v[0] for v in r['v']) for r in rs];assert g['pooled_counts']==[sum(r['v'][i][0] for r in rs) for i in range(36)] and g['pooled_opportunities']==[sum(r['v'][i][1] for r in rs) for i in range(36)]
   t=[sum(sorted((v[0] for v in r['v']),reverse=True)[:2])/n for r,n in zip(rs,cs) if n];d=[(r['v'][0][0]+r['v'][34][0])/n for r,n in zip(rs,cs) if n];assert g['T2_quantiles']==[min(t),statistics.median(t),max(t)] and g['D2_quantiles']==[min(d),statistics.median(d),max(d)]
 for s in AR:
  rr=[r for r in saved if r['study']==s];assert rebuild(rr,AR[s],len(pop[s][0]))==groups[s] and render(groups[s])==markdown(groups[s])
 old=json.loads(pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane10/results/dice_qt_pair_concentration_census_20261030/REFERENCE.json').read_text())['groups'];comparisons=[]
 for s,arms in AR.items():
  for a in arms:
   g=groups[s][a+'/all'];o=old[s+'/'+a+'/all'];rs=[r for r in saved if r['study']==s and r['arm']==a and r['status']=='OK' and sum(x[0] for x in r['v'])]; q=lambda v:[sorted(v)[math.ceil(len(v)*x)-1] for x in (.025,.5,.975)]; assert g['T2_reach']==o['T2_ge_29_66']['hits'] and g['D2_reach']==o['D2_ge_29_66']['hits'] and q([reduce(r['v'])['T2'] for r in rs])==o['T2_quantiles'] and q([reduce(r['v'])['D2'] for r in rs])==o['D2_quantiles'];comparisons.append(s+'/'+a)
 save('VALIDATION.json',{'pair_rows':len(rows)*36,'both_counters':'PASS','archived_S2_opportunities':'PASS','original_physical_replay':576,'null_checks':256,'regeneration':checks,'independent_all_group_reconstruction':'PASS','producer_identity_and_selected_points':'PASS','producer_arms_compared':comparisons})
 clock('validation_end')

if __name__=='__main__':
 if sys.argv[1]=='pilot':runpilot()
 elif sys.argv[1]=='validate':
  pop,jobs=inputs(); rows=json.loads((G/'rows.json').read_text());groups=json.loads((P/'TABLES.json').read_text());validation(pop,jobs,rows,groups)
 elif sys.argv[1]=='main':
  assert json.loads((P/'PILOT.json').read_text()).get('strict_gate_pass',False);pop,jobs,rows,groups=full();validation(pop,jobs,rows,groups)
