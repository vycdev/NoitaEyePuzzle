from common748 import *
from controls748 import fixtures,mutants,seal_controls,selector_and_resample_controls
from power748 import controls as powercontrols
from study748 import jobs,worker,audit
def run():
 clock('preflight_before');protocol=dict(step=748,start=load(P/'START.json'),shape_doses=DOSES,reference_arms=['K0','R_6_3'],flat_rule='mean raw total2-12<=150; inclusive lower placement Eye132>=.10; median Omega in[.30,.60]',selection='Smallest flat dose per shape; carry<=2 by largest paired median J change, larger C5 count, smaller sigma',screen=dict(n=64,base=748100000,nulls=0,stage_cap_seconds=2700),pilot=dict(n=128,base=748200000,nulls=32,stage_cap_seconds=1500),main=dict(n=1024,base=748300000,nulls=512,stage_cap_seconds=2700,shrink='512/256 only if doubled pilot forecast plus validation exceeds45min'),no_flat='NO_FLAT_DOSE; stop before pilot',instrument='R63 C5 above K0 exactpairedp<.01 and K0 total above R63 exact paired signp<.01',power='Exact necessary-test allocation cap; independent/nested fixed-margin planning tables report-only unless coupling plausibly binds; no rare count gate. Empirical whole-block simulation through real count finalizer includes hold branch; bind structural reachability, report attained probability.',label_order=['FAILED_CONTROL','INCOMPLETE','NO_FLAT_DOSE','INSTRUMENT_WEAK','UNPOWERED','FLAT_GAINS','FLAT_HOLDS','LEVEL_COSTS_MAP','LEVEL_COSTS_CORNER','MIXED'],J_rule='paired median J>=-5',hold='one-sided95 paired score lower bound>=-.02, nominal coverage; exact marginal binomial intervals and paired tests separately',C5='unchanged five floors, inclusive45..95 and occupancy gates, no b gate',Omega='735:defined n>=1024 and doubled inclusive addone tail<=.002',repairs='Before main no-value logged without count; aftermain2 no-value unchanged-values fixes,2 wrong-value fresh-redraw logic fixes,3 identical-value formatting fixes; third logic FAILED_CONTROL',validation='All original/null composite physical roundtrips;16balanced slow blocks with independent floors/BFS/gaps;8seed full-object hashes;every table and2000whole-block resamples empty rebuild',posthoc=['statistic exposed730 and selected afterward','150 ceiling after knownK0/R63 levels','new shapes'],excluded=['running744 and747 notes/results','raw Eye','scratch','rival_scale_discovery generated'],no_Eye_key_bits=True)
 protocol['screen']['base']=748500000;protocol['screen']['valid_stage']='screen_redraw';protocol['correction']='One arithmetic-median logic correction; initial automated screen excluded, all affected new-key studies redrawn. Laws/doses/thresholds unchanged.'
 save('PROTOCOL.json',protocol);fixtures();mutants();selector_and_resample_controls();powercontrols()
 assert load(P/'LEGALITY.json')['status']=='PASS' and load(P/'IID_SIMULATION.json')['status']=='PASS'
 rs,meta=worker('adapter_controls_redraw',jobs('adapter_controls_redraw',2,ORDER,2,748470000),600)
 # Exercise all actual nine-body scoring, null transport, physical and slow consumers.
 val=audit('adapter_controls_redraw',[q['trial'] for q in load(G/'adapter_controls_redraw/jobs.json')]);save('ADAPTER_CONTROLS.json',dict(status='PASS',actual_nine_body_all17arms=True,run=meta,validation=val,excluded_from_screen=True))
 # Exact saved counter reconciliation against735 is descriptive and gates nothing.
 saved=load(P/'SAVED_GAPS.json');c=load(ROOT/'results/gap_parity_signature_20261030/CENSUS_644.json');checks=[]
 for a in ('K0','R_6_3'):
  x=saved['all4096_short_means'][a];y=c['644/'+a+'/all/all']['raw']['gap_means'];assert x==y;checks.append(dict(arm=a,means_match_exactly=True,mean_total=sum(x)))
 save('SAVED_735_RECONCILIATION.json',dict(status='PASS',counter_checks=checks))
 seal_controls();clock('preflight_checkpoint')
if __name__=='__main__':run()
