"""Actual disk finalizer, verdicts, reducers and deterministic report, frozen pre-main."""
import pathlib,json,hashlib,csv,collections,sys,copy
from physical import make_path,kernel_counter,arrow_counter
HERE=pathlib.Path(__file__).resolve().parent

def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False)
def digest(x):return hashlib.sha256(canonical(x).encode()).hexdigest()
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2,ensure_ascii=False)+'\n')
def lines(p):
 with p.open() as f:
  for s in f:
   if s.strip():yield json.loads(s)
def export(dest,jobs):
 dest.mkdir(parents=True,exist_ok=True)
 with (dest/'jobs.jsonl').open('w') as jf,(dest/'traces.jsonl').open('w') as tf:
  for j in jobs:
   jf.write(canonical(j)+'\n');r=make_path(j);tf.write(canonical({'sha256':digest(r),'record':r})+'\n')
 return finalize(dest)

def verdict(correct,complete,ce):
 if not correct:return 'IMPLEMENTATION_DISCREPANCY'
 if not complete:return 'INCOMPLETE'
 return 'GUARANTEE_COUNTEREXAMPLE' if ce else 'CONDITIONAL_GUARANTEE_CONFIRMED'

def finalize(dest):
 # Semantics checked against the authoritative serialized jobs, never just rehashed data.
 jobs=list(lines(dest/'jobs.jsonl'));expected={j['id']:j for j in jobs};assert len(expected)==len(jobs),'duplicate specification'
 seen=set();groups={};keyevents={};witnesses=[];n=0;physical=0
 for obj in lines(dest/'traces.jsonl'):
  r=obj['record'];assert obj['sha256']==digest(r),'hash';rid=r['id'];assert rid in expected and rid not in seen,'missing/duplicate/unexpected path';seen.add(rid)
  assert r['job']==expected[rid],'job identity';replay=make_path(expected[rid]);assert canonical(replay)==canonical(r),'physical replay or derived-measure discrepancy'
  j=r['job'];n+=1;physical+=(len(j['left'])+len(j['right'])+2*len(j['suffix'])) if not r.get('nonphysical') else 0
  for burn,m in r['measure'].items():
   group=(j.get('language','fixture'),j['mode'],int(j['guard']),j.get('control','ordinary'),j.get('pair',-1),int(burn))
   g=groups.setdefault(group,{'paths':0,'visited_conflicts':0,'raw_bank_failures':0,'effective_bank_failures':0,'all_letter_conflicts':0,'previous_raw_compatible':0,'histories_equal':0,'censored':0,'guard_activations':0,'selected_changes':0,'doubles':0,'survival24':0,'survival48':0,'survival96':0,'first_conflict_hist':collections.Counter(),'raw_first_hist':collections.Counter(),'effective_first_hist':collections.Counter(),'all_letter_first_hist':collections.Counter()})
   g['paths']+=1;v=m['visited'];g['visited_conflicts']+=not v['censored'];g['censored']+=v['censored'];g['previous_raw_compatible']+=bool(m['previous_raw_compatible']);g['histories_equal']+=bool(m['histories_equal']);g['guard_activations']+=sum(m['guard_activations']);g['selected_changes']+=sum(m['selected_changes']);g['doubles']+=sum(m['doubles'])
   for fld,prefix in [('raw_bank_failure','raw'),('effective_bank_failure','effective'),('all_letter_conflict','all_letter')]:
    t=m[fld];g[{'raw':'raw_bank_failures','effective':'effective_bank_failures','all_letter':'all_letter_conflicts'}[prefix]]+=t is not None;g[prefix+'_first_hist']['censored' if t is None else str(t)]+=1
   t=v['first_conflict'];g['first_conflict_hist']['censored' if t is None else str(t)]+=1
   for h in [24,48,96]:
    available=len(j['suffix'])-int(burn);g['survival'+str(h)]+=available>=h-int(burn) and (t is None or t>=h-int(burn))
   trial=j.get('trial',rid);ke=(j['mode'],int(j['guard']),j.get('control','ordinary'),int(burn),j.get('language','fixture'),trial)
   ev=keyevents.setdefault(ke,{'visited':False,'raw':False,'effective':False,'all_letter':False});ev['visited']|=not v['censored'];ev['raw']|=m['raw_bank_failure'] is not None;ev['effective']|=m['effective_bank_failure'] is not None;ev['all_letter']|=m['all_letter_conflict'] is not None
   if j.get('control')=='global_complete_state':assert v['censored'] and m['raw_bank_failure'] is None and m['all_letter_conflict'] is None,'global covariance positive control'
   if v['first_conflict'] is not None and len(witnesses)<8:witnesses.append({'id':rid,'burn':int(burn),'visited':v})
 assert seen==set(expected),'missing path'
 table=[]
 for key,g in sorted(groups.items()):
  language,mode,guard,control,pair,burn=key;table.append({'language':language,'mode':mode,'guard':guard,'control':control,'pair':pair,'burn':burn,**g})
 events=[]
 for base in sorted(set(k[:5] for k in keyevents)):
  mode,guard,control,burn,lang=base;vals=[v for k,v in keyevents.items() if k[:5]==base];events.append({'mode':mode,'guard':guard,'control':control,'burn':burn,'language':lang,'keys':len(vals),**{m:sum(v[m] for v in vals) for m in ['visited','raw','effective','all_letter']}})
 out={'paths':n,'physical_characters':physical,'tables':table,'key_events':events,'witnesses':witnesses,'scope':'Dependent copied-word probes; no per-tick or per-path independent statistical inference. survival24/48/96 refer to common-input horizon; burn3 observations contain horizon-3 emissions.','physical_machines':'position->face and independently expressed face->location forward/inverse; replay all serialized states','verdict':verdict(True,True,any(x['visited_conflicts'] and x['burn']==3 and x['mode']=='LF4' and x['guard']==1 and x['control']=='ordinary' for x in table))}
 dump(dest/'SUMMARY.json',out)
 with (dest/'TABLES.csv').open('w',newline='') as f:
  if table:
   w=csv.DictWriter(f,fieldnames=list(table[0]));w.writeheader()
   for row in table:w.writerow({k:canonical(v) if isinstance(v,dict) else v for k,v in row.items()})
 report=['# Sealed new guard-covariance measurements','',f"Paths: {n}. Physically replayed characters: {physical}.",f"Finite-horizon verdict: {out['verdict']}.",'The complete-state equivariance theorem is conditional on transforming the previous output together with the deck. Raw deck maps remain constant under common right actions. History synchronization alone does not prove guard compatibility; a map selected from a transient bank need not commute with restoration before persistent updates.','No readable unknown text sought or inferred. Supplied natural inputs are synthetic transport sources; no Eye access or recovery credit.','All group, language, length-pair, burn, censoring and exact first-conflict distributions are in SUMMARY.json and TABLES.csv.','',canonical(events)]
 (dest/'REPORT.md').write_text('\n\n'.join(report)+'\n');return out

def transport_jobs(draws):
 for draw in lines(draws):
  key=draw['key'];N=len(key['deck']);sigma=[(i+17)%N for i in range(N)]
  for p in draw['pairs']:
   for mode in ['LF4','K0']:
    for guard in [False,True]:
     base={'key':key,'mode':mode,'guard':guard,'trial':draw['trial'],'language':draw['language'],'book':draw['book'],'pair':p['pair'],'source_offsets':p['offsets'],'left':p['left'],'right':p['right'],'suffix':p['suffix'],'control':'ordinary'}
     base['id']=f"{draw['trial']}:{p['pair']}:{mode}:{int(guard)}:ordinary";yield base
     z=copy.deepcopy(base);z.update(id=base['id'].replace('ordinary','global'),control='global_complete_state',right=p['left'],right_relabel_left=sigma);yield z

if __name__=='__main__':
 mode=sys.argv[1];d=pathlib.Path(sys.argv[2])
 if mode=='transport':export(d,transport_jobs(pathlib.Path(sys.argv[3])))
 elif mode=='finalize':finalize(d)
 else:raise ValueError(mode)
