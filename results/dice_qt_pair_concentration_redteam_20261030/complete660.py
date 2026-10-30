"""Continuation: explicitly aligned planned blocks, complete instrument and timed rerun."""
import collections,datetime,hashlib,itertools,json,math,pathlib,statistics,sys,time,subprocess,os
from redteam660 import counts,positions,slices,reduce,vec,fixed,controls
from consumers660 import bootstrap,reconstruct
from physical660 import verify,null
from rebuild660 import rebuild,render
from pipeline660 import P,G,AR,A,B,BG,roles,pairs,inputs,gen,summarize,markdown,root

def save(name,obj):
 (P/name).write_text(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n')
def stamp(stage):
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':stage,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'monotonic':time.monotonic()})+'\n')
def align(plan,rows,arms):
 # Planned trial, language, book are explicit even when all arms are absent.
 by={(r['trial'],r['arm']):r for r in rows};assert len(by)==len(rows)
 assert set(by)<=set((t,a) for t,l,b in plan for a in arms)
 return [by.get((t,a),{'trial':t,'arm':a,'language':l,'book':b,'status':'MISSING','v':None}) for t,l,b in plan for a in arms]
def stats(rows,arms,n,draws=2000):
 groups=summarize(rows,'',arms,n);assert groups==rebuild(rows,arms,n);md=markdown(groups);assert md==render(groups)
 ix,bs=bootstrap(rows,arms,draws);other=reconstruct(ix,rows,arms)
 for k,v in bs.items():
  assert all((x is None and y is None) or (x is not None and y is not None and abs(x-y)<1e-12) for x,y in zip(v,other[k])),k
 interval={str(k):{'undefined_draws':sum(x is None for x in v),'ci95':None if any(x is None for x in v) or not v else [sorted(v)[math.ceil(len(v)*.025)-1],sorted(v)[math.ceil(len(v)*.975)-1]]} for k,v in bs.items()}
 return groups,md,ix,interval

def strata(rows):
 out={}
 for arm in sorted({r['arm'] for r in rows}):
  valid=[r for r in rows if r['arm']==arm and r['status']=='OK'];
  for label,lo,hi in [('0',0,0),('1-44',1,44),('45-95',45,95),('>95',96,10**9)]:
   z=[reduce(r['v']) for r in valid if lo<=sum(x[0] for x in r['v'])<=hi]
   def q(k):
    x=sorted(r[k] for r in z if r[k] is not None);return [x[math.ceil(len(x)*p)-1] for p in (.025,.5,.975)] if x else None
   out[arm+'/'+label]={'n':len(z),'undefined':sum(x['T2'] is None for x in z),'T2_quantiles':q('T2'),'D2_quantiles':q('D2')}
 return out

def pair_compare(rows):
 src=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane10/results/dice_qt_pair_concentration_census_20261030');entry=next(x for x in json.loads((src/'GENERATED_MANIFEST.json').read_text())['files'] if x['path']=='generated/rows.json');raw=(src/'generated/rows.json').read_bytes();assert len(raw)==entry['bytes'] and hashlib.sha256(raw).hexdigest()==entry['sha256'];old={(x['study'],x['trial'],x['id']):x for x in json.loads(raw)}
 for r in rows:
  p=old[r['study'],r['trial'],r['arm']];z=reduce(r['v']);assert [list(x) for x in r['v']]==p['pairs'] and all(z[k]==p[k] for k in ('S2','T2','D2','selected')) and z['ties']==p['ties_at_second'],(r['study'],r['trial'],r['arm'])
 return len(rows)*36

def control_stage():
 stamp('complete_controls_start'); controls();result={}
 for s,n in [('dice',128),('qt',64)]:
  arms=AR[s];c=[0]*36;c[fixed[0]]=18;c[fixed[1]]=11;c[1]=37;v=[0]*36;v[fixed[0]]=18;v[fixed[1]]=11
  for i,x in zip((i for i in range(36) if i not in fixed),[2]*3+[1]*31):v[i]=x
  plan=[(i,'en' if i%2 else 'fi',i%8) for i in range(n)];rows=[{'trial':i,'arm':a,'language':l,'book':b,'status':'OK','v':vec(c if i%2 and a==arms[0] else v)} for i,l,b in plan for a in arms]
  aligned=align(plan,rows,arms);groups,md,ix,ints=stats(aligned,arms,n);key=str((arms[0],arms[1],'T2'));assert groups[arms[0]+'/all']['T2_quantiles']==[29/66,42/66,55/66] and groups[arms[0]+'/all']['D2_quantiles']==[29/66]*3 and groups[arms[0]+'/all']['T2_reach']==n
  assert all(abs(x-13/66)<1e-12 for x in ints[key]['ci95']);checks={}
  for condition in ('zero','missing','FAIL','FAILED_CONTROL','runtime-stop','empty'):
   if condition=='empty': bad=[]
   elif condition=='missing':bad=[r for r in rows if r['arm']!=arms[0]]
   else:bad=[dict(r,**({'v':vec([0]*36)} if condition=='zero' else {'status':condition,'v':None})) if r['arm']==arms[0] else r for r in rows]
   rr=align(plan,bad,arms);g,m,ix,i=stats(rr,arms,n,draws=16);assert g[arms[0]+'/all']['planned']==n
   if condition=='zero':assert g[arms[0]+'/all']['undefined']==n and g[arms[0]+'/all']['missing_or_fail']==0
   else:assert g[arms[0]+'/all']['missing_or_fail']==n and g[arms[0]+'/all']['undefined']==0
   assert i[key]['undefined_draws']==16 and i[key]['ci95'] is None
   checks[condition]={'planned':n,'undefined':g[arms[0]+'/all']['undefined'],'missing_or_fail':g[arms[0]+'/all']['missing_or_fail'],'bootstrap_undefined_draws':i[key]['undefined_draws'],'interval':None}
  # Entire absent block must survive planned alignment, with both reconstruction consumers.
  rr=align(plan,[r for r in rows if r['trial']!=0],arms);assert sum(r['status']=='MISSING' for r in rr)==len(arms);g,_,_,i=stats(rr,arms,n,draws=100);assert all(g[a+'/all']['missing_or_fail']==1 for a in arms) and i[key]['undefined_draws']>0
  emptygroups,emptymd,emptyix,emptyintervals=stats([],arms,0,draws=16);assert all(v['undefined_draws']==16 and v['ci95'] is None for v in emptyintervals.values());assert all(emptygroups[a+'/all']['planned']==0 for a in arms)
  result[s]={'zero_planned_empty':'PASS','n':n,'exact_T2_quantiles':groups[arms[0]+'/all']['T2_quantiles'],'exact_D2_quantiles':groups[arms[0]+'/all']['D2_quantiles'],'T2_bootstrap_interval':ints[key]['ci95'],'edge_cases':checks,'whole_missing_block_undefined_draws':i[key]['undefined_draws'],'draws':2000,'markdown_rebuild':'PASS'}
 save('RETRY_CONTROLS.json',{'status':'PASS','results':result,'prior_bootstrap_empty_bug_fix':'Empty draws previously raised StatisticsError; now return undefined, with explicit plan preserving missing blocks.'});stamp('complete_controls_end')

def timed_scan(pop,selection):
 timings=collections.defaultdict(float);rows=[]
 for s,trials in selection.items():
  by=pop[s][1]
  for t in trials:
   candidates=[by[t,a] for a in AR[s] if (t,a) in by];assert candidates,('missing whole block requires planned book metadata',s,t)
   q0=candidates[0];lang=q0['language'];book=q0['book']['id']
   for a in AR[s]:
    q=by.get((t,a));r={'study':s,'trial':t,'arm':a,'language':lang,'book':book,'status':'MISSING' if q is None else 'FAIL' if q.get('FAIL') else 'OK','v':None}
    if r['status']=='OK':
     assert len(q['S'])==9 and [len(x) for x in q['S']]==[98,102,117,101,136,123,118,119,113]
     tick=time.monotonic();one=counts(q['S'],positions);timings['integer_counter']+=time.monotonic()-tick
     tick=time.monotonic();two=counts(q['S'],slices);timings['boolean_counter']+=time.monotonic()-tick
     assert one==two,(s,t,a);r['v']=one
     tick=time.monotonic()
     if q['control']:null(q,by[t,q['parent_id']]);timings['null_validation']+=time.monotonic()-tick
     else:verify(q,s);timings['physical_replay']+=time.monotonic()-tick
    rows.append(r)
 return rows,dict(timings)

def archival(rows):
 expected={'dice':json.loads((A/'ROWS.json').read_text()),'qt':json.loads((BG/'scores.json').read_text())};idx={(s,r['trial'],r['id']):r for s,rs in expected.items() for r in rs}
 for r in rows:
  if r['status']!='OK':continue
  o=idx[r['study'],r['trial'],r['arm']];assert sum(x[0] for x in r['v'])==o['S2'] and sum(x[1] for x in r['v'])==sum(o['opportunities'][:4 if r['study']=='dice' else 32]),(r['study'],r['trial'],r['arm'])
 return len(rows)

def full_comparison(rows,groups,ss):
 src=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane10/results/dice_qt_pair_concentration_census_20261030');old=json.loads((src/'TABLES.json').read_text());reference=json.loads((src/'REFERENCE.json').read_text())['groups'];comp=0;means={}
 for s in AR:
  rs=[r for r in rows if r['study']==s];by={(r['trial'],r['arm']):r for r in rs}
  for a in AR[s]:
   for lang in ('all','en','fi'):
    g=groups[s][a+('/all' if lang=='all' else '/language:'+lang)];o=old['groups'][s+'/'+a+'/'+lang]
    for k in ('planned','undefined','pooled_counts','pooled_opportunities'):
     assert g[k]==o[k],(s,a,lang,k)
    assert sorted(g['fixed_opportunities'])==sorted(o['fixed_opportunities']);comp+=1
   for label in ('0','1-44','45-95','>95'):
    x=ss[s][a+'/'+label];y=old['groups'][s+'/'+a+'/all']['strata'][label];assert all(x[k]==y[k] for k in ('n','T2_quantiles','D2_quantiles'))
   g=groups[s][a+'/all'];o=reference[s+'/'+a+'/all'];assert g['T2_reach']==o['T2_ge_29_66']['hits'] and g['D2_reach']==o['D2_ge_29_66']['hits']
  for a,b in itertools.combinations(AR[s],2):
   for stat in ('T2','D2'):
    vals=[reduce(by[t,a]['v'])[stat]-reduce(by[t,b]['v'])[stat] for t in sorted({r['trial'] for r in rs})];mean=sum(vals)/len(vals);k=s+'/'+a+'-'+b+'/'+stat;assert abs(mean-old['paired'][k]['mean'])<1e-12;means[k]=mean
 return {'all_group_pooled_comparisons':comp,'strata_comparisons':36,'paired_means':means}

def sourcecheck():
 for name in ('results/dice24_five_six_floor_fresh_20261030/PIPELINE_INPUT_CLOSURE.json','results/queued_reader_tape_grid_20261030/INPUTS.json'):
  for x in json.loads((root/name).read_text())['files']:
   f=root/x['path']; assert f.stat().st_size==x['bytes'] and hashlib.sha256(f.read_bytes()).hexdigest()==x['sha256'], x['path']

def run(stage):
 assert json.loads((P/'RETRY_CONTROLS.json').read_text())['status']=='PASS'
 stamp('complete_'+stage+'_start');start=time.monotonic();t=time.monotonic();pop,jobs=inputs();sourcecheck();auth=time.monotonic()-t
 pilot={'dice':[616100004,616100005,616100000,616100001],'qt':[597100005,597100006,597100000,597100001]};selection=pilot if stage=='pilot' else {s:ts for s,(ts,_) in pop.items()}
 t=time.monotonic();rows,times=timed_scan(pop,selection);scan=time.monotonic()-t;groups={};intervals={};ss={};idxs={};mds={};t=time.monotonic()
 for s in AR:
  rr=[r for r in rows if r['study']==s];groups[s],mds[s],idxs[s],intervals[s]=stats(rr,AR[s],len(selection[s]));ss[s]=strata(rr)
 consumers=time.monotonic()-t
 # Own summary, markdown, strata, and bootstrap are sealed before producer comparison.
 (G/('complete_'+stage+'_summary.json')).write_text(json.dumps({'groups':groups,'strata':ss,'intervals':intervals},sort_keys=True));(G/('complete_'+stage+'_rows.json')).write_text(json.dumps(rows));(G/('complete_'+stage+'_indices.json')).write_text(json.dumps(idxs));(G/('complete_'+stage+'_table.md')).write_text('\n'.join('# '+s+'\n'+mds[s] for s in AR))
 t=time.monotonic();archival(rows);pairs_checked=pair_compare(rows);compare=time.monotonic()-t
 if stage=='main':
  t=time.monotonic();comparison=full_comparison(rows,groups,ss);compare+=time.monotonic()-t
 else:
  t=time.monotonic();priorrows=json.loads((G/'rows.json').read_text());priorgroups=json.loads((P/'TABLES.json').read_text());rawstrata=json.loads((P/'S2_STRATA.json').read_text());priorstrata={s:{k[len(s)+1:]:v for k,v in rawstrata.items() if k.startswith(s+'/')} for s in AR};full_comparison(priorrows,priorgroups,priorstrata);fullcompare=time.monotonic()-t;comparison={'pilot_pair_rows':pairs_checked,'measured_full_prior_comparison_seconds':fullcompare}
 # Distinct seed regeneration samples in fresh owned output; same full-object equality is the physical validation by identity with independently replayed saved packets.
 t=time.monotonic();samples={s:(selection[s][::2] if stage=='pilot' else ([616100004,616100005,616100006,616100013,616100000,616100001,616100002,616100003] if s=='dice' else [597100005,597100006,597100007,597100014,597100000,597100001,597100002,597100003])) for s in AR};seeds=[gen(s,samples[s],jobs,'complete_'+stage,pop[s][1]) for s in AR];regen=time.monotonic()-t
 extra=0
 if stage=='pilot':
  t=time.monotonic()
  for script in ('retry_verify660.py','retry_producer_check660.py'):
   subprocess.run([sys.executable,'-B',str(P/script),'retry','pilot'],check=True,env=os.environ.copy())
  extra=time.monotonic()-t
 elapsed=time.monotonic()-start;timings={'authentication':auth,'scan_total':scan,**times,'summary_markdown_bootstrap_reconstruction_strata':consumers,'archive_and_pair_comparison':compare,'seed_regeneration':regen,'total':elapsed}
 if stage=='pilot':
  # Sum independently measured scan, complete consumers and comparison at worst 32x, plus measured regeneration at 4x for 8 blocks; double everything and reserve delivery.
  projected=2*(auth+32*(scan+consumers+compare)+4*regen+fullcompare+extra)+1200;passed=projected<=5400 and time.time()+projected<=1793364119
  save('COMPLETE_PILOT.json',{'pass':passed,'carriers':len(rows),'measurements_seconds':{**timings,'full_validation_comparison':fullcompare,'full_saved_rebuild_and_producer_checks':extra},'projection_seconds_including_delivery':projected,'projection_law':'2*(auth + 32*(scan + consumers + comparison) + 4*two-block regeneration + measured full comparison + full saved-data rebuild and producer checks) + 1200; conservative scale factor 32 for both studies','seeds':seeds,'scope':'both counters individually timed; replay, null, all report/bootstrap/reconstruction/strata and comparison consumers; sample regeneration from both studies'})
 else:
  save('COMPLETE_TABLES.json',groups);save('COMPLETE_S2_STRATA.json',ss);save('COMPLETE_INTERVALS.json',intervals);(P/'COMPLETE_TABLE.md').write_text('\n'.join('# '+s+'\n'+mds[s] for s in AR));save('COMPLETE_VALIDATION.json',{'status':'PASS','measurements_seconds':timings,'pair_rows':pairs_checked,'original_physical_replays':sum(r['status']=='OK' and not pop[r['study']][1][r['trial'],r['arm']]['control'] for r in rows),'nulls':sum(r['status']=='OK' and pop[r['study']][1][r['trial'],r['arm']]['control'] for r in rows),'producer_comparison':comparison,'regeneration':seeds,'bootstrap_indices':'generated/complete_main_indices.json','raw_pairs':'generated/complete_main_rows.json'})
 if stage=='main':
  for script in ('retry_verify660.py','retry_producer_check660.py'):
   subprocess.run([sys.executable,'-B',str(P/script),'complete'],check=True,env=os.environ.copy())
 stamp('complete_'+stage+'_end')

if __name__=='__main__':
 if sys.argv[1]=='controls':control_stage()
 elif sys.argv[1]=='pilot':run('pilot')
 elif sys.argv[1]=='main':
  assert json.loads((P/'COMPLETE_PILOT.json').read_text())['pass'];run('main')
