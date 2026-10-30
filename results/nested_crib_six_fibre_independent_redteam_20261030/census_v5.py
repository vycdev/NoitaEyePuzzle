#!/usr/bin/env python3
"""Step 404 re-sealed preparation and fixed exposed synthetic census."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import json,hashlib,itertools,math,time,datetime,sys
from pathlib import Path
import census as c
H=Path(__file__).resolve().parent;G=H/'generated'/'v5';G.mkdir(parents=True,exist_ok=True)
START=datetime.datetime.fromisoformat('2026-10-30T01:05:48+00:00')
def clock(stage):
 t=datetime.datetime.now(datetime.timezone.utc);s=(t-START).total_seconds();c.dump(G/'clock_current.json',{'stage':stage,'utc':t.isoformat(),'elapsed':s});
 with (H/'CLOCK_V5.jsonl').open('a') as f:f.write(json.dumps({'stage':stage,'utc':t.isoformat(),'awake_s':s})+'\n')
 if s>=9600:raise TimeoutError('delivery reserve reached')
def norm(x):return c.frozen(x)
def cert(p,s):
 pos,acts,words=s;observed=sorted(set(itertools.chain.from_iterable(p['cipher'])));absent=sorted(set(range(p['n']))-set(observed));deck=[None]*p['n']
 for card,site in zip(observed,pos):deck[site]=card
 for site,card in zip((i for i,x in enumerate(deck) if x is None),absent):deck[site]=card
 assert all(tuple(a) in c.actions(p['n'],p['reads'],i) for i,a in enumerate(acts))
 assert c.canon(p,deck,acts,words)==s
 for perm in itertools.permutations(absent):
  rename=dict(zip(absent,perm));dd=[rename.get(x,x) for x in deck];emitted,guards=c.encode(p,dd,acts,words);assert emitted==p['cipher'];assert c.deckdecode(p,dd,acts)==[list(w) for w in words];assert c.locdecode(p,dd,acts)==[list(w) for w in words];assert c.canon(p,dd,acts,words)==s
 return sum(map(len,words))
def levels(x):return c.levels(x)
def sigs(p,witnesses):
 s=set()
 for w in witnesses:
  z=c.canon(p,w['key']['deck'],w['key']['actions'],w['words']);assert z not in s;cert(p,z);s.add(z)
 return s
def solve(p):
 out=c.sat.solve(p,90,256);assert out['status'] in ('EXHAUSTED','TIME_CAPPED','COUNT_CAPPED');s=sigs(p,out['witnesses']);assert len(s)==len(out['witnesses']);return out,s
def numbers(rows,plant):
 base=len(rows['C0']['physical']);b0=math.log2(base) if base else None;res=[]
 for name,row in sorted(rows.items()):
  exact=row['status'] in ('EXHAUSTED','EMPTY');selected=row['physical'] if exact else row['sat'];n=len(selected);texts=len({norm(s)[2] for s in selected});e=row['e'];bits=math.log2(n) if n else None
  if name=='C0':parent=base
  elif name=='E_open':parent=base
  elif e==1:parent=len(rows['E_open']['physical'])
  else:parent=len(rows[name.rsplit('_',1)[0]+'_'+str(e-1)]['physical'])
  cumulative=(b0-bits if n and base else ('infinity' if base and not n else None)) if exact else None
  incremental=(math.log2(parent/n) if parent and n else ('infinity' if parent and not n else None)) if e and exact else None
  res.append({'level':name,'status':row['status'],'relation':'=' if exact else '>=','joint':n,'texts':texts,'bits':bits,'incremental':incremental,'cumulative':cumulative,'bits_per_equality':(cumulative/e if isinstance(cumulative,(int,float)) else cumulative) if e else None,'planted':plant in {norm(s) for s in row['physical']}})
 return res
def run(p,levelspec,cap=256):
 t=time.monotonic();universe,visited=c.physical(p);physical_s=time.monotonic()-t;rows={};certificates=0
 for name,e,eq in levelspec:
  physical={z for z in universe if c.holds(z[2],eq)};out=c.sat.solve({**p,'equalities':eq},90,cap);sat=sigs(p,out['witnesses']);assert all(c.holds(z[2],eq) for z in sat)
  status=('EMPTY' if not sat else 'EXHAUSTED') if out['status']=='EXHAUSTED' else 'CAPPED'
  for z in physical:certificates+=cert(p,z)
  rows[name]={'e':e,'equalities':eq,'physical':sorted(physical),'sat':sorted(sat),'status':status,'whole_s':out['whole_s'],'build_s':out.get('build_s',0),'load_s':out.get('load_s',0),'query_s':sum(w.get('query_s',0) for w in out['witnesses'])+out.get('last_query_s',0),'worker_overhead_s':out['whole_s']-out.get('build_s',0)-out.get('load_s',0)-sum(w.get('query_s',0) for w in out['witnesses'])-out.get('last_query_s',0)}
 return {'packet':p,'levels':levelspec,'rows':rows,'visited':visited,'physical_s':physical_s,'replayed_symbols':certificates}
def assess(data,plant,strict=True):
 p=data['packet']; rows=data['rows'];assert set(rows)=={v[0] for v in data['levels']}
 c0={norm(z) for z in rows['C0']['physical']};assert len(c0)==len(rows['C0']['physical']);prev={'E_iso':None,'FALSE':None};difference=0;capped=False
 for name,e,eq in data['levels']:
  r=rows[name];assert r['equalities']==eq and r['e']==e
  physical={norm(z) for z in r['physical']};sat={norm(z) for z in r['sat']};assert len(physical)==len(r['physical']) and len(sat)==len(r['sat']); assert physical=={z for z in c0 if c.holds(z[2],eq)};assert all(c.holds(z[2],eq) for z in sat)
  for z in physical|sat:cert(p,z)
  if r['status']=='CAPPED':assert sat<=physical;capped=True
  else:
   assert r['status'] in ('EMPTY','EXHAUSTED');assert (not sat)==(r['status']=='EMPTY');difference+=len(physical-sat)+len(sat-physical)
  if name=='E_open':assert physical<=c0;prev={'E_iso':physical,'FALSE':physical}
  if name.startswith(('E_iso_','FALSE_')):
   key='E_iso' if name.startswith('E_iso_') else 'FALSE';assert physical<=prev[key];prev[key]=physical
  if name.startswith('FALSE_'):assert plant not in physical
  elif plant is not None:assert plant in physical
 verdict='MISMATCH' if difference else 'CAPPED' if capped else 'AGREEMENT'
 if strict:assert verdict=='AGREEMENT'
 return {'verdict':verdict,'differences':difference,'rows':numbers(rows,plant)}
def seal(payload):
 b=json.dumps(payload,sort_keys=True,separators=(',',':')).encode();return {'sha256':hashlib.sha256(b).hexdigest(),'payload':payload}
def unpack(x):
 assert seal(x['payload'])['sha256']==x['sha256'];return x['payload']
def validate_envelope(envelope,expected):
 d=unpack(envelope);assert d['levels']==expected['levels'];assert d['packet']==expected['packet'];assert d['assessment']==assess(d['result'],norm(d['plant']),False);assert d['assessment']['verdict']==expected['verdict'];return d
def control():
 clock('integrated control begin');p={'n':4,'reads':[0,2],'shuffle':[1,2,3,0],'mode':'LF4','cipher':[[0,3,1,2],[0,3,0,2]],'equalities':[],'known':[]};key={'deck':[0,1,2,3],'actions':[[0,1,2,3],[3,0,2,1]]};words=[[0,1,1,0],[0,1,0,1]];plant=c.canon(p,key['deck'],key['actions'],words);assert c.encode(p,key['deck'],key['actions'],words)[1]>0
 # The final false equality is mechanically inconsistent with the generating text.
 opening=[[0,0,1,0,1]];eq=[[0,0,1,1,1]];assert c.holds(words,opening) and c.holds(words,eq)==False
 empty=[[0,0,0,0,1],[0,0,0,1,1],[0,0,0,2,1],[0,0,0,3,1],[0,0,1,0,1],[0,0,1,1,1],[0,0,1,2,1],[0,0,1,3,1]]
 specs=[('C0',0,[]),('E_open',0,opening),('E_iso_1',1,opening+[[0,1,1,1,1]]),('E_iso_2',2,opening+[[0,1,1,1,1],[0,2,1,3,1]]),('FALSE_1',1,opening+eq),('FALSE_2',2,empty)]
 # Empty branch is a nested false constraint.
 specs[-1]=('FALSE_2',2,opening+eq+empty)
 data=run(p,specs);result=assess(data,plant);assert data['rows']['FALSE_2']['status']=='EMPTY'; assert result['verdict']=='AGREEMENT'
 envelope=seal({'levels':specs,'packet':p,'plant':plant,'result':data,'assessment':result});expected={'levels':json.loads(json.dumps(specs)),'packet':p,'verdict':'AGREEMENT'}
 c.dump(G/'control_exhausted.json',envelope);loaded=json.loads((G/'control_exhausted.json').read_text());validate_envelope(loaded,expected)
 # Separate absent-card and unused-action universe, including full physical vs SAT comparison.
 q={'n':4,'reads':[0,2],'shuffle':[1,2,3,0],'mode':'K0','cipher':[[0]],'equalities':[],'known':[]};single=run(q,[('C0',0,[])]);qplant=next(iter(map(norm,single['rows']['C0']['physical'])));qa=assess(single,qplant);assert qa['verdict']=='AGREEMENT';assert qa['rows'][0]['joint']>qa['rows'][0]['texts']; assert len({norm(z)[1][1] for z in single['rows']['C0']['physical']})>1
 c.dump(G/'control_quotient.json',seal({'result':single,'plant':qplant,'assessment':qa}));loadedq=unpack(json.loads((G/'control_quotient.json').read_text()));assert assess(loadedq['result'],norm(loadedq['plant']))==loadedq['assessment']
 # A real SAT cap yields a lower bound; full physical reference remains separate.
 cap=run(q,[('C0',0,[])],1);ca=assess(cap,qplant,False);assert ca['verdict']=='CAPPED' and ca['rows'][0]['joint']==1 and ca['rows'][0]['relation']=='>='
 c.dump(G/'control_capped.json',seal({'result':cap,'assessment':ca}));assert assess(unpack(json.loads((G/'control_capped.json').read_text()))['result'],qplant,False)==ca
 mismatch=json.loads(json.dumps(data));mismatch['rows']['C0']['sat'].pop();ma=assess(mismatch,plant,False);assert ma['verdict']=='MISMATCH' and ma['differences']==1
 c.dump(G/'control_mismatch.json',seal({'result':mismatch,'assessment':ma}));assert assess(unpack(json.loads((G/'control_mismatch.json').read_text()))['result'],plant,False)==ma
 # Each payload is rehashed to ensure rejection is semantic rather than hash-only.
 reject={}
 for kind in ('missing','duplicate','unused_action','wrong_quotient','shifted_endpoint','false_count','text_count','rehash_semantic'):
  bad=json.loads(json.dumps(envelope['payload']))
  if kind=='missing':bad['result']['rows']['C0']['physical'].pop()
  if kind=='duplicate':bad['result']['rows']['C0']['physical'].append(bad['result']['rows']['C0']['physical'][0])
  if kind=='unused_action':bad['result']['rows']['C0']['physical'][0][1][1][0]=(bad['result']['rows']['C0']['physical'][0][1][1][0]+1)%4
  if kind=='wrong_quotient':bad['result']['rows']['C0']['physical'][0][0].append(0)
  if kind=='shifted_endpoint':bad['levels'][1][2][0][3]+=1;bad['result']['levels'][1][2][0][3]+=1;bad['result']['rows']['E_open']['equalities'][0][3]+=1
  if kind=='false_count':bad['assessment']['rows'][-1]['joint']+=1
  if kind=='text_count':bad['assessment']['rows'][0]['texts']+=1
  if kind=='rehash_semantic':bad['result']['rows']['C0']['physical'][0][2][0][0]^=1
  try:validate_envelope(seal(bad),expected)
  except (AssertionError,IndexError,ValueError,TypeError):reject[kind]=True
  else:raise AssertionError('accepted '+kind)
 c.dump(G/'control_rejections.json',reject);assert all(json.loads((G/'control_rejections.json').read_text()).values())
 # Tables, computed bits, empty/capped conventions and all verdict routes reconstructed from disk.
 fixtures={k:json.loads((G/f'control_{k}.json').read_text()) for k in ('exhausted','quotient','capped','mismatch')};table={'exhausted':validate_envelope(fixtures['exhausted'],expected)['assessment'],'quotient':loadedq['assessment'],'capped':ca,'mismatch':ma};c.dump(G/'control_report.json',table);assert json.loads((G/'control_report.json').read_text())==table
 assert any(r['status']=='EMPTY' and r['cumulative']=='infinity' for r in table['exhausted']['rows']);assert table['capped']['rows'][0]['relation']=='>='
 # Verify a changed unused action against the independently exhausted and SAT sets.
 qb=json.loads(json.dumps(single)); original=qb['rows']['C0']['physical'][0][1][1]; legal=c.actions(4,[0,2],1); alternative=next(list(a) for a in legal if list(a)!=original);qb['rows']['C0']['physical'][0][1][1]=alternative
 try:assess(qb,qplant)
 except (AssertionError,IndexError,ValueError):reject['valid_unused_action']=True
 else:raise AssertionError('changed unused action accepted')
 # Persist the full comparison and human-readable rendering, then regenerate it from sealed fixture data.
 def render(t):
  lines=['# Integrated N4 control report','', 'Exhausted sets are exact; empty sets give an infinite count ratio. Capped sets are lower bounds; a mismatch is a failed comparison.','', '|Fixture|Verdict|Level|Status|Joint|Texts|Bits|Increment|Cumulative|Bits per equality|Plant|','|---|---|---|---|---:|---:|---:|---:|---:|---:|---|']
  for name in sorted(t):
   for r in t[name]['rows']:
    lines.append('|'+ '|'.join(str(x) for x in (name,t[name]['verdict'],r['level'],r['status'],r['joint'],r['texts'],r['bits'],r['incremental'],r['cumulative'],r['bits_per_equality'],r['planted']))+'|')
  lines+=['', 'The report is reconstructed from sealed exhausted, empty, capped and mismatch fixture payloads. The same comparison and semantic checker rejects the listed rehashed mutations.','']
  return '\n'.join(lines)
 path=G/'control_report.md';path.write_text(render(table));rebuilt=render(json.loads((G/'control_report.json').read_text()));assert path.read_text()==rebuilt
 c.dump(G/'control_rejections.json',reject);assert all(json.loads((G/'control_rejections.json').read_text()).values())
 c.dump(H/'V5_CONTROL.json',{'passed':True,'rejections':reject,'fixture_hashes':{f.name:c.digest(f) for f in sorted(G.glob('control_*'))},'two_engines':True,'guard_active':True,'multiple_keys_one_plaintext':True,'absent_card_permutations':6,'unused_action':True,'full_report_rebuilt':True});clock('integrated control end')
if __name__=='__main__' and sys.argv[1]=='control':control()
def freeze():
 clock('freeze');names=['census_v5.py','census.py','counter332.py','encoding308.py','cnf.py','physical.py','selection.txt','INPUT_AUTH.json','V5_CONTROL.json'];c.dump(H/'FREEZE_V2.json',{'dependencies':{n:c.digest(H/n) for n in names},'control_hashes':json.loads((H/'V5_CONTROL.json').read_text())['fixture_hashes'],'IDs':c.IDS,'pilot':[[391900500,'K0'],[391900600,'LF4']],'caps':{'cnf_s':90,'classes':256,'workers':1,'delivery_reserve_s':1200},'prior_exposure':'All six outcomes and previous seal visible; no blind gate','utc':datetime.datetime.now(datetime.timezone.utc).isoformat()})
def checkfreeze():
 f=json.loads((H/'FREEZE_V2.json').read_text());assert all(c.digest(H/n)==v for n,v in f['dependencies'].items());assert all(c.digest(G/n)==v for n,v in f['control_hashes'].items())
def do_fibre(seed,mode,directory):
 x=c.load(seed,mode);p=x['packet'];start=time.monotonic();data=run(p,levels(x));raw=json.loads((c.SOURCE/f'generated/controls_{seed}_{mode}_plant.json').read_text());plant=c.canon(p,raw['key']['deck'],raw['key']['actions'],raw['words']);cert(p,plant);result=assess(data,plant);envelope=seal({'levels':levels(x),'packet':p,'plant':plant,'result':data,'assessment':result});path=directory/f'{seed}_{mode}.json';c.dump(path,envelope)
 expected={'levels':json.loads(json.dumps(levels(x))),'packet':p,'verdict':'AGREEMENT'};disk=validate_envelope(json.loads(path.read_text()),expected)
 return {'seed':seed,'mode':mode,'n':x['n'],'elapsed_s':time.monotonic()-start,'report':disk['assessment'],'visited':data['visited'],'replayed_symbols':data['replayed_symbols'],'path':path.name}
def execute():
 clock('pilot start');checkfreeze();pilot=[(391900500,'K0'),(391900600,'LF4')];first=G/'first';first.mkdir(exist_ok=False);summaries=[];cost={}
 for seed,mode in pilot:
  item=do_fibre(seed,mode,first);summaries.append(item);cost[item['n']]=item['elapsed_s'];clock(f'pilot {seed} {mode} complete')
 elapsed=(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds();forecast=2*(2*cost[5]+2*cost[6])+2*(4*cost[5]+2*cost[6]);ok=forecast<9600-elapsed;c.dump(H/'V5_PILOT.json',{'cost_s':cost,'forecast_s':forecast,'available_before_reserve_s':9600-elapsed,'passed':ok,'rows':summaries})
 if not ok:raise RuntimeError('PILOT_STOP: forecast reaches reserve')
 clock('four remaining start')
 for seed,mode in c.IDS:
  if (seed,mode) not in pilot:summaries.append(do_fibre(seed,mode,first));clock(f'main {seed} {mode} complete')
 c.dump(H/'V5_OWN_SEAL.json',{'files':{p.name:c.digest(p) for p in sorted(first.glob('*.json'))},'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()});c.dump(H/'V5_COMPARISON.json',{'verdict':'AGREEMENT','fibres':summaries})
 clock('historical comparison start');historical=[]
 for seed,mode in c.IDS:
  stem=f'controls_{seed}_{mode}';seal391=json.loads((c.SOURCE/f'generated/{stem}_seal.json').read_text());src=c.SOURCE/f'generated/{stem}_sets.json';assert c.digest(src)==seal391['output'];old=json.loads(src.read_text());new=unpack(json.loads((first/f'{seed}_{mode}.json').read_text()))['result']['rows']
  for name in new:
   a={norm(z) for z in new[name]['physical']};b={norm(z) for z in old['sets'][name]};historical.append({'seed':seed,'mode':mode,'level':name,'own_only':len(a-b),'historical_only':len(b-a),'historical_exact':old['statuses'][name]['exact']})
 c.dump(H/'V5_HISTORICAL.json',{'rows':historical,'differences':sum(r['own_only']+r['historical_only'] for r in historical)})
 clock('clean rebuild start');second=G/'rebuild';second.mkdir(exist_ok=False);re=[]
 for seed,mode in c.IDS:
  item=do_fibre(seed,mode,second);re.append(item);a=unpack(json.loads((first/f'{seed}_{mode}.json').read_text()));b=unpack(json.loads((second/f'{seed}_{mode}.json').read_text()));assert a['assessment']==b['assessment'];assert all(a['result']['rows'][n]['physical']==b['result']['rows'][n]['physical'] and a['result']['rows'][n]['sat']==b['result']['rows'][n]['sat'] for n in a['result']['rows']);clock(f'rebuild {seed} {mode} complete')
 c.dump(H/'V5_REBUILD.json',{'fibres':6,'levels':sum(len(x['report']['rows']) for x in re),'sets_equal':True,'reports_equal':True});checkfreeze();clock('clean rebuild end')
if __name__=='__main__' and sys.argv[1]=='freeze':freeze()
if __name__=='__main__' and sys.argv[1]=='execute':execute()
