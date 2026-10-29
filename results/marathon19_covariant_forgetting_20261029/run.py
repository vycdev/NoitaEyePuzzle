"""Sealed screen, actual tied-score capability and at-most-two-arm pilot."""
from common import *
import copy,random
from baseline import S,scores,close,cells
from physical import verify
def flags(c,ref,n,pilot=False):
 need=math.ceil(.1*n)
 f={k:c['card']['structure'][k]['hits'][0]>=need for k in THRESHOLDS}
 f.update(no_doubles=c['card']['doubles']==0,b=c['card']['scalars']['b']['pass'],C6=c['C6']['inside'],S2=c['S2']['inside'])
 if not pilot:f['E8_below_K0']=c['E8']['n']==n and c['E8']['median']<ref['E8']['median']
 return f
def decision(cs,ss,arms,n,pilot=False):
 assert set(cs)=={'K0','TB3',*arms}
 fs={a:flags(cs[a],cs['K0'],n,pilot) for a in arms}
 if pilot:
  tests={a:sign(diffs(ss,a)) for a in arms};adjusted=S.holm([tests[a]['p'] for a in arms])
  for a,p in zip(arms,adjusted):tests[a]['Holm_p']=p;fs[a]['binding_sign']=p<.01
  return dict(flags=fs,tests=tests,verdict={a:'CANDIDATE' if all(fs[a].values()) else 'PARTIAL' for a in arms})
 eligible=[a for a in arms if all(fs[a].values())]
 decrease={a:float(statistics.median(diffs(ss,a))) for a in arms}
 chosen=sorted(eligible,key=lambda a:(-decrease[a],arms.index(a)))[:2]
 return dict(flags=fs,eligible=eligible,advanced=chosen,median_paired_decrease=decrease,verdict='ADVANCE' if chosen else 'NONE')
def validate_score_set(ss,trials,arms,nulls):
 ids=['K0','TB3',*arms];expected={(a,t) for a in ids for t in trials}
 if nulls:expected|={(a+'_NULL',t) for a in ids for t in trials}
 assert len(ss)==len(expected) and {(s['id'],s['trial']) for s in ss}==expected,'missing/duplicate/extra score'
 for s in ss:
  assert len(s['lag_counts'])==len(s['opportunities'])==64 and s['S2']==sum(s['lag_counts'][:32])
  assert all(0<=x<=y for x,y in zip(s['lag_counts'],s['opportunities']))
 for a in ids:assert sum(s['id']==a and s['language']=='en' for s in ss)==len(trials)//2
def rehearse():
 def fake(hits,n=32,e8=.3):
  return dict(n=n,card=dict(structure={k:dict(hits=[hits,hits]) for k in THRESHOLDS},doubles=0,scalars=dict(b=dict(pass_=True,**{'pass':True}))),C6=dict(inside=True),S2=dict(inside=True),E8=dict(n=n,median=e8))
 c=fake(3);r=fake(4,e8=.5);assert not all(flags(c,r,32).values());c=fake(4);assert all(flags(c,r,32).values())
 c['card']['doubles']=1;assert not all(flags(c,r,32).values())
 assert sign([Fraction(1),-Fraction(1),Fraction(0)])['p']==.75
 assert sign([Fraction(0)]*32)['raw_floor']==1
 assert sign([Fraction(1)]*8+[Fraction(0)]*24)['raw_floor']*2==.0078125
 assert S.holm([.001,.009])==[.002,.009]
 f=flags(fake(4),r,32,pilot=True);assert 'E8_below_K0' not in f and all(f.values())
 try:validate_score_set([],balanced(295099000,16),['a'],False);raise RuntimeError('empty accepted')
 except AssertionError:pass
 save('POLICY_REHEARSAL.json',dict(status='PASS',branches=['ceil(.1*32)=4, three rejects/four passes','doubles reject','exact ties','all-tie floor1','8-nonzero Holm2 floor .0078125','Holm monotonicity','pilot no median shortcut','empty/incomplete rejection']))
