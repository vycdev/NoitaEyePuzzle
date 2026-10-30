"""Pilot/runtime gate, historical census and independent validation for step697."""
from base697 import *
import instrument697 as I
import matrix697 as M
import consumer697 as C
from controls697 import jsonl
import copy

def frozen():
 for r in load(D/'FREEZE.json')['files']:assert pin(ROOT/r['path'])==r

def pilot():
 clock('stage3_pilot_before');assert load(D/'CONTROLS.json')['status']=='PASS';frozen();times={};start=time.monotonic()
 t=time.monotonic();packets=list(rows(MAIN/'packets.jsonl'));saved={(r['language'],r['row'],r['column'],r['arm']):r for r in rows(MAIN/'rows.jsonl')};times['authenticated_loading']=time.monotonic()-t
 # Deterministic identifier selection, never based on outcomes.
 selected=[p for p in packets if p['row'] in (0,1) and p['column'] in (0,1,2,3)];assert len(selected)==32
 own=[];times.update(physical=0.,counter=0.,slow_discovery=0.)
 for p in selected:
  t=time.monotonic();I.physical_packet(p);times['physical']+=time.monotonic()-t
  t=time.monotonic();r=I.measure(p);times['counter']+=time.monotonic()-t;assert r==saved[p['language'],p['row'],p['column'],p['arm']];own.append(r)
  t=time.monotonic();hh=I.discovery(p['S']);assert hh==p['H'];assert I.measure({**p,'H':hh})==r;times['slow_discovery']+=time.monotonic()-t
 clock('stage3_pilot_physical_counter_discovery_checkpoint')
 selection=load(D/'PROTOCOL.json')['pilot_subset'];folder,seconds=regenerate('pilot_seed_reconstruction',selection);times['genuine_seed_reconstruction']=seconds
 assert len(list(rows(folder/'packets.jsonl')))==32
 # A small report and a full-sized2000-draw rehearsal use only pilot values.
 pilotdir=G/'pilot';jsonl(pilotdir/'rows.jsonl',own);t=time.monotonic();small,_=M.report(own,pilotdir/'small',n=2,m=4,boot=False);compare(small,C.reconstruct(own,n=2,m=4));times['small_reporting']=time.monotonic()-t
 by={(r['language'],r['row'],r['column'],r['arm']):r for r in own};tiled=[]
 for l in LANGS:
  for i in range(4):
   for j in range(32):
    for a in ARMS:
     r=copy.deepcopy(by[l,i%2,j%4,a]);r.update(row=i,column=j);tiled.append(r)
 jsonl(pilotdir/'full_size_rehearsal.jsonl',tiled);ix=load(B/'BOOTSTRAP_INDICES.json')
 t=time.monotonic();z,b=M.report(list(rows(pilotdir/'full_size_rehearsal.jsonl')),pilotdir/'primary',ix,write_raw=False);times['full_size_primary_report_2000']=time.monotonic()-t
 t=time.monotonic();zz,bb=C.consume(pilotdir/'full_size_rehearsal.jsonl',pilotdir/'second',ix,write_raw=False);times['independent_report_2000']=time.monotonic()-t
 errors=compare(z,zz);errors+=compare(b,bb);compare(load(pilotdir/'primary/BOOTSTRAP.json'),load(pilotdir/'second/BOOTSTRAP.json'));assert (pilotdir/'primary/TABLES.md').read_bytes()==(pilotdir/'second/TABLES.md').read_bytes()
 clock('stage3_independent_pilot_report_comparison_checkpoint')
 per=(times['physical']+times['counter'])/32;slow=times['slow_discovery']/32
 forecast=times['authenticated_loading']+512*per+64*slow+times['genuine_seed_reconstruction']+16*per+times['full_size_primary_report_2000']+times['independent_report_2000']+180
 left=clock('stage3_runtime_gate_before');fits=2*forecast+1500<=left
 save(D/'PILOT.json',{'status':'PASS' if fits else 'RUNTIME_STOP','selection':selection,'selected_packet_ids':[[p[k] for k in ('language','row','column','arm')] for p in selected],'packets':32,'dimensions_per_language':[2,4,2],'exposed_excluded_timing_subset':True,'all_original_sources_and_keys_regenerated_in_pilot':True,'tiled_values':'2x4 pilot values repeated to4x32 only to time actual reporting; no added scientific observations','seconds':times,'authentication_seconds':load(D/'AUTHENTICATION.json')['seconds'],'counter_physical_per_packet':per,'discovery_per_packet':slow,'forecast_seconds':forecast,'twice_forecast_plus_reserve':2*forecast+1500,'remaining_cap_seconds':left,'maximum_comparison_error':max(errors,default=0),'elapsed_seconds':time.monotonic()-start,'small_natural_components_do_not_stop':True})
 clock('stage3_pilot_checkpoint');assert fits,'RUNTIME_STOP'

