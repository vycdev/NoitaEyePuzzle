"""Continuation: pre-main control gate, immutable freeze, serial main and replay."""
import os,sys,json,time,copy,itertools,hashlib,collections,subprocess
from pathlib import Path
import census as c
from physical import Machine
R=c.HERE; G=c.GEN
START=time.monotonic(); STARTUTC='2026-10-29T20:04:15Z'
def clock(stage):
 elapsed=time.time()-time.mktime(time.strptime(STARTUTC,'%Y-%m-%dT%H:%M:%SZ'))+time.timezone
 with (R/'CONTINUATION_CLOCK.jsonl').open('a') as f:f.write(json.dumps({'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'elapsed_utc_seconds':elapsed,'stage':stage})+'\n')
 assert elapsed<10800-1500, 'delivery reserve reached'
def save(name,x): c.save(name,x)
def filehash(p):return c.pin(p)
def rows(qs):return [c.row(q,i,j) for q in qs for i in range(9) for j in range(i+1,9)]
def exporter(qs,ids,path,instrument=False):
 assert len(qs)==len(ids)*4 and {(q['trial'],q['id']) for q in qs}==set(itertools.product(ids,c.ARMS))
 for t in ids:
  z=[q for q in qs if q['trial']==t]; assert len({x['source_hash'] for x in z})==len({x['base_key_hash'] for x in z})==1
 for q in qs:
  assert len(q['S'])==9 and len(q['pt'])==9 and sum(map(len,q['S']))==1027
  if not instrument:
   assert c.verify(q)==1027
   assert all(all(a!=b for a,b in zip(s,s[1:])) for s in q['S'])
 out=rows(qs);Path(path).write_text(''.join(json.dumps(r,separators=(',',':'))+'\n' for r in out));return out
def finalizer(records,ids):
 assert len(records)==len(ids)*4*36
 assert len({(x['trial'],x['arm'],x['i'],x['j']) for x in records})==len(records)
 assert {(x['trial'],x['arm']) for x in records}==set(itertools.product(ids,c.ARMS))
 return c.aggregate(records,ids)
def independent_rows(qs):
 # Independently construct pair equality strings, maximal runs and complete row fields.
 result=[]
 for q in qs:
  for i,j in itertools.combinations(range(9),2):
   a,b=q['S'][i],q['S'][j]; n=min(len(a),len(b)); d=0
   while d<n and a[d]==b[d]:d+=1
   common={'trial':q['trial'],'arm':q['id'],'language':q['language'],'i':i,'j':j}
   if d==0 or d==n:result.append({**common,'eligible':False});continue
   mask=[a[t]==b[t] for t in range(d,min(n,d+65))]; runs=[]; runstart=None
   for lag in range(1,len(mask)+1):
    if lag<len(mask) and mask[lag]:
     if runstart is None:runstart=lag
    elif runstart is not None:runs.append([runstart,lag-runstart]);runstart=None
   hits=len(mask)>=25 and mask[:25]==[False]*4+[True]*4+[False]*4+[True]*13
   result.append({**common,'eligible':True,'d':d,'opportunities':len(mask)-1,'mask_eligible':len(mask)>=25,'mask':hits,'strict24':hits and d==24,'extended':hits and len(mask)>25 and mask[25], 'runs':runs,'Lmax':max((v for _,v in runs),default=0),'N4':sum(v>=4 for _,v in runs),'N8':sum(v>=8 for _,v in runs),'returns':sum(mask[1:]),'RF_numerator':sum(v for _,v in runs if v>=2)})
 return result
def state_trace(q,body):
 # Independent scatter replay: explicit previous location, pre-guard chart and FIFO.
 m=Machine(q['key']);k=q['key'];ident=k['id'];H=k['H'];A=len(k['read']);h=[] if ident in ('TB3','RP16','FA16') else [A]*H; cur=m.base.copy();last=None;out=[];spare=min(set(range(83))-set(k['read']))
 for t,a in enumerate(q['pt'][body]):
  if ident=='TB3':loc=cur.copy()
  elif ident=='RP16':
   loc=m.base.copy()
   for x in h:loc=[m.invactions[x][p] for p in loc]
  elif ident=='FA16':
   aa,bb=1,0
   for x in h:aa,bb=aa*k['alpha'][x]%83,(bb+aa*k['beta'][x])%83
   loc=[pow(aa,-1,83)*(p-bb)%83 for p in m.base]
  else:
   inv=m.invchart(h);loc=[inv[p] for p in m.base]
  guard=last is not None and loc[last] in k['read']; before=loc.copy()
  if guard:
   other=loc.index(spare);loc[last],loc[other]=loc[other],loc[last]
  emitted=loc.index(k['read'][a]);assert emitted==q['S'][body][t]
  out.append({'h':h.copy(),'previous':last,'guard':guard,'guard_swap_label':before.index(spare) if guard else None,'chart':before})
  last=emitted
  if ident=='TB3':cur=[m.invactions[a][p] for p in cur]
  if H:h=(h+[a])[-H:]
 return out
def audit_witness(qs,rs):
 lookup={(q['trial'],q['id']):q for q in qs};out=[]; cache={}
 for r in rs:
  if r.get('Lmax',0)<13 and not r.get('mask'):continue
  q=lookup[r['trial'],r['arm']];i,j=r['i'],r['j'];d=r['d'];key=(r['trial'],r['arm'])
  for b in (i,j):
   if (key,b) not in cache:cache[key,b]=state_trace(q,b)
  x,y=cache[key,i],cache[key,j]; n=min(len(x),len(y))
  history=next((t for t in range(d+1,n) if x[t]['h']==y[t]['h']),None)
  previous=next((t for t in range(d+1,n) if x[t]['previous']==y[t]['previous']),None)
  guard=next((t for t in range(d+1,n) if (x[t]['guard'],x[t]['guard_swap_label'])==(y[t]['guard'],y[t]['guard_swap_label'])),None)
  for lag,length in r['runs']:
   if length<13:continue
   t=d+lag; assert q['S'][i][t:t+length]==q['S'][j][t:t+length]
   out.append({'trial':q['trial'],'arm':q['id'],'pair':[i,j],'first_mismatch':d,'start':t,'length':length,'mask':r['mask'],'plaintext_agreement':[q['pt'][i][p]==q['pt'][j][p] for p in range(t,t+length)],'history_at_start':[x[t]['h'],y[t]['h']],'previous_at_start':[x[t]['previous'],y[t]['previous']],'guard_at_start':[[x[t]['guard'],x[t]['guard_swap_label']],[y[t]['guard'],y[t]['guard_swap_label']]],'provisional_chart_equal_at_start':x[t]['chart']==y[t]['chart'],'first_history_alignment':history,'first_previous_alignment':previous,'first_guard_operation_alignment':guard})
 return out
def load_packets(path):return [json.loads(x) for x in Path(path).read_text().splitlines()]
def failure(qs,ids):
 def rejects(v):
  try:exporter(v,ids,G/'test_reject.jsonl');return False
  except (AssertionError,ValueError,IndexError):return True
 missing=qs[:-1];dup=qs[:-1]+[qs[0]];trunc=copy.deepcopy(qs);trunc[0]['S'][0].pop()
 bad=copy.deepcopy(qs);bad[0]['S'][0][30]=(bad[0]['S'][0][30]+1)%83
 p=G/'valid_hash_scientific_corrupt.jsonl';p.write_text(''.join(json.dumps(q)+'\n' for q in bad));h=filehash(p);again=load_packets(p);assert filehash(p)==h
 checks={'missing':rejects(missing),'duplicate':rejects(dup),'truncated':rejects(trunc),'scientific_corruption_valid_file_hash':rejects(again)}
 assert all(checks.values());return checks
def control_fixture(qs,ids):
 # Route altered instrumentation packets through same exporter/finalizer/report; never claim legal draws.
 x=copy.deepcopy(qs);q=x[0];a=q['S'][0];b=q['S'][1];d=24
 for t in range(d):b[t]=a[t]
 for t in range(d,d+40):b[t]=(a[t]+1)%83
 for t in range(d+4,d+8):b[t]=a[t]
 for t in range(d+12,d+25):b[t]=a[t]
 for length in (13,17):
  z=copy.deepcopy(x);a=z[0]['S'][0];b=z[0]['S'][1]
  for t in range(d+12,d+12+length):b[t]=a[t]
  out=exporter(z,ids,G/f'plant{length}_pairs.jsonl',True);rr=next(r for r in out if r['trial']==q['trial'] and r['arm']==q['id'] and r['i']==0 and r['j']==1)
  assert rr['mask'] and [12,length] in rr['runs']
  aggregate=finalizer(out,ids); (G/f'plant{length}_report.json').write_text(json.dumps({'instrument_only':True,'aggregate':aggregate}))
  assert json.loads((G/f'plant{length}_report.json').read_text())['aggregate'][q['id']]['all']['mask_groups']>=1
  broken=copy.deepcopy(z);broken[0]['S'][1][d+18]=(a[d+18]+1)%83
  o=exporter(broken,ids,G/f'plant{length}_broken.jsonl',True);r=next(r for r in o if r['trial']==q['trial'] and r['arm']==q['id'] and r['i']==0 and r['j']==1)
  assert not r['mask'] and [12,length] not in r['runs'];finalizer(o,ids)
 return '13/17 mask plants detected; broken plants rejected; altered instrument ciphertexts only'
def main():
 clock('continuation starts; controls before fixtures')
 selectors=json.loads((R/'SELECTORS.json').read_text()); ids=selectors['main'];pilot=selectors['pilot']; fixtures=selectors['fixtures'];replay=selectors['replay_main'];assert ids==c.select(285100000,64)
 assert (G/'main_packets.jsonl').stat().st_size==0
 checks=c.controls()
 # Preserve the interrupted zero-byte file before any new main production.
 (G/'main_packets.jsonl').rename(G/'interrupted_main_empty.jsonl')
 clock('before legal fixtures');f=c.produce(fixtures,'fixture285');fo=exporter(f,fixtures,G/'fixture285_pairs.jsonl');assert fo==independent_rows(f);finalizer(fo,fixtures)
 inject=failure(f,fixtures);plants=control_fixture(f,fixtures)
 clock('controls checkpoint; before pilot revalidation')
 t=time.monotonic();q=load_packets(G/'pilot_packets.jsonl');p=exporter(q,pilot,G/'pilot285_pairs.jsonl');assert p==independent_rows(q);finalizer(p,pilot);pw=audit_witness(q,p); sec=time.monotonic()-t
 q2=c.produce(pilot,'pilot_replay285');assert q2==q; assert exporter(q2,pilot,G/'pilot_replay285_pairs.jsonl')==p
 # Real supplied-key packets exercise all arm machinery, noncommuting actions and guard.
 audit=json.loads((R/'PREPARATION_AUDIT.json').read_text());assert audit['noncommuting_action_packets']==32 and audit['guard_activations']>0
 forecast=2*(json.loads((R/'PILOT.json').read_text())['runtime_seconds']+sec)*10
 controls={'status':'PASS','exhaustive':checks,'fixture_packets':len(f),'failure_injections':inject,'instrument_plants':plants,'pilot_packets':len(q),'pilot_independent_recount':len(p),'pilot_seed_replay':len(q2),'pilot_witnesses':len(pw),'noncommuting_packets':audit['noncommuting_action_packets'],'guard_activations':audit['guard_activations'],'twice_pilot_forecast_seconds':forecast,'scope':'legal fixture and pilot packets use physical verifier; altered instruments intentionally bypass physical legality and are labelled.'}
 save('CONTINUATION_CONTROLS.json',controls);clock('pilot and controls checkpoint')
 elapsed=time.time()-time.mktime(time.strptime(STARTUTC,'%Y-%m-%dT%H:%M:%SZ'))+time.timezone;assert elapsed+forecast+1500<10800
 # Freeze all code, selected draws, controls, source pins and protocol before main packet generation.
 seal={'status':'FROZEN','prior_attempt':'main producer interrupted before writing first packet; selector had been handed to process but no output or score observed','files':[filehash(R/x) for x in ['producer.cjs','census.py','continue285.py','SELECTORS.json','PINS.json','CONTINUATION_CONTROLS.json']],'event':'any pair maximal run >=13 at lags 1..64 after first mismatch and positive prefix','mask':'fixed first mismatch d; four unequal, four equal, four unequal, at least 13 equal; no offset scan','forecast_seconds':forecast}
 save('CONTINUATION_SEAL.json',seal);clock('sealed; before main')
 main=c.produce(ids,'main');out=exporter(main,ids,G/'main285_pairs.jsonl');assert out==independent_rows(main)
 # Closed identities and complete outputs before examining aggregate tables.
 assert len(main)==256 and len(out)==9216
 save('MAIN_CLOSED_SEAL.json',{'status':'CLOSED','identities':len(main),'pair_records':len(out),'packets':filehash(G/'main_packets.jsonl'),'records':filehash(G/'main285_pairs.jsonl'),'freeze':filehash(R/'CONTINUATION_SEAL.json')});clock('main closed; before aggregate')
 agg=finalizer(out,ids);save('MAIN_AGGREGATE.json',agg)
 discord={}
 for arm in c.ARMS[1:]:
  discord[arm]={}
  for event in ['run','mask']:
   pred=lambda x:(x.get('Lmax',0)>=13) if event=='run' else x.get('mask',False)
   tab=collections.Counter((any(pred(x) for x in out if x['trial']==t and x['arm']==arm),any(pred(x) for x in out if x['trial']==t and x['arm']=='TB3')) for t in ids)
   discord[arm][event]={f'arm{a}_control{b}':tab[(bool(a),bool(b))] for a in (0,1) for b in (0,1)}
 save('MAIN_DISCORDANCE.json',discord); witness=audit_witness(main,out);save('MAIN_WITNESSES.json',witness)
 clock('aggregation and witness checkpoint; before replay')
 clean=c.produce(replay,'main_replay285');cleanrows=exporter(clean,replay,G/'main_replay285_pairs.jsonl');original={(q['trial'],q['id']):q for q in main};assert all(q==original[q['trial'],q['id']] for q in clean);assert cleanrows==independent_rows(clean)
 reread=load_packets(G/'main285_pairs.jsonl');assert finalizer(reread,ids)==agg
 # Direct slice checks for every positive and eight fixed earliest negatives per arm.
 negative=[]
 for arm in c.ARMS:
  negative += [r for r in out if r['arm']==arm and r.get('eligible') and not r['mask'] and r['Lmax']<13][:8]
 for r in negative:
  q=original[r['trial'],r['arm']];assert c.row(q,r['i'],r['j'])==r
 save('MAIN_VALIDATION.json',{'status':'PASS','packets':256,'characters':256*1027,'pair_records_both_counters':len(out),'aggregate_from_closed_records':'exact','seed_replay_groups':replay,'seed_replay_packets':len(clean),'positive_run_witnesses':len(witness),'positive_mask_pairs':sum(r.get('mask',False) for r in out),'fixed_negative_pairs':len(negative),'physical_and_pairing':'all packets','doubles':0})
 clock('validation checkpoint')
if __name__=='__main__':main()
