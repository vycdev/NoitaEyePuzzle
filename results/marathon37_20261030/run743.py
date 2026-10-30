from common743 import *
from study743 import run as produce,jobs,allocation,audit,resamples,rebuild
from power743 import power
from fixtures743 import state
def pilot():
 clock('stage4_pilot_before');start=time.monotonic();checkseal('PRE_PILOT_SEAL.json');cells=load(P/'MENU.json')['cells'];js=jobs('pilot',256,cells,64)
 save('FIRST_STUDY_CIPHER_BLOCK.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'seal':pin(P/'PRE_PILOT_SEAL.json'),'controls':'CONTROL_CHECKLIST PASS and all VERDICT entries DONE before this invocation','excluded_control_blocks':'RULE_CONTROLS/independent reference/2all-cell adapter blocks do not count as observations'})
 rows,receipt=produce('pilot',js);picked=select(rows,cells);st=state(power_lower=0,killed=not picked['survivors'],instrument_pass=picked['instrument']['pass']);t=time.monotonic();z=report(rows,cells,st,allocation=allocation(js));tables_sec=time.monotonic()-t
 t=time.monotonic();resamples(rows,cells);bssec=time.monotonic()-t;t=time.monotonic();val=audit('pilot',[q['trial'] for q in js[:16]],cells);slowsec=time.monotonic()-t;save('PILOT_VALIDATION.json',val)
 t=time.monotonic();rb=rebuild(rows,cells,st,allocation(js),G/'pilot_empty_rebuild');rbsec=time.monotonic()-t;save('PILOT_REBUILD.json',rb)
 save('PILOT_SELECTION.json',picked);clock('stage4_pilot_checkpoint')
 if not picked['survivors'] or not picked['instrument']['pass']:
  save('STAGE4.json',{'status':'KILLED' if not picked['survivors'] else'FAILED_CONTROL','seconds':time.monotonic()-start,'selection':picked,'power':'NOT_APPLICABLE; fully killed or failed control','main':'NOT_APPLICABLE by frozen branch'});save('RESULT_STATE.json',st);return
 chosen=picked['selected'];components=receipt['components'];node=receipt['node_components'];per={a:node['cells'][a]/256 for a in list(BASES)+chosen};nullper={a:node['nulls'][a]/64 for a in list(BASES)+chosen}
 def forecast(n):
  count=n*(len(BASES)+len(chosen));nulls=512*(len(BASES)+len(chosen));oldcount=256*(len(BASES)+len(cells));oldnulls=64*(len(BASES)+len(cells))
  return {'source_and_key':node['base']/256*n,'original_generation':sum(per.values())*n,'null_generation':sum(nullper.values())*512,'physical_and_source':components['physical_source']*count/oldcount,'null_validation':components['null_checks']*nulls/oldnulls,'all_scores':components['scoring']*(count+nulls)/(oldcount+oldnulls),'table_summary':tables_sec,'resamples':bssec*n/256,'slow16_seed8':slowsec,'empty_rebuild':rbsec*n/256}
 f2=forecast(2048);f1=forecast(1024);available=min(3600,clock('stage4_forecast_before')-60);al=allocate(2*sum(f2.values()),2*sum(f1.values()),available);al.update(cells=chosen,components2048=f2,components1024=f1,forecast_doubled=True,null_n=512)
 if al['status']=='PASS':
  # Binding independent/nested couplings; disjoint report-only. Exact test caps first.
  pw=power(al['n'],200);al['power_qualification_lower']=pw['qualification_lower'];al['powered']=pw['passes80']
 save('ALLOCATION.json',al);save('STAGE4.json',{'status':'COMPLETE','seconds':time.monotonic()-start,'selection':picked,'allocation':al});seal('MAIN_FREEZE.json',extra=[P/'ALLOCATION.json',P/'POWER.json'] if al['status']=='PASS' else[P/'ALLOCATION.json']);clock('stage4_checkpoint');assert time.monotonic()-start<=2400
def main():
 clock('stage5_main_before');start=time.monotonic();al=load(P/'ALLOCATION.json')
 if al['status']!='PASS':save('STAGE5.json',{'status':'TIME_LIMIT','precise_blocker':'Doubled measured forecast exceeds60minute Stage5 or global25minute delivery reserve; neither2048 nor1024 fits.'});return
 checkseal('MAIN_FREEZE.json');cells=al['cells'];js=jobs('main',al['n'],cells,512,743200000);rows,receipt=produce('main',js);st=state(power_lower=al['power_qualification_lower'],instrument_pass=load(P/'PILOT_SELECTION.json')['instrument']['pass'],wrong_value_logic_fixes=len(load(P/'REPAIRS.json')['wrong_value_logic']))
 z=report(rows,cells,st,allocation=allocation(js));resamples(rows,cells);save('RESULT_STATE.json',st);clock('stage5_tables_checkpoint')
 val=audit('main',[q['trial'] for q in js[:16]],cells);save('VALIDATION.json',val);rb=rebuild(rows,cells,st,allocation(js),G/'main_empty_rebuild');save('REBUILD.json',rb);checkseal('MAIN_FREEZE.json');save('STAGE5.json',{'status':'COMPLETE','seconds':time.monotonic()-start,'verdicts':{a:d['all']['verdict'] for a,d in z['cells'].items()},'all_frozen_pins_preserved':True});clock('stage5_main_checkpoint');assert time.monotonic()-start<=3600
if __name__=='__main__':
 if sys.argv[1]=='pilot':pilot()
 else:main()
