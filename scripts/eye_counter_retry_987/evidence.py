"""Short byte-bound excerpts and cross-method Lua registration controls."""
import json,re,bisect,pickle
from common import *
from discover import Image

def rows(im,start,n):return [dict(address=hex(i.address),bytes=i.bytes.hex(),asm=i.mnemonic+' '+i.op_str) for i in im.ins(start,n)]
def main():
 clock('evidence_start');out={}
 for build,cfg in BUILDS.items():
  im=Image(build);clips={}
  clips['constructor_counter_neighborhood']=rows(im,cfg['zero']-20,47)
  clips['signed_gate']=rows(im,cfg['test'],13)
  clips['getter_selected']=[r for r in rows(im,cfg['getter'],120) if r['asm'].startswith('call ') or hex(cfg['slot']) in r['asm'] or r['asm']=='push '+hex(cfg['size'])]
  clips['done_reset']=rows(im,cfg['reset'],15)
  if build=='october':clips['NEW_GAME_PLUS_COUNT_name_branch']=rows(im,0x5bc321,28)
  regs=json.loads((GEN/(build+'_registrations.json')).read_text());known={}
  for name in ['BiomeMapLoad_KeepPlayer','BiomeMapLoad','SessionNumbersGetValue','SessionNumbersSetValue']:
   matches=[r for r in regs if r['name']==name];known[name]=matches
  clips['requested_Lua_bindings']=known;out[build]=clips
 # Compare exact independently decompiled October Lua API macro pairs.
 expected={'BiomeMapLoad_KeepPlayer':0x6d4640,'BiomeMapLoad':0x6d4880,'SessionNumbersGetValue':0x6dede0,'SessionNumbersSetValue':0x6defc0};controls=[]
 for name,target in expected.items():
  rr=out['october']['requested_Lua_bindings'][name];actual=[r for r in rr if r['status']=='PROVED_LITERAL_LUA_GLOBAL_BINDING'];controls.append(dict(name=name,expected_Ghidra_C_function=hex(target),Capstone_literal_macro_functions=[r['function'] for r in actual],passed=any(int(r['function'],16)==target for r in actual)))
 dump(OUT/'EXCERPTS.json',dict(builds=out,Lua_binding_controls=controls,all_Lua_binding_controls_passed=all(r['passed'] for r in controls),qualification='Only short relevant excerpts are committed. The Game layout name is observational, not recovered RTTI. Full C/p-code outputs remain ignored.'))
 assert all(r['passed'] for r in controls),controls
 # Attach function-level retail matches to developer string hits, preserving
 # missing matches instead of assigning a semantic name from string equality.
 d=json.loads((OUT/'DEVELOPER.json').read_text())
 for label in d['labels']:
  label['retail_function_matches_by_Lua_name']={b:[r['function'] for r in json.loads((GEN/(b+'_registrations.json')).read_text()) if r['name']==label['text']] for b in BUILDS}
 d['known_constructor_partner']=dict(october=hex(BUILDS['october']['ctor']),developer=d['constructor_entry'],october_zero=hex(BUILDS['october']['zero']),developer_zero=d['constructor_pattern_matches'],evidence='Unique identical constructor store neighborhood at the observed offset; getter aliases point to the same dev singleton slot.')
 dump(OUT/'DEVELOPER.json',d)
 clock('evidence_complete',Lua_macro_controls_passed=True)
if __name__=='__main__':main()
