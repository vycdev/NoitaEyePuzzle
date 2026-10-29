"""Saved fixtures, independent physical replay and complete controller rehearsal."""
from common import *
import analysis,stats,physical,copy,csv,io
SAVED=Path('/Users/vycdev/code/NoitaEyePuzzle/results/joint_corner_encoder_20261029/generated/pilot_packets.jsonl')
def fake(seed,n=32,pass_pilot=True):
 out=[]
 for j in range(n):
  for a in ARMS+['TB3']:
   for control in [False,True]:
    z=copy.deepcopy(seed);low=j<max(2,n//16);z.update(id=a,trial=238800000+j,control=control,language='en' if j%2==0 else 'fi',stage='EDITED SAVED REHEARSAL ONLY')
    z.update({k:v+(-1 if low else 1)*max(.001,abs(v)*.01) for k,v in SCALAR_EYE.items()});z.update(S2=60 if low else 70,E8=(.7 if a=='TB3' or not pass_pilot else .2 if low else .25),C6=33,doubles=0,hits={k:True for k in THRESHOLDS},joint=True)
    z.update({k:v+(-.00001 if low else .00001) for k,v in zip(MARGINAL_NAMES,MARGINAL_EYE)});z.update(stats.predicates(z));out.append(z)
 return out

def rehearse(seed):
 ss=fake(seed);p=analysis.pilot(ss);assert p['selected']=='BC4' and p['passing']==ARMS
 # Pilot ranking by p then magnitude then frozen catalogue order.
 big=copy.deepcopy(ss)
 for s in big:
  if s['id']=='SG4':s['E8']-=.02
 assert analysis.pilot(big)['selected']=='SG4'
 fail=analysis.pilot(fake(seed,pass_pilot=False));assert fail['selected'] is None
 goodcap=dict(pass_capability=True,status='REHEARSAL PASS',actual_tied_floors={},by_n={});badcap=dict(pass_capability=False,status='REHEARSAL FAIL',actual_tied_floors={},by_n={})
 assert analysis.route(badcap)['label']=='CAPABILITY FAIL'
 assert analysis.route(goodcap)['pilot']=='AUTHORIZED';assert analysis.route(goodcap,fail)['label']=='NONE'
 assert analysis.route(goodcap,p)['main']=='AUTHORIZED'
 main=analysis.main([s for s in fake(seed,128) if s['id'] in ['BC4','TB3']],'BC4');assert main['pass_binding']
 assert analysis.route(goodcap,p,main)['label']=='CANDIDATE'
 badmain=copy.deepcopy(main);badmain['pass_binding']=False;assert analysis.route(goodcap,p,badmain)['label']=='SHIFT ONLY'
 reject=[]
 c=p['cells']['BC4'];t=p['paired_tests']['BC4']
 for k in [*THRESHOLDS,'doubles','S2','b','p','mean','unknown']:
  cc=copy.deepcopy(c);tt=copy.deepcopy(t)
  if k in THRESHOLDS:cc['card']['structure'][k]['pass']=False
  elif k=='unknown':cc['card']['structure']['closures']['pass']=None
  elif k=='doubles':cc['card']['doubles']=1
  elif k=='S2':cc['S2']['inside']=False
  elif k=='b':cc['card']['scalars']['b']['median']=110.903999999
  elif k=='p':tt['Holm_p']=.01
  elif k=='mean':tt['mean_difference']=0
  assert not analysis.bound(cc,tt)['pass_binding'];reject.append(k)
 # Exact inclusive sign tails, tied floors, zeros, missing and Holm ordering.
 assert stats.paired_shift([1]*7)['p']==2**-7
 assert stats.paired_shift([1]*7+[0]*25)['attainable_raw_floor']==2**-7
 assert stats.paired_shift([0]*32)['p']==1
 assert stats.paired_shift([None,0])['missing']==1
 assert stats.holm([.001,.004,.02])==[.003,.008,.02]
 # Boundary floor: four true hits suffice; UNKNOWN cannot supply the fourth.
 boundary=fake(seed)
 for s in boundary:
  for k in THRESHOLDS:s['hits'][k]=s['trial']<238800004
 assert all(x['pass'] for x in analysis.pilot(boundary)['cells']['BC4']['card']['structure'].values())
 for s in boundary:
  if s['id']=='BC4' and s['trial']==238800003:s['hits']['closures']=None
 assert not analysis.pilot(boundary)['binding']['BC4']['pass_binding']
 # Missing E8 fails binding, but aggregation keeps missing denominator visible.
 missing=fake(seed)
 for s in missing:
  if s['id'] in ARMS:s['E8']=None
 assert analysis.pilot(missing)['selected'] is None
 branches=[('CAPABILITY_FAIL',badcap,None,None),('NONE',goodcap,fail,None),('CANDIDATE',goodcap,p,main),('SHIFT_ONLY',goodcap,p,badmain)]
 exercised=[]
 for label,cap,pil,m in branches:
  d=analysis.route(cap,pil,m);dest=GEN/('finalizer_'+label);report=dest/'notes/MARATHON17_20261029.md'
  payload=analysis.finalize(dest/'results',report,cap,pil,m,d,dict(status='REHEARSAL',scientific_credit=0),ss)
  assert label.replace('_',' ') in report.read_text();assert len(list(csv.DictReader(io.StringIO((dest/'results/CASES.csv').read_text()))))==len(ss)
  assert set(payload)=={'CAPABILITY.json','PILOT.json','MAIN.json','DECISION.json','VALIDATION.json'}
  exercised.append(dict(label=label,production_finalizer=True,receipt_roundtrip=True,scientific_credit=0))
 return dict(status='PASS',saved_payload=True,branches=exercised,capability_stop_and_escalation=True,selection_p_magnitude_catalog_ties=True,individual_binding_rejections=reject,exact_ties_missing_and_strict_p_boundary=True,floor_4_vs3_and_UNKNOWN=True,all_155_and_v3_v5_descriptive_exports=True,production_CSV_and_JSON_and_note=True,no_fresh_scientific_groups=True)

def main():
 clock('Stage2 before saved fixture/physical/analysis/finalizer rehearsal')
 manifest=ROOT/'results/joint_corner_encoder_20261029/GENERATED_MANIFEST.json';got=pin(SAVED);want=next(x for x in json.loads(manifest.read_text())['files'] if x['path']==str(SAVED));assert all(got[k]==want[k] for k in ['bytes','sha256'])
 qs=rows(SAVED);bases=[next(q for q in qs if q['id']=='TB3-S0' and q['language']==l and not q['control']) for l in ['en','fi']]
 jobs=[dict(base=b,job=dict(id=a,trial=b['trial'],control=c,stage='SAVED FIXTURE ONLY')) for b in bases for a in ARMS+['TB3'] for c in [False,True]]
 qq=rows(GEN/'saved_fixtures_packets.jsonl') if (GEN/'saved_fixtures_packets.jsonl').exists() else node('fixture',jobs,'saved_fixtures',600);assert json.loads((GEN/'saved_fixtures_jobs.json').read_text())==jobs;ss=[stats.score(q) for q in qq];ind=load('independent238',ROOT/'results/marathon14_20261029/independent.py');counter=load('counter238',ROOT/'results/lag_shape_redteam_20261029/counter.py');characters=0;checks=0
 for q,s in zip(qq,ss):
  machine=physical.Machine(q['key'])
  for ct,pt in zip(q['S'],q['pt']):
   assert machine.codec(ct)[0]==pt;assert machine.codec(pt,False)[0]==ct;characters+=len(pt)
  for k,v in ind.measure(q,OPEN).items():assert (v is None and s[k] is None) or abs(v-s[k])<1e-9,(k,v,s[k]);checks+=1
  cc,oo=counter.pool(counter.count_packet(q['S']));vv=counter.stats(cc,oo)
  for k,v in zip(MARGINAL_NAMES,vv):assert (v is None and s[k] is None) or v==s[k] or abs(v-s[k])<1e-12
  for drop in [False,True]:
   ir=stats.independent_runs(q['S'],drop);r=s['dropped'] if drop else s;assert all(ir[k]==r[k] for k in ir)
  if q['id']=='TB3' and not q['control']:assert q['S']==next(b for b in bases if b['trial']==q['trial'])['S']
 # Independent scatter implementation must reproduce every tiny hand state.
 for q in rows(GEN/'tiny_hands.json') if False else json.loads((GEN/'tiny_hands.json').read_text()):
  m=physical.Machine(q['key']);out,states=m.codec(q['input'],False,True);assert out==q['out'];assert states==q['states'];assert m.codec(out)[0]==q['input']
 for b in bases:
  same=[q for q in qq if q['trial']==b['trial']];assert len({q['source_hash'] for q in same})==1;assert len({q['base_key_hash'] for q in same})==1
  core=[q['key']['actions'] for q in same if q['id'] in ARMS];assert all(k==core[0] for k in core)
 save('PRECHECK.json',dict(status='PASS',authenticated_saved_packet=got,independent_scatter_packets=len(qq),forward_and_decode_characters=characters*2,characters_per_direction=characters,independent_scalar_cells=checks,independent155_packets=len(qq),independent_run_checks=len(qq)*2,TB3_exact_saved_packet_replays=2,paired_source_and_base_and_candidate_core=True,tiny_hand_states_all_match=True,operational_priority=read('OPERATIONAL_NOTES.json')['priority_probe_own_process_only'],no_fresh238_groups=True))
 save('REHEARSAL.json',rehearse(ss[0]));save('REHEARSAL_SCORES.json',dict(status='SAVED ONLY',packets=len(ss),scientific_credit=0));
 (GEN/'saved_fixture_scores.jsonl').write_text(''.join(json.dumps(clean(s))+'\n' for s in ss))
 clock('Stage2 independent precheck and every controller/finalizer branch checkpoint PASS')
if __name__=='__main__':main()
