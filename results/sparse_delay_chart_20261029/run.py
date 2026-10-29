from common import *
import copy
from fractions import Fraction
import decisions as D
from physical import verify
def codepins():
 return [pin(p) for p in sorted(OUT.iterdir()) if p.suffix in ['.py','.cjs','.cpp','.md']]+[pin(OUT/'PROTOCOL.json'),pin(OUT/'ACCESS.json')]
def checkpins():
 for p in read('STUDY_SEAL.json')['pins']:assert pin(p['path'])==p,'postfreeze change '+p['path']
def rehearsal(name,kind,arms):
 # Known historical outcomes used solely as an exporter/controller schema fixture.
 src=rows(PRIOR/'generated/screen_scores.jsonl');tb=[s for s in src if s['id']=='TB3'];n={'development':8,'screen':16,'pilot':32}[kind];g=[]
 for lang in ['en','fi']:
  old=[s for s in tb if s['language']==lang]
  for i in range(n//2):
   x=copy.deepcopy(old[i%len(old)]);x['trial']=900000000+(0 if lang=='en' else 1000)+i;g.append(x)
 ss=[]
 for a in ['TB3',*arms]:
  for s in g:x=copy.deepcopy(s);x['id']=a;ss.append(x)
 D.rehearse(name,ss,kind,arms)
def independent(qs,ss):
 C=load('counter283',ROOT/'results/canonical_saved_card_census_20261029/counters.py');X=load('scalar283',ROOT/'results/exact_rational_scalar_census_20261029/scalars.py');subset=[]
 for a in sorted({q['id'] for q in qs}):
  for l in ['en','fi']:subset += [q for q in qs if q['id']==a and q['language']==l][:1]
 for q in subset:
  s=next(s for s in ss if s['id']==q['id'] and s['trial']==q['trial']);z=C.lag_count(q['S']);assert z['lag_counts']==s['lag_counts'] and z['opportunities']==s['opportunities'] and z['counts']==s['bins'] and z['S2']==s['S2'] and z['E8']==s['E8']
  assert abs(float(X.b(q['S']))-s['b'])<1e-9 and abs(float(X.c6(q['S']))-s['C6'])<1e-9
  m=C.marginals(z['counts'],z['bin_opportunities'])
  for v,k in zip(m,MARGINAL_NAMES):assert (v is None and s[k] is None) or abs(v-s[k])<1e-12
 return len(subset)
def stage(name,trials,arms,kind=None,diagnostics=False):
 checkpins();start=clock(name+' before draw');kind=kind or name
 rehearsal(name.upper()+'_REHEARSAL.json',kind,arms)
 ids=['TB3',*arms]+(['TB8','SP0'] if diagnostics else [])
 qs=node([dict(id=a,trial=t,stage=name,control=False) for t in trials for a in ids],name,1800)
 # Per-packet scores only. No comparison/selection occurs until closed seal.
 main=[q for q in qs if q['id'] not in ['TB8','SP0']];ss=D.scores(main)
 path=GEN/(name+'_scores.jsonl')
 with path.open('x') as f:
  for s in ss:f.write(json.dumps(clean(s),separators=(',',':'))+'\n')
 save(name.upper()+'_CLOSED_SEAL.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),files=[pin(GEN/(name+'_packets.jsonl')),pin(path)],study=pin(OUT/'STUDY_SEAL.json'),rehearsal=pin(OUT/(name.upper()+'_REHEARSAL.json')),status='CLOSED BEFORE AGGREGATION'))
 chars=sum(verify(q) for q in qs);nind=independent(main,ss)
 for t in trials:
  group=[q for q in qs if q['trial']==t];assert len({q['source_hash'] for q in group})==len({q['base_key_hash'] for q in group})==1
 if diagnostics:
  checks=[]
  for t in trials:
   by={q['id']:q for q in qs if q['trial']==t};zero=by['SP0'];eight=by['TB8'];sixteen=by['TB3'];assert zero['S']==eight['S']
   # Direct immutable fixed-action physical reference; no chart, no guard call.
   outputs=[]
   for p in zero['pt']:
    deck=zero['key']['deck'].copy();out=[]
    for a in p:out.append(deck[zero['key']['read'][a]]);deck=[deck[i] for i in zero['key']['actions'][a]]
    outputs.append(out)
   assert outputs==zero['S']
   checks.append(dict(trial=t,TC8_exact=True,TB3_TC16_exact=zero['S']==sixteen['S'],characters_different=sum(a!=b for x,y in zip(zero['S'],sixteen['S']) for a,b in zip(x,y))))
  save('ZERO_CHART_CONTROL.json',dict(TC8_status='PASS',requested_TB3_TC16_status='FAIL: INCOMPATIBLE FROZEN CORES',checks=checks,TC8_cases=len(checks),TB3_TC16_exact=sum(c['TB3_TC16_exact'] for c in checks),explanation='Actual RA12 persistent TC8 and matched271 TB3-S0 TC16 retained. k=0 cannot reproduce TC16 without changing another frozen component. This is a task baseline inconsistency, not a chart implementation fix or statistical exclusion.'))
 result=D.finalize(ss,kind,arms);assert result['status']=='PASS',result;save(name.upper()+'.json',result)
 save(name.upper()+'_VALIDATION.json',dict(status='PASS',packets=len(qs),physical_characters=chars,independent_packets=nind,paired_groups=len(trials),all_groups_source_key_matched=True,runtime_reads=json.loads((GEN/(name+'_packets.jsonl.IO.json')).read_text()),elapsed_seconds=clock(name+' checkpoint')-start))
 checkpins();return result,qs,ss
def capability(arms,calibration,base):
 import numpy as np
 from scipy.stats import beta
 clock('Stage4 before power and actual tied-score floor');rng=np.random.default_rng(283900000);groups={l:[s for s in base if s['language']==l] for l in ['en','fi']};success=0;ties={};mins=[]
 for rep in range(2048):
  dif=[]
  for l in ['en','fi']:
   for i in rng.integers(0,len(groups[l]),16):
    s=groups[l][i];n=s['S2'];move=min(sum(s['lag_counts'][:8]),n//10+int(rng.random()<(n%10)/10));assert move<=sum(s['opportunities'][8:32])-sum(s['lag_counts'][8:32]);dif.append(Fraction(move,n))
  t=D.sign(dif);p=min(1,len(arms)*t['p']);success+=p<.01;ties[t['ties']]=ties.get(t['ties'],0)+1;mins.append(t['nonzero'])
 floor={a:D.sign(D.differences([s for s in calibration if s['id']==a],[s for s in calibration if s['id']=='TB3'])) for a in arms}
 for z in floor.values():z['actual_Holm_floor']=min(1,len(arms)*z['raw_floor'])
 lower=float(beta.ppf(.05,success,2048-success+1)) if success else 0;ok=lower>=.8 and all(z['actual_Holm_floor']<.01 for z in floor.values())
 save('CAPABILITY.json',dict(status='PASS' if ok else 'POWER STOP',successes=success,reps=2048,capability=success/2048,lower95=lower,tie_histogram=ties,minimum_control_nonzero=min(mins),actual_tied_floors=floor,scope='271-style strongly paired .10 count-shift measurement control using whole matched development TB3 groups; not mechanism-variance power or a physical cipher. Actual32-group calibration uses a separate fresh namespace.'))
 clock('Stage4 power checkpoint');return ok
def regenerate(name,arms,kind,diagnostics=False):
 clock(name+' before clean regeneration');checkpins();jobs=json.loads((GEN/(name+'_jobs.json')).read_text());qs=node(jobs,name+'_replay',1800);orig=pin(GEN/(name+'_packets.jsonl'));replay=pin(GEN/(name+'_replay_packets.jsonl'));assert orig['sha256']==replay['sha256']
 ss=D.scores([q for q in qs if q['id'] not in ['TB8','SP0']]);assert clean(ss)==rows(GEN/(name+'_scores.jsonl'));assert clean(D.finalize(ss,kind,arms))==read(name.upper()+'.json')
 save(name.upper()+'_REPRODUCTION.json',dict(status='PASS',packets=len(qs),packet_sha256=orig['sha256'],scores_exact=True,summary_exact=True));clock(name+' clean regeneration checkpoint')
def run():
 clock('Stage2 before scientific code seal');assert read('THEORY.json')['status']=='EXACT CONDITIONAL PASS';assert not (OUT/'STUDY_SEAL.json').exists()
 rehearsal('DEVELOPMENT_PRESEAL_REHEARSAL.json','development',ARMS)
 save('STUDY_SEAL.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),pins=codepins(),selection_seal=pin(OUT/'SELECTION_SEAL.json'),theory=pin(OUT/'THEORY.json'),note='Stage2 driver completed after pre-draw selection seal; no previously sealed scientific file changed; all code now fixed before first development packet. Prior files remain read-only.'))
 dev,qs,ss=stage('development',balanced(283010000,8),ARMS,diagnostics=True)
 selected=dev['selected']
 if not selected:
  save('SCREEN.json',dict(status='NOT_RUN',verdict='FRONTIER: NO JOINT CELL',reason='No development cell meets all six >=2/8 structure floors and zero doubles',selected=[]));save('PILOT.json',dict(status='NOT_RUN',reason='Development gate failed; Stages3-4 skipped',p_values=None))
 else:
  clock('Stage3 before frozen fresh screen');save('SCREEN_PROTOCOL.json',dict(selected=selected,n=16,trials=balanced(283100000,16),study=pin(OUT/'STUDY_SEAL.json')))
  scr,_,_=stage('screen',balanced(283100000,16),selected);advanced=scr['advanced']
  if not advanced:save('PILOT.json',dict(status='NOT_RUN',reason='No screen-passing arms',verdict='NONE',p_values=None))
  else:
   clock('Stage4 before fresh32 calibration seal');cal,_,css=stage('calibration',balanced(283150000,32),advanced,kind='pilot')
   if not capability(advanced,css,[s for s in ss if s['id']=='TB3']):save('PILOT.json',dict(status='NOT_RUN',verdict='POWER STOP'))
   else:
    save('PILOT_PROTOCOL.json',dict(advanced=advanced,n=32,trials=balanced(283200000,32),capability=pin(OUT/'CAPABILITY.json'),alpha=.01,no128_main=True));stage('pilot',balanced(283200000,32),advanced)
   regenerate('calibration',advanced,'pilot')
   if (GEN/'pilot_jobs.json').exists():regenerate('pilot',advanced,'pilot')
  regenerate('screen',selected,'screen')
 regenerate('development',ARMS,'development',True);clock('Scientific stages complete')
if __name__=='__main__':run()
