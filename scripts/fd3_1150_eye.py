"""Frozen compression legality only; imports the Stage1owned cache once."""
from fd3_1150_campaign import *
from fd3_1150_trifid import random_packet

def arms():return [dict(codec=c,layer=l) for c in CODECS for l in LAYERS]
def freeze():
 clock('stage5_freeze_before');assert read(R/'OWNER_GATE1150.json')['Eye_decodes_authorized']==0
 write(R/'FREEZE1150.json',dict(status='FROZEN_BEFORE_COMPRESSION_PACKET_IMPORT',route='EXACT_LEGALITY_ONLY',arms=arms(),unknown_tree_menu='Decisions are ORs of the two literal tree branches. No model/key or score selected from Eye outcomes.',Hstar=1027,source='generated/fd3_1150/inputs/EYE1150.json',packet_sha256=PACKET_SHA,original_import='OnlyStage1readoriginalpublishedmessagesfile. Thisstageimportsitssealedidenticalownedcache once forcompressionlegality, not a freshholdout.',framing=pin(R/'OPENINGTREE1150.json'),known_information='Allnine exposed83label,nodouble,opening,isomorph,Ffacts,1145/1148verdicts and1150Trifidclosure were known. All compression prior/source/count/solver/pilot definitions frozen without reading original/cachedEye inStages2..4.',prediction='Does any A27source of arbitrary bodyletterlength (ARITH<=4095), legal frozen compressor and fixed jointkey emit every observed printedbody exactly? No languagefit or openingcrib supplied.',model=pin(R/'CLASSDEF1150.json'),screen=pin(R/'FAMILY_SCREEN1150.json'),count=pin(R/'COUNTGATE1150.json'),pilot=pin(R/'POWER1150.json'),owner_gate=pin(R/'OWNER_GATE1150.json'),calibration_seeds=list(range(1150260000,1150260064)),calibration_law='64iid + same64seeds openingconditioned using unchanged1148tree/maskconstructor; paired acrossarms, no claimofuniform conditionalhistogram law.',Eye_parent_nulls=read(R/'TRIFIDALL1150.json')['nulls'],null_seeds=list(range(1150300000,1150300004)),stage_cap_seconds=1200,per_call_seconds=12,on_cap='UNKNOWN plus REQUEST_DRAFT_1150_READY. No automaticextraEyeimport or tuning.',scorer='UnchangedA27v3, completeSAToutputs only, report-only. It was calibrated on1027charactertext; variable decodedlength scores explicitly reportthatlength and supply no standalone readabilityclaim.',runtime=[pin(ROOT/'scripts'/p) for p in ['fd3_1150_eye.py','fd3_1150_campaign.py','fd3_1150_count.py','fd3_1150_solver.py','fd3_1150_models.py','fd3_1150_readability.py']]))
 clock('stage5_freeze_complete');checkpoint('stage5 FREEZE1150 before one cached packet import for exact compression legality')

