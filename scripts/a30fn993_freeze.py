"""Price the Finnish literal menu and freeze corrected owner gates before plants."""
from a30fn993_common import *
from a30fn993_search import batch
from a30fn993_models import CATALOG,ORDER
from a30fn993_menu import menus,crib,SHAPES

def main():
 clock('stage3_price_before');ladder=read(R/'LADDER993.json')['rows'];rows=[];draft=[]
 for j,model in enumerate(ORDER):
  r=next(x for x in ladder if x['model']==model)
  if r['label']in ['P_NONE','FAILED_CONTROL']or not r.get('shortest'):continue
  rung=r['shortest']['rung'];real,decoy=menus(rung)
  p=read(G/'inputs'/f'ladder_{model}.json')[0];indices=sorted(random.Random(993300000+j).sample(range(len(real)),16));ss=[]
  write(R/f'PRICE_INPUT_SEAL_{model}.json',dict(model=model,rung=rung,indices=indices,parent_packet_sha256=sha(G/'inputs'/f'ladder_{model}.json'),before_calls=True))
  for off in range(0,len(indices),2):ss+=batch([dict(name=f'price_{model}_{i}',model=model,ct=p['ct'],crib=crib(real[i],rung))for i in indices[off:off+2]])
  write(R/f'PRICE_OUTPUT_SEAL_{model}.json',dict(outputs={s['name']:s['output_sha256']for s in ss},before_grade=True))
  ts=sorted(s['wall_seconds']for s in ss);median=(ts[7]+ts[8])/2;p95=ts[15];estimate=1.25*p95
  gatecalls=4008;eyecalls=4000+len(real)+len(decoy)-2000
  item=dict(model=model,action_keywords=next(x['keys']for x in CATALOG if x['id']==model),action_domains=next(x['domains']for x in CATALOG if x['id']==model),rung=rung,shape=SHAPES[rung],menu_real=len(real),menu_decoy=len(decoy),menu_digest=digest(real),decoy_digest=digest(decoy),median_wrong_seconds=median,p95_wrong_seconds=p95,p95_rule='nearest rank ceil(.95*16)=16',estimate_seconds=estimate,gate_calls=gatecalls,eye_calls=eyecalls,gate_forecast_machine_seconds=gatecalls*estimate+240,eye_forecast_machine_seconds=eyecalls*estimate,positive_call_cap_reserve_seconds=240,price_caps=sum(not s['exhaustive']for s in ss),price_keys=sum(s['hits']for s in ss))
  # Admit only a complete CL gate plus its single Eye run by3:35, charging
  # preceding priors and a separate120s closeout margin. Never start a CL gate
  # whose combined price exceeds the frozen budget.
  preceding=sum(x['gate_forecast_machine_seconds']+x['eye_forecast_machine_seconds']for x in rows)
  needed=item['gate_forecast_machine_seconds']+item['eye_forecast_machine_seconds']
  if model=='CL'and(elapsed()+(preceding+needed)/2+120>=12900 or used()+preceding+needed+300>=18000):
   draft.append(dict(submitted=False,prior=item,reason='CL combined gate+Eye forecast does not fit3:35/300machine-minute caps',stage='after_ladder_before_gate'));continue
  rows.append(item);clock('stage3_price_prior_checkpoint',model=model,median=median,p95=p95)
 write(R/'PRICE993.json',dict(rows=rows,drafted=draft,forecast_only=True,per_call_cap_seconds=60))
 if draft:write(R/'REQUEST_DRAFT_993.json',dict(submitted=False,rows=draft))
 f=dict(step=993,build=read(R/'BUILD993.json'),priors=rows,order=ORDER,cap_seconds=60,witness_limit=1000,search='A30parameterized981engine and988adapter; fullyfree83cardnaming; exactcrib; legalityonly; fullactiondomain; nine933resetbodies',shapes=SHAPES,menu_rule='Only frozen980A30menu, literal passing-rung cuts; discard too-shortentries, never extend. All usable real entries plus all usable200existingdecoys; no alternate menu.',gate_menu_rule='500uniformsampledrealentries per plant with hiddenentry included; two nullsamples per plant each250nonhidden+hidden,251calls. Fourfreshplants andeightnullsamples total4008calls perprior.',source_books=read(R/'FRESHNESS993.json')['gate_books'],seeds=dict(hidden='993400000+1000j+i',source_key='993410000+1000j+i; key seed+1000',gate_menu='993420000+1000j+i',null='993500000+1000j+4i+k',null_menu='993510000+1000j+4i+k',eye_null='993900000+4j+i',eye_null_menu='993910000+1000j+i'),null_law='Unchanged981/904/759detectorandkernel. Perbodyhistograms;fixedopenings/forks;nodoubles;detectedisomorphspansandborders. Synthetic parents additionally protect18plantedcopy pairs+borders; Eye parents detectoronly. No replacementseeds.',success='Atleast3of4selectedcompletephysicalwitnesses emittedwithin60s recover>=1007/1027characters. Everyresidual has legal-key ciphertext-equivalence certificate: both planted and selected keys reencrypt all1027values exactly using Stage1independentphysicalencrypter. Uniqueplaintext requires exacttext. A cappedpositivecensusdoesnotinvalidate a validselectedwitness. Cappednowitnessplant failsrecovery. Everycalledwrongentry/nullmustexhaustempty. Anycontrolcap preventscredit and staysUNKNOWN. No failedgateretry.',selection='Smallest numeric(keyword,naming)among complete physical witnesses returned by all500realentrycalls; noLM; positivecensus maycap after witness, but no additionalbudget or rerun.',seals='Allfourplant/eightnullgrids sealed before evaluatoranswers; sameexecutorproceduralseparation,notOSblindness.',stage_limits='Gateby10200awake seconds; Eyeby12900; total14400awake/18000conservativemachineseconds,2workers. Nextpairneeds61spluscloseoutmargin. All uncovered entries in unsubmittedREQUEST_DRAFT_993. CL combinedgate+Eye forecast must fit3:35beforeadmission.',eye='Bestpassingrungfirst,thenA4/A1/CL. FourcertifiedEye-parentnulls each500seededrealentriesbeforeONEfrozenrealmenu+200existingdecoys. EMPTYonlyifallentriesexhaustempty; partialforanycap/uncovered. Anywitness independentphysicalreplay plusfixed-keyunchangedsearch. StopandreviewforTier2ifreadable.',packet=read(R/'PINS993.json')['packet_hash_only'],scripts={str(p.relative_to(ROOT)):sha(p)for p in sorted((ROOT/'scripts').glob('a30fn993_*'))if p.is_file()},pins_sha256=sha(R/'PINS993.json'),port_freeze_commit='4819fec91',earlier_worker_deviation=read(R/'WORKER_DEVIATION993.json'))
 write(R/'FREEZE993.json',f)
 if draft:write(R/'REQUEST_DRAFT_993.json',dict(submitted=False,rows=draft,protocol_reference='FREEZE993.json',port_reference='A30PORT993.md',all_settings_frozen=True,gate_plants_generated=0,eye_calls=0,seeds=f['seeds'],null_law=f['null_law'],success=f['success'],reason='CL remains after its fresh ladder; its combined gate and Eye forecast exceeds this run budget. No queued request was submitted.'))
 for name,title in [('GATE993.md','Frozen Finnish owner gate993'),('EYE_RUN993.md','Frozen conditional single Finnish Eye menu993')]:
  (R/name).write_text('# '+title+'\n\n'+json.dumps(f,indent=2,ensure_ascii=False)+'\n')
 clock('stage3_freeze_checkpoint',priors=len(rows),drafted=len(draft))
if __name__=='__main__':main()
