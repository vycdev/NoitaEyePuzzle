"""One frozen Eye puzzle call per fresh owner-gate PASS, then legal contrasts."""
from rc1214_stage3 import *
import rc1214_stage3 as s3
def load_selector():
 s3.load_selector();globals().update({n:getattr(s3,n)for n in ("select","readability")})
def physical_eye(o,c,ct):
 load_selector();sk=read(ROOT/'results/skelr_1205_20261108/SKELETON1205.json')['levels']['S2'];q,sel=select(o,c,ct,sk);check(q,c,ct,sk);ft=readability(q['plaintext'],27);text='\n'.join(''.join(ABC[a]for a in row)for row in q['plaintext']);return dict(selected=q,selector=sel,features=ft,readable=bool(ft['accepted_v3']),exact_text=text,all1027physically_reencrypted=True,Tier2_candidate=True,solution_claim=False)

def stage4():
 clock('stage4_before');ad=read(R/'ADMISSION1214.json');rows=[]
 for name in ad['retained']:
  gp=R/f'GATE1214_{name}.json'
  if not gp.exists()or read(gp)['status']!='PASS':continue
  c=cfg(name);clock('stage4_variant_before',variant=name)
  if remaining()<3600+1200:request(name,'Gate passed; full3600s Eye call plus1200s reserve does not fit.',5*3600);continue
  gf=read(R/f'GATE_FREEZE1214_{name}.json')
  for p in gf['script_pins']+gf['selector_pins']+gf['dependency_pins']:assert pin(ROOT/p['path'])==p,('FREEZE_DRIFT',p['path'])
  assert pin(G/'solver_variant')==gf['decoder']
  old=read(ROOT/'results/skelr3_1208_20261108/DECODER_FREEZE1208.json');fr=dict(name='FREEZE1214_'+name,model=c,level='S2',literal_cribs=[],gate=pin(gp),gate_freeze=pin(R/f'GATE_FREEZE1214_{name}.json'),gate_outputs=pin(R/f'GATE_OUTPUT_SEAL1214_{name}.json'),Eye=old['Eye'],cap_seconds=3600,one_frozen_R_call=True,prior_exposure='Stage1 explicit read-only root ablations already saw all9Eye bodies; allnine public geometry and1211/1212 verdicts known. No heldout Eye claim. This is the one recovery decode for this newly gated chart host.',contrasts=next(x['contrasts']for x in ad['rows']if x['variant']==name),design_legal_contrasts=True)
  write(R/f'FREEZE1214_{name}.json',fr);checkpoint(name+' push FREEZE1214 before Eye recovery decode')
  remote=subprocess.check_output(['git','show',f'origin/main:results/rootcore_1214_20261109/FREEZE1214_{name}.json']);assert remote==(R/f'FREEZE1214_{name}.json').read_bytes()
  ep=pathlib.Path(old['Eye']['packet_source']);assert pin(ep)['sha256']==old['Eye']['expected_sha256'];x=read(ep);ct=x.get('ct',x.get('ciphertext'));write(G/f'inputs/Eye_{name}_packet.json',dict(ct=ct));write(R/f'EYE_ACCESS1214_{name}.json',dict(utc=utc(),freeze_pushed=True,prior_stage1_root_access=True,one_recovery_call=True,packet=pin(G/f'inputs/Eye_{name}_packet.json')))
  # The Eye and first known-legal contrast share the first two-worker wave.
  cp=fr['contrasts'];jobs=[job(f'Eye_{name}',c,ct,3600)]+[job(f'Eye_{name}_contrast{i}',c,read(ROOT/p['packet']['path'])['ct'],3600)for i,p in enumerate(cp)]
  packets=read(G/'inputs/root_packets.json');parents=[p for p in packets if p['tag']in [f'parent{i}'for i in range(4)]]
  jobs +=[job(f'Eye_{name}_{p["tag"]}',c,p['ct'],3600)for p in parents];oo=[];unrun=[]
  for pos in range(0,len(jobs),2):
   if remaining()<3600+1200:unrun=jobs[pos:];break
   oo+=workers.wave(jobs[pos:pos+2]);write(R/f'EYE_OUTPUT_SEAL1214_{name}.json',dict(outputs=[compact(o)for o in oo],all_before_comparator_grading=True))
   eo=next((o for o in oo if o['tag']==f'Eye_{name}'),None)
   if eo and eo['status']=='SAT'and not(R/f'EYE_LEGAL1214_{name}.json').exists():
    legal=physical_eye(eo,c,ct);write(R/f'EYE_LEGAL1214_{name}.json',legal);write(R/'EYE_LEGAL1214.json',legal|dict(variant=name));note=ROOT/'notes/ROOTCORE_20261109.md';note.write_text(legal['exact_text']+'\n\n'+note.read_text());checkpoint('ALERT '+name+' complete legal Eye key independently reencrypted')
   checkpoint(name+' frozen Eye or comparator outputs sealed')
  eo=next(o for o in oo if o['tag']==f'Eye_{name}');contrast=[];parentrows=[]
  load_selector()
  for i,p in enumerate(cp):
   o=next((o for o in oo if o['tag']==f'Eye_{name}_contrast{i}'),None)
   if not o:contrast.append(dict(index=i,status='NOT_RUN_TIME_LIMIT'));continue
   sk=read(ROOT/'results/skelr_1205_20261108/SKELETON1205.json')['levels']['S2'];check(o,c,read(ROOT/p['packet']['path'])['ct'],sk);contrast.append(dict(index=i,status=o['status'],seconds=o['seconds'],known_design_legal=True,physical_replay=o['status']=='SAT'))
  for p in parents:
   o=next((o for o in oo if o['tag']==f'Eye_{name}_{p["tag"]}'),None)
   if o:parentrows.append(dict(tag=p['tag'],seconds=o['seconds'],**null_grade(o,c,p['ct'])))
   else:parentrows.append(dict(tag=p['tag'],status='NOT_RUN_TIME_LIMIT'))
  valid=not any(q['status']=='UNSAT'for q in contrast);legal=read(R/f'EYE_LEGAL1214_{name}.json')if(R/f'EYE_LEGAL1214_{name}.json').exists()else{}
  row=dict(variant=name,status=eo['status'],seconds=eo['seconds'],branches=eo.get('branches'),deepest_prefix=eo.get('max_depth'),global_settings=eo.get('global_settings'),contrasts=contrast,parents=parentrows,readable=legal.get('readable',False),complete_legal_text=bool(legal),verdict_valid=valid,scope='Exact frozen CARRY+S2 with '+name+' suffix chart; other chart families, sites, alphabets, framing and ciphers remain open.',exclusion='SCOPED_UNSAT'if eo['status']=='UNSAT'and valid else'UNKNOWN_CAPPED'if eo['status']=='CAPPED'else'FAILED_CONTROL'if not valid else'LEGAL_KEY')
  write(R/f'EYE1214_{name}.json',row);rows.append(row)
  if unrun or eo['status']=='CAPPED':
   request(name,'Unrun full-cap comparators or capped Eye; preserve all existing outputs.',sum(j['cap']for j in unrun)+(14400 if eo['status']=='CAPPED'else 0));q=read(R/'REQUEST_DRAFT_1214.json');q['unrun_calls']=[dict(tag=j['tag'],cap=j['cap'])for j in unrun];q['long_Eye_cap']=14400 if eo['status']=='CAPPED'else None;write(R/'REQUEST_DRAFT_1214.json',q)
  checkpoint(name+' Eye '+eo['status']+' and design-legal contrast verdicts')
 write(R/'EYE1214.json',dict(rows=rows,status='COMPLETE'if rows else'NOT_RUN_NO_PASS'));clock('stage4_complete');checkpoint('stage4 frozen actual-input calls complete or not admitted')
if __name__=='__main__':stage4()