def run():
 clock('stage5_before');frozen(R/'FREEZE1150.json');assert not (R/'COMPRESSION_IMPORT_STARTED1150.json').exists();write(R/'COMPRESSION_IMPORT_STARTED1150.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),cached_imports=1,additional_original_file_reads=0));ip=G/'inputs/EYE1150.json';assert sha(ip)==PACKET_SHA;Eye=read(ip)['ciphertext'];start=time.monotonic();calls=[];pending=[]
 # One stage budget includes calibration, parent and Eye, and all child
 # processes are bounded and reaped by call().
 jobs=[]
 for arm in arms():
  for typ,i,p in [('Eye',None,pin(ip))]+[('Eye_parent_null',r['case'] if 'case' in r else j,r['input']) for j,r in enumerate(read(R/'TRIFIDALL1150.json')['nulls'])]:jobs.append((arm,typ,i,p,None))
 for i in range(64):
  for cond in [False,True]:
   p=G/f'inputs/random_{i}_{int(cond)}.json';write(p,dict(ciphertext=random_packet(1150260000+i,cond)))
   for arm in arms():jobs.append((arm,'opening_conditioned' if cond else 'iid',i,pin(p),1150260000+i))
 for j,(arm,typ,i,p,seed) in enumerate(jobs):
  remain=1200-(time.monotonic()-start)
  if remain<=3:
   pending += [dict(**a,kind=t,case=k,input=pp,seed=s,reason='STAGE20MINCAP') for a,t,k,pp,s in jobs[j:]];break
  op=G/f'outputs/eye_{arm["codec"]}_{arm["layer"]}_{typ}_{i}.json';c=call(arm['codec'],arm['layer'],ROOT/p['path'],op,min(12,remain-2));c.update(**arm,kind=typ,case=i,seed=seed,Hstar=1027);calls.append(c)
  if c['status']=='UNKNOWN':pending.append(c)
  if typ=='Eye':print('COMPRESSION_EYE',arm,c['status'],flush=True)
 write(R/'EYE_OUTPUT_SEAL1150.json',dict(status='SEALED_BEFORE_READOUT',calls=calls,pending=pending,stage_seconds=time.monotonic()-start,additional_original_reads=0,cached_packet_imports=1))
 if pending:write(R/'REQUEST_DRAFT_1150_READY.json',dict(status='READY',reason='Exactlegality calls not settled insidefrozenstage/percallbudget.',pending=pending,freeze=pin(R/'FREEZE1150.json')))
 clock('stage5_outputs_complete',settled=len(calls),pending=len(pending));checkpoint('stage5 seal exact compression legality outputs and paired calibration calls')

def grade():
 from fd3_1150_readability import assess
 clock('stage5_readout_before');frozen(R/'EYE_OUTPUT_SEAL1150.json');rows=[];rates=[];alerts=[];calls=read(R/'EYE_OUTPUT_SEAL1150.json')['calls']
 for c in calls:
  o=read(ROOT/c['output']['path']);r={k:c[k] for k in ['codec','layer','kind','case','status','Hstar']}
  if o['status']=='SAT':
   ct=read(ROOT/c['input']['path'])['ciphertext'];assert independent_encode(o['selected_codec'],o['plaintext'],c['layer'],o['key'])==ct;r.update(literal_reencrypts=True,selected_codec=o['selected_codec'],decoded_characters=sum(map(len,o['plaintext'])))
   if c['kind'] in ['Eye','Eye_parent_null']:
    r['A27_v3']=assess(o['plaintext']);r['arbitrary_legality_witness']=True
    if r['A27_v3']['accepted_v3']:
     # Scorepositive witnesses require literal proseinspection. No decoder
     # orsolutionclaim follows from a report-only score.
     text=[''.join(ABC[x] for x in row) for row in o['plaintext']];write(G/f'outputs/inspect_{c["codec"]}_{c["layer"]}_{c["kind"]}_{c["case"]}.json',dict(text=text));alerts.append(dict(call=r,output=c['output']))
  if c['kind'] in ['Eye','Eye_parent_null']:rows.append(r)
 for arm in arms():
  r=arm.copy()
  for typ in ['iid','opening_conditioned']:
   cs=[c for c in calls if c['codec']==arm['codec'] and c['layer']==arm['layer'] and c['kind']==typ];r[typ]=dict(SAT=sum(c['status']=='SAT' for c in cs),UNSAT=sum(c['status']=='UNSAT' for c in cs),UNKNOWN=sum(c['status']=='UNKNOWN' for c in cs),trials=len(cs),planned=64)
  rates.append(r)
 write(R/'EYE_VERDICTS1150.json',dict(status='COMPLETE' if not read(R/'EYE_OUTPUT_SEAL1150.json')['pending'] else 'COMPLETE_SETTLED_SCOPE_WITH_UNKNOWN_CAPS',rows=rows,random_rates=rates,A27_v3_positive_witnesses=alerts,gated_decodes=0,qualification='SATis exactciphertextlegality under thefrozen compression/keymodel, not areadabledecode. Everywitnesscanonicallyre-emits everybody. Numericformat/refutationprefixes quantify ALLkeysofthedeclaredsubclass. UNKNOWNcaps are notexclusions. SourcecontractWALLprevents anyreadablerecoveryauthorization.'))
 if alerts:write(R/'ALERT1150.json',dict(status='SCORE_POSITIVE_REQUIRES_LITERAL_INSPECTION',rows=alerts,scope='Report-only arbitrarylegalitywitnesses; inspectliteraltext immediately before anyreadabilityclaim.'))
 clock('stage5_complete',Eye_parent_rows=len(rows),A27_v3_positives=len(alerts));checkpoint('stage5 exact legality random rates independent replay and report only scores')
if __name__=='__main__':globals()[sys.argv[1]]()
