"""Serial pilot, release gate, main, physical validation and independent reporting."""
from runtime727 import *
import sys,itertools,gc
from measure727 import score
from physical727 import physical,null_check
from slow727 import audit,return_audit
from report727 import reports,render,validate
from rebuild727 import rebuild,markdown

def sealed():
 for x in json.loads((D/'FREEZE.json').read_text())['files']:
  p=D/x['path'];assert p.stat().st_size==x['bytes'] and hashlib.sha256(p.read_bytes()).hexdigest()==x['sha256'],x['path']
def stream(path):
 with path.open() as f:
  for x in f:
   if x.strip():yield json.loads(x)
def score_file(src,dst):
 assert not dst.exists();count=0
 with dst.open('x') as f:
  for q in stream(src):f.write(json.dumps(score(q),sort_keys=True,separators=(',',':'))+'\n');count+=1
 return count
def verify(src,rows,slowids,second=False):
 chars=originals=nulls=literal=caps=0;lasttrial=None;parents={}
 for q,r in itertools.zip_longest(stream(src),stream(rows)):
  assert q is not None and r is not None and (q['trial'],q['id'])==(r['trial'],r['id'])
  if q['trial']!=lasttrial:parents={};lasttrial=q['trial']
  if q.get('status')=='CAP':caps+=1;continue
  if q['id'].endswith('_NULL'):null_check(parents[q['id'][:-5]],q);nulls+=1
  else:parents[q['id']]=q;chars+=physical(q,second=second);originals+=1
  if q['trial'] in slowids:audit(q,r);literal+=1
 return dict(originals=originals,characters_encode_and_decode=chars,null_successes=nulls,null_caps=caps,literal_carriers=literal)
def reportstage(name,allocation):
 rows=read(G/(name+'_rows.jsonl'));t=time.monotonic();z=reports(rows,allocation);primary=time.monotonic()-t
 save(G/(name+'_SUMMARY.json'),z);(G/(name+'_TABLES.md')).write_text(render(z));clock(name+'_primary_report_checkpoint');t=time.monotonic();other=rebuild(rows,allocation);assert z==other,'unresolved independent report numerical disagreement';assert render(z)==markdown(other),'unresolved independent Markdown disagreement';independent=time.monotonic()-t
 return z,dict(primary=primary,independent=independent)
def pilot():
 clock('pilot_before');sealed();assert json.loads((D/'CONTROLS.json').read_text())['status']=='PASS' and json.loads((D/'INSTRUMENTS.json').read_text())['status']=='PASS'
 t=run([dict(trial=x,null=True,stage='pilot') for x in A['pilot']],G/'pilot_packets.jsonl');times={'generation':t};clock('pilot_generation_checkpoint');t=time.monotonic();n=score_file(G/'pilot_packets.jsonl',G/'pilot_rows.jsonl');times['score']=time.monotonic()-t;assert n==128;clock('pilot_score_checkpoint')
 t=time.monotonic();physical_result=verify(G/'pilot_packets.jsonl',G/'pilot_rows.jsonl',set(),second=True);times['physical_and_null']=time.monotonic()-t;assert physical_result['originals']==64;clock('pilot_physical_checkpoint')
 t=time.monotonic();literal_result=verify_literal(G/'pilot_packets.jsonl',G/'pilot_rows.jsonl',set(A['pilot']));times['slow']=time.monotonic()-t;clock('pilot_slow_checkpoint')
 t=time.monotonic()
 for packet,row in itertools.zip_longest(stream(G/'pilot_packets.jsonl'),stream(G/'pilot_rows.jsonl')):
  if packet.get('status')!='CAP':return_audit(packet['S'],row)
 times['return_only_rebuild']=time.monotonic()-t;clock('pilot_return_only_checkpoint')
 # FourEN/fourFI DISTINCT pilot blocks, allfourroles, new initiallyempty directory.
 chosen=[];quota={'en':4,'fi':4}
 for x in A['pilot']:
  lang='en' if x%9<3 else 'fi'
  if quota[lang]:chosen.append(x);quota[lang]-=1
 replaydir=G/'pilot_replay_empty';assert not replaydir.exists();replaydir.mkdir();t=run([dict(trial=x,null=True,stage='pilot') for x in chosen],replaydir/'packets.jsonl');times['seed_replay']=t;again=read(replaydir/'packets.jsonl');assert again==[q for q in stream(G/'pilot_packets.jsonl') if q['trial'] in set(chosen)];clock('pilot_replay_checkpoint')
 P=dict(main=A['pilot'],null_subset=A['pilot'],bootstrap_seed=A['bootstrap_seed']);z,rt=reportstage('pilot',P);times.update(report=rt['primary'],report_rebuild=rt['independent']);clock('pilot_reports_checkpoint')
 # Generation forecast conservatively uses64x everypilot block (bothnulls in everyblock),
 # though main hasnulls in only25%; all validation and full-size report costs included.
 instrument=json.loads((D/'INSTRUMENTS.json').read_text());maxreport=max(sum(x.values()) for x in instrument['timings'].values());gen=times['generation']*(2048/32);sc=times['score']*(5120/128);phys=times['physical_and_null']*(4096/64);sl=times['slow']*(64/128);ret=times['return_only_rebuild']*(5120/128);forecast=gen+sc+phys+sl+ret+times['seed_replay']+maxreport
 remaining=clock('pilot_budget_release_before');release=2*forecast+1500<remaining
 result=dict(status='PASS' if release else 'BUDGET_EXCEEDED',blocks=32,carriers=128,allocation=physical_result,slow_audits=literal_result,replay_blocks=chosen,replay_carriers=len(again),times=times,main_forecast=dict(generation=gen,score=sc,physical_and_null=phys,literal=sl,all_carrier_returns=ret,seed_replay=times['seed_replay'],full_report_and_rebuild=maxreport,total=forecast,twice_plus_delivery=2*forecast+1500,remaining=remaining),release_rule='controlsPASS+instrumentsPASS+2*forecast+1500<remaining; no naturalcount or WFwin gate')
 save(D/'PILOT.json',result);clock('pilot_checkpoint');print(json.dumps(result),flush=True)
 if not release:raise SystemExit(2)