def independent(qs,ss):
 C=load('indcounter295',ROOT/'results/canonical_saved_card_census_20261029/counters.py');X=load('indscalar295',ROOT/'results/exact_rational_scalar_census_20261029/scalars.py')
 by={(s['id'],s['trial']):s for s in ss};count=0
 for a in dict.fromkeys(q['id'] for q in qs):
  for lang in ['en','fi']:
   q=next(q for q in qs if q['id']==a and q['language']==lang);s=by[a,q['trial']];z=C.lag_count(q['S'])
   assert z['S2']==s['S2'] and z['E8']==s['E8'] and z['lag_counts']==s['lag_counts'] and z['opportunities']==s['opportunities'] and z['counts']==s['bins']
   assert abs(float(X.b(q['S']))-s['b'])<1e-9 and abs(float(X.c6(q['S']))-s['C6'])<1e-9
   r=S.independent_runs(q['S'])
   for k in r:assert r[k]==s[k]
   m=C.marginals(z['counts'],z['bin_opportunities'])
   for v,k in zip(m,MARGINAL_NAMES):assert (v is None and s[k] is None) or abs(v-s[k])<1e-12
   assert s['mask_template']==([q['S'][0][t]==q['S'][1][t] for t in range(49)]==[True]*24+[False]*4+[True]*4+[False]*4+[True]*13)
   count+=1
 return count
def verify_nulls(qs):
 from collections import Counter
 by={(q['id'],q['trial']):q for q in qs};z=[]
 for q in qs:
  if not q['control']:continue
  p=by[q['parent_id'],q['trial']];T=q['S'];S0=p['S'];P=q['null_receipt']['P'];assert sorted(P)==list(range(83))
  for i in range(9):
   assert Counter(T[i])==Counter(S0[i]) and T[i][:OPEN[i]+1]==S0[i][:OPEN[i]+1] and all(x!=y for x,y in zip(T[i],T[i][1:]))
  for h in p['H']:
   for i,start in [(h['i'],h['start']),(h['j'],h['other_start'])]:assert T[i][start:start+h['length']]==[P[a] for a in S0[i][start:start+h['length']]]
  z.append(dict(id=q['id'],trial=q['trial'],**{k:q['null_receipt'][k] for k in ['changed','free_positions','accepted','protected_blocks']}))
 return z
def checkpins():
 for p in read('STUDY_SEAL.json')['pins']:assert pin(p['path'])==p,'scientific code/input changed: '+p['path']
