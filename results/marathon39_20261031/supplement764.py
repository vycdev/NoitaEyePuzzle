print('764_SUPPLEMENT',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib,importlib.util
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from study764 import *

def historical():
 t=time.monotonic();clock('historical_complete_objects_before');native();chosen=[];oldsrc={}
 for s in stream(SAVED759/'sources.jsonl'):
  if s['w']!=2:continue
  chosen.append(s['trial']);oldsrc[s['trial']]=s
  if len(chosen)==8:break
 assert chosen==list(range(chosen[0],chosen[0]+8));kk=keys('historical8',8,chosen[0]);rec=[]
 for p in stream(SAVED759/'packets.jsonl'):
  if p['trial']not in oldsrc or p['w']!=2 or p['control']:continue
  s=oldsrc[p['trial']];new=S.generate(s['trial'],s['index'],2);assert digest(new)==digest(s);k=kk[s['trial']]['keys'][p['machine']];assert digest(k)==digest(p['key']);pn=W.packet(new,k,p['id'],p['stage']);assert digest(pn)==digest(p),(p['trial'],p['id'],set(p)^set(pn));rec.append(dict(trial=p['trial'],id=p['id'],source_sha256=digest(new),key_sha256=digest(k),full_packet_sha256=digest(pn)))
 assert len({z['trial']for z in rec})==8 and len(rec)==16;save('HISTORICAL_COMPLETE_OBJECTS.json',dict(status='PASS',balanced_source_blocks=8,full_original_packets=16,all_sources_keys_ciphers_and_packet_metadata_regenerated=True,objects=rec,scope='Supplement to Stage0 source-object hashes; all historical w2 arm packets regenerated, no other-lane bulk copied. Old namespaces used only for required saved seed replay.'))
 clock('historical_complete_objects_checkpoint')

def descriptive_rebuild():
 t=time.monotonic();clock('descriptive_rebuild_before');dest=G/'descriptive_empty_rebuild_v2';dest.mkdir(exist_ok=False);counts=collections.Counter()
 for z in stream(ROOT/'results/cross_body_surface_20261031/generated/surface_rows.jsonl'):
  if(z['stream']=='PROSE'and z['arm']in('K0','K0_LOW','R_6_3'))or(z['stream']=='MAP'and z['arm']in('K0','R_6_3','IRREG_R6_3')):counts[z['stream'],z['arm']]+=1
 assert sum(counts.values())==9216;assert all(n==(1024 if s=='PROSE'else 2048)for(s,a),n in counts.items())
 outputs=['EYE_DESCRIPTIVE.json','STAGE1_TABLES.json','MATCHED_STRATA.json','IID_EXPECTATION.json','IID_EXACT_FORK_DESCRIPTIVE.json']
 for script in ('stage1_764.py','iid_exact764.py'):
  spec=importlib.util.spec_from_file_location('rebuild_'+script.removesuffix('.py'),P/script);mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);mod.P=dest
  def put(n,x,base=dest):save(n,x,base)
  mod.save=put;mod.checkpoint=lambda stage,t,**kw:save(stage.upper()+'_CHECKPOINT.json',dict(kw,status='REBUILT'),dest)
  mod.main()
 for n in outputs:assert digest(load(dest/n))==digest(load(P/n)),n
 save('DESCRIPTIVE_REBUILD.json',dict(status='LATE_DESCRIPTIVE_PASS',input_rows_asserted_before_rebuild=9216,counts={s+'/'+a:n for(s,a),n in counts.items()},every_saved_original_included=True,all5_canonical_JSON_equal=True,tables={n:sha(P/n)for n in outputs},empty=str(dest.relative_to(ROOT)),late760_imported=False))
 clock('descriptive_rebuild_checkpoint')

if __name__=='__main__':globals()[sys.argv[1]]()
