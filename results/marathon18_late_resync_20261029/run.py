"""One serial worker. The arm/source settings never adapt to new outcomes."""
from common import *
import copy
from fractions import Fraction
import analysis as A
from physical import verify

def code_files():
 names=['common.py','stats.py','analysis.py','encoders.cjs','worker.cjs','source.cjs','tc109.cjs','physical.py','capability.py','prepare.py','run.py','report.py','MECHANISMS.json','ACCESS.json']
 out=[OUT/x for x in names]
 for n in ['fixtures','source_support']:
  out += [Path(p) for p in rows_io(n) if not str(p).startswith(str(GEN))]
 out += [ROOT/'scripts/marathon8b_card_20261029.py',ROOT/'results/marathon8b_20261029/FINGERPRINT_CARD_V2.json',ROOT/'results/canonical_saved_card_census_20261029/counters.py',ROOT/'results/exact_rational_scalar_census_20261029/scalars.py']
 return sorted(set(out))
def rows_io(n):return json.loads((GEN/(n+'_packets.jsonl.IO.json')).read_text())
def freeze():
 clock('Stage3 before closed study seal')
 cap=read('CAPABILITY.json');assert cap['status']=='PASS','POWER STOP'
 pins=[pin(p) for p in code_files()]
 z=dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),mechanisms=pin(OUT/'MECHANISMS.json'),pins=pins,capability=pin(OUT/'CAPABILITY.json'),preparation=pin(OUT/'PREPARATION.json'),rehearsal=pin(OUT/'REHEARSAL.json'),source_support=pin(OUT/'SOURCE_SUPPORT.json'),prior_exposure='Required historical notes/scalars and saved fixture analyses exposed before seal. New screen/pilot groups not yet generated; no technical blinding claim.')
 assert not (OUT/'STUDY_SEAL.json').exists();save('STUDY_SEAL.json',z)
 return z

def checkpins():
 for p in read('STUDY_SEAL.json')['pins']:assert pin(p['path'])==p,'post-seal modification '+p['path']

def write_scores(qs,path):
 scores=[A.score(q) for q in qs]
 with Path(path).open('x') as f:
  for s in scores:f.write(json.dumps(clean(s),separators=(',',':'))+'\n')
 return scores

def stage(name,trials,arms):
 checkpins();start=clock(name+' before packet draw')
 qs=node('draw',[dict(id=a,trial=t,stage=name,control=False) for t in trials for a in ['TB3',*arms]],name,1800)
 scores=write_scores(qs,GEN/(name+'_scores.jsonl'))
 seal=dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),files=[pin(GEN/(name+'_packets.jsonl')),pin(GEN/(name+'_scores.jsonl'))],study_seal=pin(OUT/'STUDY_SEAL.json'),note='All files closed before arm/reference aggregation or comparison.')
 save(name.upper()+'_CLOSED_SEAL.json',seal)
 chars=0
 for q in qs:chars+=verify(q)
 C=load('counter271audit',ROOT/'results/canonical_saved_card_census_20261029/counters.py');X=load('scalar271audit',ROOT/'results/exact_rational_scalar_census_20261029/scalars.py')
 subset=[]
 for a in ['TB3',*arms]:
  for l in ['en','fi']:
   subset += [q for q in qs if q['id']==a and q['language']==l][:2]
 for q in subset:
  s=next(s for s in scores if s['id']==q['id'] and s['trial']==q['trial']);z=C.lag_count(q['S'])
  assert z['lag_counts']==s['lag_counts'] and z['opportunities']==s['opportunities'] and z['counts']==s['bins'] and z['S2']==s['S2'] and z['E8']==s['E8']
  assert abs(float(X.b(q['S']))-s['b'])<1e-9 and abs(float(X.c6(q['S']))-s['C6'])<1e-9
  assert S_run(s)==S_run_ind(q['S'])
 # Assert paired full source and inherited key/group identities, no per-arm resampling.
 for t in trials:
  g=[q for q in qs if q['trial']==t];assert len({q['source_hash'] for q in g})==1 and len({q['base_key_hash'] for q in g})==1
 final=A.finalizer(scores,name,arms);assert final['status']=='PASS';save(name.upper()+'.json',final['result'])
 save(name.upper()+'_VALIDATION.json',dict(status='PASS',packets=len(qs),physical_characters=chars,independent_counter_packets=len(subset),paired_groups=len(trials),seed_ordinal_trial_rule=True,runtime_reads=rows_io(name),elapsed_seconds=clock(name+' checkpoint')-start))
 assert (clock(name+' budget check')-start)<(3600 if name=='screen' else 5400)
 return final['result']

def S_run(s):return {k:s[k] for k in ['Lmax','N4','N8','RF','run13','returns64']}
def S_run_ind(S):
 import stats
 return {k:v for k,v in stats.independent_runs(S).items() if k!='S2'}

def regenerate(name,arms):
 clock(name+' before clean regeneration');checkpins()
 jobs=json.loads((GEN/(name+'_jobs.json')).read_text());qs=node('draw',jobs,name+'_clean',1800)
 ss=write_scores(qs,GEN/(name+'_clean_scores.jsonl'))
 original_packets=pin(GEN/(name+'_packets.jsonl'));replay_packets=pin(GEN/(name+'_clean_packets.jsonl'))
 original_scores=pin(GEN/(name+'_scores.jsonl'));replay_scores=pin(GEN/(name+'_clean_scores.jsonl'))
 assert original_packets['sha256']==replay_packets['sha256'] and original_scores['sha256']==replay_scores['sha256']
 final=A.finalizer(ss,name,arms)['result'];assert clean(final)==read(name.upper()+'.json')
 save(name.upper()+'_REGENERATION.json',dict(status='PASS',packet_sha256=original_packets['sha256'],score_sha256=original_scores['sha256'],summary_exact=True,packets=len(qs),independent_destination=str(GEN/(name+'_clean_packets.jsonl'))))
 clock(name+' clean regeneration checkpoint')

def run():
 freeze();clock('Stage2 to3 gate checkpoint')
 z=stage('screen',balanced(271020000,16),ARMS)
 if not z['advanced']:save('PILOT.json',dict(status='NOT_RUN',verdict='NONE',reason='No arm passed every independent screen floor',arms={a:'NOT_RUN' for a in ARMS}))
 else:
  clock('Stage4 before pilot protocol seal');checkpins()
  save('PILOT_PROTOCOL.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),arms=z['advanced'],settings=read('MECHANISMS.json')['pilot'],pins=read('STUDY_SEAL.json')['pins'],n=32,trial_start=271100000))
  stage('pilot',balanced(271100000,32),z['advanced'])
 regenerate('screen',ARMS)
 if z['advanced']:regenerate('pilot',z['advanced'])
 clock('Scientific stages complete')
if __name__=='__main__':run()