def verify_literal(src,rows,ids):
 n=0
 for q,r in itertools.zip_longest(stream(src),stream(rows)):
  if q['trial'] in ids and q.get('status')!='CAP':audit(q,r);n+=1
 return n
def generate():
 clock('main_generation_before');sealed();assert json.loads((D/'PILOT.json').read_text())['status']=='PASS';t=time.monotonic();null=set(A['null_subset']);run([dict(trial=x,null=x in null,stage='main') for x in A['main']],G/'main_packets.jsonl');n=caps=0
 for q in stream(G/'main_packets.jsonl'):n+=1;caps+=q.get('status')=='CAP'
 assert n==5120;save(D/'GENERATION.json',dict(status='PASS',carriers=n,originals=4096,null_attempts=1024,null_caps=caps,seconds=time.monotonic()-t,sha256=hashlib.sha256((G/'main_packets.jsonl').read_bytes()).hexdigest()));clock('main_generation_checkpoint')
def scoring():
 clock('main_score_before');sealed();t=time.monotonic();n=score_file(G/'main_packets.jsonl',G/'main_rows.jsonl');assert n==5120;save(D/'SCORE.json',dict(status='PASS',rows=n,seconds=time.monotonic()-t,sha256=hashlib.sha256((G/'main_rows.jsonl').read_bytes()).hexdigest()));clock('main_score_checkpoint')
def validation():
 clock('main_validation_before');sealed();t=time.monotonic();z=verify(G/'main_packets.jsonl',G/'main_rows.jsonl',set(A['audit']));assert z['originals']==4096 and z['characters_encode_and_decode']==4096*1027 and z['null_successes']+z['null_caps']==1024;audit_caps=sum(q.get('status')=='CAP' and q['trial'] in set(A['audit']) for q in stream(G/'main_packets.jsonl'));assert z['literal_carriers']==64-audit_caps
 z['physical_literal_seconds']=time.monotonic()-t;clock('main_physical_literal_checkpoint');replaydir=G/'main_replay_empty';assert not replaydir.exists();replaydir.mkdir();t=time.monotonic();run([dict(trial=x,null=True,stage='main') for x in A['replay']],replaydir/'packets.jsonl');again=read(replaydir/'packets.jsonl');assert again==[q for q in stream(G/'main_packets.jsonl') if q['trial'] in set(A['replay'])]
 saved={(r['trial'],r['id']):r for r in stream(G/'main_rows.jsonl') if r['trial'] in set(A['replay'])}
 for q in again:assert json.loads(json.dumps(score(q)))==saved[q['trial'],q['id']]
 z.update(status='PASS',replay_seconds=time.monotonic()-t,replay_blocks=A['replay'],replay_carriers=len(again),literal_blocks=A['audit'],scope='directphysicalencode/decode all4096;nullconstraints all1024attempts;literalpassage/floor/graph/return/everyrun64carriers;all4rolesseedreplay8distinctbalancedblocks');save(D/'VALIDATION.json',z);clock('main_validation_checkpoint')
def reporting():
 clock('main_report_before');sealed();z,times=reportstage('main',A);save(D/'SUMMARY.json',z);(D/'TABLES.md').write_text(render(z));save(D/'REPORT_REBUILD.json',dict(status='PASS',every_JSON_Markdown_field='independent equal after fixed10decimalserialization',resamples=2000,seconds=times,endpoint='nearest-rank ceil(p*n)-1'));clock('main_report_checkpoint')
if __name__=='__main__':
 try:{'pilot':pilot,'generate':generate,'score':scoring,'validate':validation,'report':reporting}[sys.argv[1]]()
 except Exception as e:
  save(D/('FAILURE_'+sys.argv[1]+'.json'),dict(status='FAILED_CONTROL' if isinstance(e,AssertionError) else 'HARNESS_FAILURE',stage=sys.argv[1],utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),exception=repr(e)));raise
