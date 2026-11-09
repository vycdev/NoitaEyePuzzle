"""Run only never-launched gated calls; preserve unused scheduling receipts."""
from cs1221_campaign import *
def main():
 clock('stage4_never_launched_resume');old=read(R/'STAGE4_1221.json');selected=read(R/'ROOT1221.json')['retained']
 for name in selected:
  p=R/('EYE1221_'+name+'.json');x=read(p);assert x['Eye']['status']=='NOT_RUN_TIME_LIMIT';assert not(R/('SEAL_Eye_'+name+'.json')).exists();dump('EYE_DEFERRED_V1_1221_'+name,x);dump('FREEZE_DEFERRED_V1_1221_'+name,read(R/('FREEZE1221_'+name+'.json')))
 dump('EYE_SCHEDULE1221',dict(utc=utc(),runner=pin(Path(__file__)),correction='Per-stageplanningguardincorrectlyrequiredafull3600sreservationinsidea60minstageafterpilots/gates,sozeronativeEye/parent/contrastcallswerelaunched. Resumeusesunchangedglobalfourhourguardandtheoriginal3600scaps. Method/model/binary/serializer/source/skeleton/gatesareunchanged. ActualStage4elapsedischeckedbelow60minbeforeandaftereachdesign;noresultisrepeated.',gate_pins=[pin(R/('GATE1221_'+n+'.json'))for n in selected]));checkpoint('stage4 fix never-launched Eye scheduling no solver change')
 rows=[]
 for name in selected:
  assert dt.datetime.now(dt.timezone.utc)<dt.datetime.fromisoformat(read(R/'STAGE4_START1221.json')['not_after'])
  d=next(d for d in designs()if d['name']==name);rows.append(eye(d,True,None));assert dt.datetime.now(dt.timezone.utc)<dt.datetime.fromisoformat(read(R/'STAGE4_START1221.json')['not_after'])
 dump('EYE1221',dict(rows=rows,utc=utc(),all3gatesPASS=True,no_prior_native_calls=True));old['Eye_completed']=rows;old['complete_utc']=utc();dump('STAGE4_1221',old);checkpoint('stage4 three gated Eye results and paired controls complete')
if __name__=='__main__':main()