def census():
 clock('stage4_census_before');assert load(D/'PILOT.json')['status']=='PASS';frozen();times={'physical':0.,'counters':0.};original=list(rows(MAIN/'packets.jsonl'));saved=list(rows(MAIN/'rows.jsonl'));assert len(original)==len(saved)==512
 by={(r['language'],r['row'],r['column'],r['arm']):r for r in saved};result=[];chars=0;scope=[]
 folder=G/'main';folder.mkdir(exist_ok=False)
 with (folder/'rows.jsonl').open('w') as f:
  for index,p in enumerate(original):
   t=time.monotonic();chars+=I.physical_packet(p);times['physical']+=time.monotonic()-t
   t=time.monotonic();r=I.measure(p);times['counters']+=time.monotonic()-t
   identity=tuple(p[k] for k in ('language','row','column','arm'));assert r==by[identity],(identity,[(k,r[k],by[identity].get(k)) for k in r if r[k]!=by[identity].get(k)])
   result.append(r);f.write(json.dumps(r,sort_keys=True,ensure_ascii=False,allow_nan=False)+'\n')
   if (index+1)%64==0:clock('stage4_originals_'+str(index+1)+'_checkpoint')
 assert chars==525824
 clock('stage4_all_original_physical_raw_counter_checkpoint')
 ix=M.indices();assert ix==load(B/'BOOTSTRAP_INDICES.json');save(D/'BOOTSTRAP_INDICES.json',ix)
 t=time.monotonic();z,b=M.report(list(rows(folder/'rows.jsonl')),folder/'primary',ix);times['primary_report_bootstrap']=time.monotonic()-t
 # All scientific original points, IDs, sensitivity/rectangles, mean contrasts and intervals.
 errs=compare(z,load(B/'SUMMARY.json'));errs+=compare(load(folder/'primary/BOOTSTRAP.json'),load(B/'BOOTSTRAP.json'))
 errs+=compare(b,load(MAIN/'bootstrap_all.json'))
 assert (folder/'primary/TABLES.md').read_bytes()==(B/'TABLES.md').read_bytes()
 for name in ['SUMMARY.json','BOOTSTRAP.json','TABLES.md']:shutil.copyfile(folder/'primary'/name,D/name)
 save(D/'CENSUS.json',{'status':'PASS_PENDING_VALIDATION','original_packets':len(original),'bodies':4608,'paired_cells':256,'characters_each_direction':chars,'all_saved_row_fields_exact':True,'all_saved_raw_bootstrap_draws_compared':True,'metric_decompositions':24,'defined_E8_originals':sum(r['E8'] is not None for r in result),'seconds':times,'max_historical_numeric_error':max(errs,default=0),'canonical_table_bytes_exact':True,'J5':{l:{a:sum(r['J5'] for r in result if r['language']==l and r['arm']==a) for a in ARMS} for l in LANGS},'C5':{l:{a:sum(r['C5'] for r in result if r['language']==l and r['arm']==a) for a in ARMS} for l in LANGS}})
 clock('stage4_census_report_bootstrap_checkpoint')

