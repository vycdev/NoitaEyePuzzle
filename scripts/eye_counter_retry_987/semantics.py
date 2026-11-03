"""Compact lifecycle graph receipts and explicitly qualified puzzle conclusions."""
import collections,json
from common import *
def main():
 clock('stage4_semantics_start');builds={}
 for build,cfg in BUILDS.items():
  c=load_census(build);full=json.loads((GEN/(build+'_lifecycle_all_paths.json')).read_text());byfunction={};access=[]
  for r in full:
   f=r['function'];p=r['paths'];access.append(dict(address=r['address'],function=f,kind=r['kind'],base_class=r['base_class']))
   if f not in byfunction:
    byfunction[f]=dict(direct_callers=pack_records(p['direct_callers']),function_pointer_slots=p['function_pointer_slots'],entry_candidate_count=len(p['entry_candidates']),backward_functions_visited=p['backward_functions_visited'],maximum_depth=p['maximum_depth'])
  expected={r['address'] for r in c['accesses'] if r['base_class'] in ('GAME','UNKNOWN') and r['kind'] in ('WRITE','ZERO','INC','DEC','COPY','RANGE')}|{r['address'] for r in c['range_copy_candidates']}
  assert expected=={r['address'] for r in full}
  detail=dict(build=build,per_access=pack_records(access),per_function=byfunction,complete_bounded_entry_candidate_paths='generated/'+build+'_lifecycle_all_paths.json',qualification='All direct callers and literal function-pointer slots are retained. Entry candidates are bounded reverse-call paths with exact Lua binding names or nearby lifecycle strings; string proximity alone is never event proof. Indirect calls and unresolved types remain UNKNOWN.')
  if len(json.dumps(detail,separators=(',',':')).encode())>950000:
   parts=[];chunk={};number=0
   for f,v in byfunction.items():
    test={**chunk,f:v}
    if chunk and len(json.dumps(test,separators=(',',':')).encode())>750000:
     name='CALLERS_'+build+'_'+str(number)+'.json';(OUT/name).write_text(json.dumps(chunk,separators=(',',':'))+'\n');parts.append(name);number+=1;chunk={}
    chunk[f]=v
   if chunk:
    name='CALLERS_'+build+'_'+str(number)+'.json';(OUT/name).write_text(json.dumps(chunk,separators=(',',':'))+'\n');parts.append(name)
   detail.pop('per_function');detail['per_function_parts']=parts
  (OUT/('LIFECYCLE_'+build+'.json')).write_text(json.dumps(detail,separators=(',',':'))+'\n')
  regs=json.loads((GEN/(build+'_registrations.json')).read_text());proved=[r for r in regs if r['status']=='PROVED_LITERAL_LUA_GLOBAL_BINDING']
  ctor=next((r for r in full if int(r['address'],16)==cfg['zero']),None)
  boundctor=[e for e in (ctor['paths']['entry_candidates'] if ctor else []) if e['Lua_name_candidates']]
  builds[build]=dict(field=hex(cfg['field']),constructor=hex(cfg['ctor']),proved_scalar_writers=[dict(address=r['address'],function=r['function'],kind=r['kind'],constant_written=r.get('constant_written')) for r in c['accesses'] if r['base_class']=='GAME' and r['kind'] in ('WRITE','ZERO','INC','DEC') and r.get('effective_Game_offset')==hex(cfg['field'])],UNKNOWN_scalar_writer_count=c['counts']['unknown_writes'],range_copy_candidate_count=len(c['range_copy_candidates']),write_range_records=len(full),writer_functions=len(byfunction),all_expected_records_present=True,paths_receipt='LIFECYCLE_'+build+'.json',proven_literal_Lua_bindings=len(proved),Lua_entry_candidates_with_conditional_constructor_path=len(boundctor),conditional_constructor_Lua_examples=[e for e in boundctor if any(n in ['BiomeMapLoad_KeepPlayer','BiomeMapLoad','SessionNumbersGetValue','SessionNumbersSetValue'] for n in e['Lua_name_candidates'])])
 claims=[
  dict(label='PROVED',claim='Successful lazy singleton construction initializes the signed placement field to zero before pointer publication.',evidence='Pinned getter, constructor zero, Capstone controls and independent Ghidra SSA/short excerpts.'),
  dict(label='PROVED',claim='The existing-instance getter returns the pointer without itself resetting this field.',evidence='Getter disassembly and independent October decompilation.'),
  dict(label='PROVED',claim='A signed field value greater than zero returns before the Eye placement loop; zero and negative values pass this particular gate.',evidence='Both build gate instructions; October JG and SSA comparison.'),
  dict(label='PROVED',claim='After a side placement call returns, the caller sets that side done byte even if the field gate returned early. This gate suppresses the whole attempt rather than selecting replacement message text.',evidence='Known caller write sets independently censused in both builds; preserved placement trace.'),
  dict(label='PROVED',claim='October NEW_GAME_PLUS_COUNT is a separately named static session global at 0xe41138, distinct from the heap Game+0xb8 field.',evidence='Literal name branch at 0x5bc321, value read helper, store at 0x5bc338; no name is assigned to Game+0xb8 from proximity.'),
  dict(label='UNKNOWN',claim='The semantic field name and the complete set of indirect or data-driven writers.',evidence='All UNKNOWN scalar/range candidates and unresolved object/call contexts remain listed.'),
  dict(label='UNKNOWN',claim='Whether an ordinary unmodded run ever reaches the placement gate with a positive value.',evidence='No nonzero scalar Game writer is proved; unknown aliases/copies prevent an absence proof.'),
  dict(label='UNKNOWN',claim='Counter resets or persistence on new game, death, restart, New Game+, mod initialization, save/load, world reload, pause or menu transitions.',evidence='Conditional constructor reachability alone does not prove singleton replacement or reset during any one transition.'),
  dict(label='PROVED',claim='The Game+0x94 short-string move context cannot overlap Game+0xb8 when its source obeys the valid short-string length bound: at most 16 bytes are copied, versus 36 bytes to the counter.',evidence='0x429af9 string-move helper; generic formal remains UNKNOWN in standalone SSA and the candidate is not removed.'),
  dict(label='UNKNOWN',claim='Whether all nine Eye instances coexist in every ordinary run, or whether this counter explains run-to-run absence.',evidence='Counter-positive reachability and full lifecycle remain unresolved. Prior placement search and the separate mod-used gate are distinct mechanisms.'),
  dict(label='PROVED',claim='This audit supplies no changed Eye message text, alternate nine-message contents or decoder ordering.',evidence='No Eye message array was extracted or fitted; no cipher experiment or game execution occurred.')]
 events=[dict(event=e,label='UNKNOWN',counter_effect='No event-specific reset or nonzero assignment was proved beyond conditional lazy construction; inspect the per-access caller/pointer records and pinned bounded entry paths.') for e in ['new game','death','restart','New Game+ / BiomeMapLoad_KeepPlayer','mod init','save','load','world reload','pause','menu']]
 dump(OUT/'LIFECYCLE.json',dict(builds=builds,claims=claims,events=events,owner_live_watch_still_needed=True,recovery_gate_unchanged=True,cipher_experiments=0,Eye_message_inputs=0,readable_Eye_texts=0))
 clock('stage4_semantics_complete',writer_records={b:builds[b]['write_range_records'] for b in BUILDS})
if __name__=='__main__':main()