def stage(name,trials,arms,nulls=False,aggregate=True):
 checkpins();start=clock(name+' before draw')
 save(name.upper()+'_PROTOCOL.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),trials=trials,arms=arms,n=len(trials),nulls=nulls,source='unchanged271 A+BE3',study=pin(OUT/'STUDY_SEAL.json')))
 qs=node([dict(id=a,trial=t,stage=name,control=False,make_null=nulls) for t in trials for a in ['K0','TB3',*arms]],name)
 ss=scores(qs);validate_score_set(ss,trials,arms,nulls);close(name,qs,ss)
 chars=sum(verify(q) for q in qs if not q['control']);checked=independent(qs,ss);nc=verify_nulls(qs)
 for t in trials:
  g=[q for q in qs if q['trial']==t and not q['control']];assert len({q['source_hash'] for q in g})==len({q['base_key_hash'] for q in g})==1
 originals=[s for s in ss if not s['control']];cs=cells(originals)
 if aggregate:
  result=dict(status='PASS',cells=cs,**decision(cs,originals,arms,len(trials),name=='pilot'));save(name.upper()+'.json',result)
 else:result=dict(status='PASS',cells=cs);save(name.upper()+'.json',result)
 if nulls:save(name.upper()+'_NULLS.json',dict(status='PASS',cells=cells([s for s in ss if s['control']]),controls=nc,inference='Descriptive block-conditioned controls; no chain-mixing or language-recovery claim.'))
 save(name.upper()+'_VALIDATION.json',dict(status='PASS',packets=len(qs),physical_characters=chars,independent_counter_packets=checked,nulls_verified=len(nc),paired_groups=len(trials),runtime_reads=json.loads((GEN/(name+'_packets.jsonl.IO.json')).read_text()),elapsed_seconds=clock(name+' checkpoint')-start))
 return result,qs,ss
def capability(arms,calibration,base):
 from scipy.stats import beta
 clock('5 before actual tied-floor and planted count-shift power')
 actual={}
 for a in arms:
  d=diffs(calibration,a);m=sum(x!=0 for x in d);actual[a]=dict(n=32,nonzero=m,ties=32-m,raw_floor=2.**-m,Holm_worst_floor=min(1,len(arms)*2.**-m))
 r=random.Random(295900000);by={l:[s for s in base if s['language']==l] for l in ['en','fi']};detected=0;ties={};moves=[]
 for rep in range(2048):
  d=[]
  for lang in ['en','fi']:
   for _ in range(16):
    s=r.choice(by[lang]);n=s['S2'];move=min(sum(s['lag_counts'][:8]),n//10+(r.random()<(n%10)/10));assert move<=sum(s['opportunities'][8:32])-sum(s['lag_counts'][8:32]);d.append(Fraction(move,n));moves.append(float(d[-1]))
  test=sign(d);detected+=min(1,len(arms)*test['p'])<.01;ties[test['ties']]=ties.get(test['ties'],0)+1
 lower=float(beta.ppf(.05,detected,2048-detected+1)) if detected else 0
 ok=lower>=.8 and all(t['Holm_worst_floor']<.01 for t in actual.values())
 save('CAPABILITY.json',dict(status='PASS' if ok else 'POWER STOP',successes=detected,reps=2048,power=detected/2048,lower95=lower,actual_tied_floors=actual,tie_histogram=ties,mean_planted_shift=statistics.mean(moves),scope='Strongly paired .10 late count-shift measurement control, balanced whole K0 groups; not a physical cipher or power for arbitrary noisy mechanism effects. Actual32 ties use separate fresh calibration, with no significance test or arm reselection.'))
 clock('5 power checkpoint');return ok
def run():
 clock('3 exact toy checkpoint');toy=read('TOY.json');assert toy['status']=='PASS';arms=toy['survivors'];assert len(arms)>=3
 rehearse();clock('4 before selection and scientific seal')
 protocol=dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),survivors=arms,screen=dict(n=16,start=295100000,threshold='each six floors>=ceil(.1*n)=2, zero doubles; empirical central95 b,C6,S2 contains published110.9041095890411,32.50913242009129,66; median arm E8 below paired K0 median',selection='at most2 passing arms by median exact paired K0-minus-arm E8 decrease descending, then catalogue order'),null='each original gets a matched block-preserving label permutation and residual shuffle with original openings, synthetic isomorph blocks, body histograms and no doubles preserved',capability=dict(calibration_n=32,start=295150000,reps=2048,lower95_at_least=.8,actual_tied_Holm_floor_below=.01),pilot=dict(n=32,start=295200000,alpha=.01,test='one-sided exact rational sign test K0 E8 minus arm E8; remove exact ties; Holm over advanced arms; carry six floors at ceil(.1*32)=4 plus doubles,b,C6,S2 checks'),verdict='CANDIDATE iff pilot passes; PARTIAL if advanced after floors and E8 move but pilot fails; NONE if no arm advances or power stops',source='unchanged271 source/encoder/scorer; only new trial namespace295 and declared read-side arms',no_eye_input=True)
 save('SELECTION_PROTOCOL.json',protocol)
 input_paths=json.loads((GEN/'confound_packets.jsonl.IO.json').read_text())
 input_paths+=[str(ROOT/'scripts/marathon8b_card_20261029.py'),str(PRIOR/'stats.py'),str(SP/'physical.py'),str(ROOT/'results/canonical_saved_card_census_20261029/counters.py'),str(ROOT/'results/exact_rational_scalar_census_20261029/scalars.py')]
 input_paths=[p for p in sorted(set(input_paths)) if not p.startswith(str(OUT))]
 save('INPUTS.json',dict(pins=[pin(p) for p in input_paths],scope='Exact runtime dependency closure and public-book pins from synthetic confound generation, plus counters; no Eye arrays.'))
 files=['common.py','encoders.cjs','worker.cjs','block_null.cjs','physical.py','baseline.py','run.py','ACCESS.json','CATALOG.json','TOY.json','SELECTION_PROTOCOL.json','INPUTS.json']
 save('STUDY_SEAL.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),pins=[pin(OUT/n) for n in files]+read('INPUTS.json')['pins'],before_first_screen_draw=True))
 scr,_,ss=stage('screen',balanced(295100000,16),arms,True);advanced=scr['advanced']
 if not advanced:
  save('CAPABILITY.json',dict(status='NOT_RUN',reason='No screen-passing arm; predeclared selection gate.'))
  save('PILOT.json',dict(status='NOT_RUN',reason='No screen-passing arm; predeclared selection gate.',p_values=None,verdict='NONE'))
 else:
  cal,_,css=stage('calibration',balanced(295150000,32),advanced,False,False)
  if not capability(advanced,[s for s in css if not s['control']],[s for s in ss if s['id']=='K0']):save('PILOT.json',dict(status='NOT_RUN',reason='Planted count-shift capability or actual tied-floor fails.',p_values=None,verdict='NONE'))
  else:stage('pilot',balanced(295200000,32),advanced,True)
 clock('5 scientific stages checkpoint')
if __name__=='__main__':run()