def validate():
 clock('stage5_validation_before');frozen();p0=load(D/'PROTOCOL.json');allpackets=list(rows(MAIN/'packets.jsonl'));by={(p['language'],p['row'],p['column'],p['arm']):p for p in allpackets};own={tuple(r[k] for k in ('language','row','column','arm')):r for r in rows(G/'main/rows.jsonl')};slow=[];t=time.monotonic()
 wanted={l:{(x['row'],x['column']) for x in p0['slow_cells'][l]} for l in LANGS}
 for l in LANGS:assert len(wanted[l])==16 and len({i for i,j in wanted[l]})==4 and len({j for i,j in wanted[l]})==16
 for key,p in by.items():
  l,i,j,a=key
  if (i,j) not in wanted[l]:continue
  hh=I.discovery(p['S']);assert hh==p['H'];r=I.measure({**p,'H':hh});assert r==own[key]
  slow.append({'language':l,'row':i,'column':j,'arm':a,'passages':len(hh),'full_canonical_map_sha256':jsha(hh),'all_floor_and_lag_fields_exact':True})
  if len(slow)%8==0:clock('stage5_slow_'+str(len(slow))+'_checkpoint')
 assert len(slow)==64;slowtime=time.monotonic()-t
 clock('stage5_32_distinct_cells_64_packets_discovered_checkpoint')
 folder,gentime=regenerate('final_seed_reconstruction',p0['replay_cells']);replayed=list(rows(folder/'packets.jsonl'));assert len(replayed)==16
 chars=0;replay=[]
 for p in replayed:
  identity=tuple(p[k] for k in ('language','row','column','arm'));assert p==by[identity];assert I.measure(p)==own[identity];chars+=I.physical_packet(p);replay.append(list(identity))
 assert len({(p['language'],p['row']) for p in replayed})==8
 # Complete source/key/base/core objects include all proposal/rejection histories.
 regeneration={}
 for name in ['sources.json','keys.json','failures.json']:
  assert load(folder/name)==load(MAIN/name);assert (folder/name).read_bytes()==(MAIN/name).read_bytes();regeneration[name]={'original':pin(MAIN/name),'regenerated':pin(folder/name),'complete_object_equal':True,'byte_equal':True}
 clock('stage5_genuine_seed_object_regeneration_checkpoint')
 t=time.monotonic();zz,bb=C.consume(G/'main/rows.jsonl',G/'main/second',load(D/'BOOTSTRAP_INDICES.json'));secondtime=time.monotonic()-t
 errs=compare(zz,load(D/'SUMMARY.json'));errs+=compare(bb,load(G/'main/primary/raw.json'));errs+=compare(load(G/'main/second/BOOTSTRAP.json'),load(D/'BOOTSTRAP.json'));assert (G/'main/second/TABLES.md').read_bytes()==(D/'TABLES.md').read_bytes()
 save(D/'VALIDATION.json',{'status':'PASS','slow_distinct_cells':32,'slow_packets':64,'slow_identities':slow,'slow_seconds':slowtime,'regenerated_sources':8,'regenerated_cores':64,'regenerated_arm_keys':128,'regeneration':regeneration,'seed_generation_seconds':gentime,'replayed_paired_cells':8,'replayed_packets':16,'replay_ids':replay,'replayed_characters_each_direction':chars,'all_replayed_source_key_map_ciphertext_counter_objects_exact':True,'independent_report_bootstrap_seconds':secondtime,'max_independent_numeric_error':max(errs,default=0),'canonical_tables_exact':True,'same_bootstrap_indices_regenerated_exact':True,'recovery_gate_credit':0})
 clock('stage5_validation_complete_checkpoint')
if __name__=='__main__':
 import sys
 {'pilot':pilot,'main':census,'validate':validate}[sys.argv[1]]()
