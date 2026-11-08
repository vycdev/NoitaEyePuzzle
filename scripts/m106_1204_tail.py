"""Bounded absorbing continuation; no scheduler writes or extra Eye calls."""
from m106_1204_pilot import runpair,makepair
from m106_1204_stage5 import remaining,prepare,probe,freeze_eye,eye,freeze_gate,gate
from m106_1204_request import draft
from m106_1204_models import *
from m106_1204_engine import call
from m106_1204_selector import select
from m106_1204_sources import source_packet

def keep(rows):dump('ABSORBING_TAIL1204',dict(utc=utc(),rows=rows,owner_gate_credit=False,no_extra_Eye_authorization=True,stop_before= (DEADLINE-dt.timedelta(minutes=20)).isoformat()))

def main():
 clock('absorbing_continuation_start');c=next(d for d in designs(2)if d['name']=='PFXCOUNT7');p=read(R/'PILOT1204.json');rows=[];powered=bool(p['powered'])
 if not powered and p['rows'][-1]['status']=='STAGE_TIME_LIMIT':
  r=runpair(c,'pilot_PFXCOUNT7_R',1204300000,'R');r['phase']='complete_deferred_initial_R_pair';rows.append(r);keep(rows);p['deferred_initial_pair']=r;p['powered']=['PFXCOUNT7']if r['status']=='POWERED1204'else[];dump('PILOT1204',p);powered=bool(p['powered']);checkpoint('deferred original bilingual R pair sealed then graded')
 else:r=p['rows'][-1]
 # A pilot never itself earns owner-gate credit. A fresh separately frozen gate
 # is conditional on a complete POWERED pair, even if its second call was deferred.
 if powered:
  if remaining()>5400:
   freeze_gate();passed=gate()
   if passed and freeze_eye('GATED_R'):
    outcome=eye()
    if outcome=='INSPECT_SAT':return
  else:draft('POWERED bilingual Rpilot; fresh16-call owner gate cannot reasonablyfit remainingtasktime. No gatedEye decode attempted.')
 elif r.get('grades')and all(g['status']=='CAPPED'for g in r['grades']):
  if remaining()>4830:
   q=runpair(c,'pilot_PFXCOUNT7_C12',1204310000,'C12');q['phase']='single_C12_pair_after_both_R_caps';rows.append(q);keep(rows);checkpoint('one fresh sealed C12 diagnostic pair no owner gate credit')
  else:rows.append(dict(phase='C12',status='NOT_RUN_TIME_LIMIT',reason='A full2x1800ssealedpair cannotfit hardlimitplus20minreserve.'));keep(rows)
  draft('Both original Rplants capped at1800s. C12diagnosis,ifcompleted,is not anRgate. Rrecoveryremainsunpowered; no longjobsubmitted.')
 else:draft('OriginalRpilot notpowered; nofreshRowner gateor RgatedEyeauthorization.')
 # The requested fallback is one exact legality call only after iid49 power.
 # A second four-design round already completed before this continuation.
 if not powered and not(R/'EYE_ACCESS1204.json').exists():
  if remaining()>4*600+1230:
   prepare()
   if probe():
    if freeze_eye('LEGALITY_ONLY'):
     result=eye()
     if result=='INSPECT_SAT':return
   else:
    dump('EYE_NOT_RUN1204',dict(utc=utc(),reason='new2034singleiid49probe didnotcertify49cells at600s. Fournewsecondrounddesigns alreadycompletedStage2; noEye bytesread.',second_round=pin(R/'ADMISSION1204_R2.json')))
  else:dump('EYE_NOT_RUN1204',dict(utc=utc(),reason='Hardtasktimecannotfit a600siid49probe plusone600sEyelegalitycall andtwoequal600sstructuralparentswith20mincloseoutreserve. NoEye access.'))
  checkpoint('conditional legality fallback or qualified no-Eye stop')
 wave=0
 while remaining()>3030:
  clock('tail_fresh_R_before');seed=1204600000+wave;l=('EN','FI')[wave%2];book=next(x['book']for x in read(R/'SOURCES1204.json')['books']if x['language']==l and x['role']=='pilot');pt,prov=source_packet(l,seed,book=book);k,s=draw(seed+9000000,c);ct=encode(c,k,s,pt);assert replay(c,k,s,pt)==ct;ap=G/f'answers/tail_{wave}.json';write(ap,dict(key=k,sigma=s,plaintext=pt,ciphertext=ct,language=l,book=book,provenance=prov));tag=f'tail_R_{wave}_{l}';dump('TAIL_INPUT_SEAL1204_'+str(wave),dict(utc=utc(),answer=pin(ap),seed=seed,language=l,cap=1800,gate_credit=False));o=call(dict(config=c,ct=ct),1800,tag)
  dump('TAIL_OUTPUT_SEAL1204_'+str(wave),dict(utc=utc(),seal=pin(R/f'SEAL_{tag}.json'),before_answer_reveal=True));q,sel=select(o,c,ct);write(G/f'outputs/{tag}_selected.json',q);g=grade(q,c,read(ap));rows.append(dict(phase='fresh_single_R_tail',wave=wave,language=l,seed=seed,grade=g,selector=sel,cap=1800,gate_credit=False));keep(rows);checkpoint('fresh synthetic1800s Rtail '+str(wave)+' sealed grade no gatecredit');wave+=1
 draft('OriginalRcap/accuracy evidence and allcompletedtailcalls attached. Noowner gatecreditfromtail,no newlongjob submitted.');clock('absorbing_continuation_complete');dump('TAIL_STOP1204',dict(utc=utc(),remaining_seconds=remaining(),reason='Another full1800scall cannotfit beforethe20minreserve; no capshortened.',research_complete=True));checkpoint('absorbing tail complete and unsubmitted request handoff')
if __name__=='__main__':main()
