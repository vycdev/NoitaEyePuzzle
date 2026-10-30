from study450 import *
import study450 as m
import experiment437 as ex
ex.OLD=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/marathon25_two_sided_returns_20261030')
ARMS=['K0','WF11','WF00','WF10','WFD11','OR0']

def control(z):
 inj=ex.injection();c=z['cells'];return dict(injected397=inj['E8']==0 and inj['S2']==66,K0_E8=.23<=c['K0']['E8']['median']<=.57,OR0_minus_K0_S2=c['OR0']['S2']['median']-c['K0']['S2']['median']>150)

def produce(ss,controls):
 z=m.summary(ss);b,ix=m.resample(ss,465050000);d=m.decide450(z,b,controls)
 compare={a:{'E8':b['metrics'][a]['E8'],'S2':b['metrics'][a]['S2'],'triangle':b['metrics'][a]['triangle_agreements'],'joint':b['metrics'][a]['joint'],'H':b['hazards'][a]['H'],'empirical_E8':z['cells'][a]['E8']['central95'],'empirical_S2':z['cells'][a]['S2']['central95'],'empirical_triangle':z['cells'][a]['triangle_agreements']['central95'],'joint_count':z['cells'][a]['joint'],'n':z['cells'][a]['n'],'pass':b['pass_rates'][a]} for a in z['cells']}
 prose=[f"Verdict: {d['verdict']}; qualifiers: {', '.join(d['qualifiers']) or 'none'}. Failed criteria: {', '.join(d['failed_criteria']) or 'none'}. Original/null bootstrap pass rates: {d['original_pass_rate']:.4f}/{d['null_pass_rate']:.4f}."]
 for a,x in compare.items():
  prose.append(f"{a}: E8 {x['E8']}, S2 {x['S2']}, triangle {x['triangle']}, joint {x['joint_count']}/{x['n']} {x['joint']}, H {x['H']}; empirical central E8/S2/triangle {x['empirical_E8']}/{x['empirical_S2']}/{x['empirical_triangle']}; pass {x['pass']}.")
 return dict(summary=z,resampling=b,decision=d,comparison=compare,prose='\n'.join(prose)+'\n'),ix

def rebuild_fixtures():
 start=clock('empty fixture rebuild');out=GEN/'empty_fixture_rebuild';assert not out.exists();out.mkdir()
 for path in sorted((GEN/'rehearsal').glob('*_result.json')):
  kind=path.name[:-12];ss=rows(GEN/'rehearsal'/(kind+'.jsonl'));co=dict(injected397=kind!='FAILED_CONTROL',K0_E8=True,OR0_minus_K0_S2=True)
  prod,ix=produce(ss,co);old=json.loads(path.read_text());assert prod['summary']==old['summary'] and prod['resampling']==old['resample'] and prod['decision']==old['decision'];(out/(kind+'.json')).write_text(json.dumps(prod,sort_keys=True,allow_nan=False)+'\n');(out/(kind+'.txt')).write_text(prod['prose'])
 corner=json.loads((out/'CORNER.json').read_text());shift=json.loads((out/'SHRINK.json').read_text());assert corner['decision']['verdict']=='CORNER' and shift['decision']['verdict']=='SHRINK'
 save('FIXTURE_REBUILD.json',dict(status='PASS',fixtures=len(list(out.glob('*.json'))),sensitivity='32-group CORNER to SHRINK from per-group shift',seconds=clock('fixture rebuild complete')-start))

def consume(name):
 qs=rows(GEN/(name+'_packets.jsonl'));ss=rows(GEN/(name+'_scores.jsonl'));trials=sorted({q['trial'] for q in qs});m.checked(qs,ss,ARMS[1:],trials)
 z=m.summary(ss);co=control(z);prod,ix=produce(ss,co)
 # Independent detector on all serialized packets.
 node('detector419.cjs',[GEN/(name+'_packets.jsonl'),GEN/(name+'_detector.json')],GEN/(name+'_detector.log'),600)
 (GEN/(name+'_product.json')).write_text(json.dumps(prod,sort_keys=True,allow_nan=False)+'\n');(GEN/(name+'_prose.txt')).write_text(prod['prose']);stream(GEN/(name+'_indices.jsonl'),ix.tolist())
 rebuild=GEN/(name+'_empty_rebuild');assert not rebuild.exists();rebuild.mkdir()
 fresh,ix2=produce(rows(GEN/(name+'_scores.jsonl')),co);assert fresh==prod and np.array_equal(ix,ix2)
 (rebuild/'product.json').write_text(json.dumps(fresh,sort_keys=True,allow_nan=False)+'\n');(rebuild/'prose.txt').write_text(fresh['prose']);assert (rebuild/'product.json').read_bytes()==(GEN/(name+'_product.json')).read_bytes() and (rebuild/'prose.txt').read_bytes()==(GEN/(name+'_prose.txt')).read_bytes()
 save(name.upper()+'_PRODUCT.json',prod);save(name.upper()+'_CONSUMER.json',dict(status='PASS',controls=co,empty_rebuild=True,packets=len(qs),groups=len(trials),pins=[pin(GEN/(name+'_product.json')),pin(GEN/(name+'_prose.txt')),pin(GEN/(name+'_detector.json'))]))
 return prod,co

def run():
 assert read('REHEARSAL.json')['status']=='PASS' and read('FIXTURE_REBUILD.json')['status']=='PASS';start=clock('development before run');m.stage1();assert clock('development checkpoint')-start<=1500
 # complete frozen protocol and actual consumer/fixture source pins
 m.stage2();p=read('PROTOCOL.json');p['step']=465;p['pins'] += [pin(OUT/f) for f in ['pipeline465.py','prepare465.py','source_factory426.cjs','detector419.cjs','independent_detector426.cjs','primary_detector426.cjs']];p['calibration']='exact injected397 E8=0 S2=66, K0 E8 in [.23,.57], OR0 minus K0 median S2 >150';save('PROTOCOL.json',p);checkpins('PROTOCOL.json');clock('protocol frozen before timing')
 begin=clock('timing start');q,s=m.export450('timing',p['timing_trials'],ARMS,1200);prod,co=consume('timing');elapsed=clock('timing full route checkpoint')-begin
 # Only invariant controls on a two-group pilot; K0/OR0 population calibrations apply to main.
 inv=all(q['doubles']==0 for q in s) and ex.injection()['E8']==0 and ex.injection()['S2']==66
 forecast32=2*elapsed*16;forecast24=2*elapsed*12;remaining=min(3600,CAP-clock('pilot forecast')-900);n=32 if forecast32<=remaining else 24 if forecast24<=remaining else 0
 save('TIMING_DECISION.json',dict(status='PASS' if inv and n else 'PILOT_STOP',pilot_groups=2,full_route_seconds=elapsed,doubled_forecast32=forecast32,doubled_forecast24=forecast24,main_allowance=remaining,main_n=n,main_calibrated_controls_not_applied_to_two_groups=True,protocol_controls=co))
 if not inv or not n:return
 trials=balanced(465200000,n);save('COHORT_FREEZE.json',dict(n=n,trials=trials,utc=dt.datetime.now(dt.timezone.utc).isoformat(),before_main_generation=True))
 start=clock('main start');m.export450('main',trials,ARMS,int(remaining));prod,co=consume('main');save('MAIN_COMPLETE.json',dict(status='PASS' if all(co.values()) else 'FAILED_CONTROL',groups=n,seconds=clock('main complete')-start,controls=co));checkpins('PROTOCOL.json')
if __name__=='__main__':globals()[sys.argv[1]]()
