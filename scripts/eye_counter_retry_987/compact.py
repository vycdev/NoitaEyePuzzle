"""Lossless compact tables for candidate records; full SSA/checkpoints stay ignored.
Unknown accesses are never removed to satisfy the artifact budget.
"""
import hashlib,json,re
from common import *
def canonical(o):return hashlib.sha256(json.dumps(o,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def savecompact(p,o):p.write_text(json.dumps(o,separators=(',',':'))+'\n')
def main():
 clock('compact_receipts_start');packing=[]
 for build in BUILDS:
  p=OUT/('CENSUS_'+build+'.json');old=json.loads(p.read_text());decoded=load_census(build);full=GEN/(build+'_CENSUS_full_before_pack.json')
  if not full.exists():full.write_bytes(p.read_bytes())
  new=dict(decoded)
  for key in ['range_copy_candidates','singleton_accesses','getter_calls']:new[key]=pack_records(new[key])
  if len(json.dumps(new,separators=(',',':')).encode())>1000000:new['accesses']=pack_records(new['accesses'])
  savecompact(p,new);again=load_census(build);assert again==decoded
  packing.append(dict(file=p.name,original_bytes=full.stat().st_size,packed_bytes=p.stat().st_size,decoded_sha256=canonical(decoded),exact_roundtrip=True))
 p=OUT/'GHIDRA_PHASES.json';old=json.loads(p.read_text());full=GEN/'GHIDRA_PHASES_full_before_pack.json'
 if not full.exists():full.write_bytes(p.read_bytes())
 for row in old['phases']:
  cp=row.get('checkpoint')
  if cp:
   rawpath=GEN/(row['phase']+'_checkpoint.json')
   raw=json.loads(rawpath.read_text()) if rawpath.exists() else cp
   names=raw.get('Game_RTTI_vtable_symbols',[])
   vtables=[r for r in names if r['name'].endswith('::vftable')]
   classes=sorted(set(r['name'].rsplit('::',1)[0] for r in vtables))
   summary={k:v for k,v in raw.items() if k not in ('Game_RTTI_vtable_symbols','analyzer_options','anchor_global_refs')}
   summary['vtable_count']=len(vtables);summary['RTTI_class_count']=len(classes);summary['Game_exact_RTTI_matches']=[r for r in names if r['name']=='Game' or r['name'].startswith('Game::')];summary['RTTI_class_examples']=classes[:12]
   summary['global_reference_counts']={k:len(v) for k,v in raw.get('anchor_global_refs',{}).items()};summary['full_checkpoint']=str(rawpath.relative_to(ROOT));row['checkpoint']=summary
  opts=row.get('options')
  if opts:opts.pop('top_level_boolean_options',None)
  log=GEN/(row['phase']+'_console.log');timings={}
  if log.exists():
   for line in log.read_text(errors='replace').splitlines():
    m=re.fullmatch(r'\s+(.+?)\s{2,}([0-9.]+) secs',line)
    if m:timings[m[1]]=float(m[2])
  row['analyzer_seconds']=timings
 savecompact(p,old)
 p=OUT/'WRITERS_both.json'
 if p.exists():
  o=json.loads(p.read_text());full=GEN/'WRITERS_both_full_before_pack.json'
  if not full.exists():full.write_bytes(p.read_bytes())
  for build,b in o['builds'].items():
   unknown=b['UNKNOWN_possible_writers'];b['UNKNOWN_possible_writers']=[r['address'] if isinstance(r,dict) else r for r in unknown]
   ranges=b.pop('range_copy_candidates',[])
   if ranges:
    b['Game_ranges_with_proved_field_overlap']=[r for r in ranges if r['base_class']=='GAME' and r.get('covers_field') is True]
    b['Game_ranges_with_unknown_field_overlap']=[r for r in ranges if r['base_class']=='GAME' and r.get('covers_field') is not True]
    b['range_candidate_count']=len(ranges)
   b['all_range_candidates_receipt']='CENSUS_'+build+'.json#range_copy_candidates';b['UNKNOWN_details_receipt']='CENSUS_'+build+'.json#accesses'
  if isinstance(o.get('current_to_october'),list):o['current_to_october']=pack_records(o['current_to_october'])
  savecompact(p,o)
 p=OUT/'RECONCILE.json'
 if p.exists():
  o=json.loads(p.read_text());full=GEN/'RECONCILE_full_before_pack.json'
  if not full.exists():full.write_bytes(p.read_bytes())
  o['accesses']=unpack_records(o['accesses'])
  # Full pointer expressions remain in the manifest-pinned review stream.
  # Compact UNKNOWN excerpts never serve as positive Game proofs.
  for r in o['accesses']:
   for op in r['SSA']:
    if op.get('classification')!='GAME' and len(op.get('pointer',''))>300:
     value=op['pointer'];op['pointer']=value[:300]+'...';op['full_pointer_sha256']=hashlib.sha256(value.encode()).hexdigest();op['full_pointer_in']='generated/ghidra_review.jsonl'
    if 'inputs' in op:
     text=json.dumps(op['inputs'],separators=(',',':'))
     if len(text)>400:op['inputs_excerpt']=text[:400]+'...';op['full_inputs_sha256']=hashlib.sha256(text.encode()).hexdigest();del op['inputs']
  if len(json.dumps(o,separators=(',',':')))>900000:o['accesses']=pack_records(o['accesses']);o['access_table_encoding']='common.unpack_records; presence-mask-and-values-v1'
  savecompact(p,o)
 p=OUT/'LUA_BINDINGS.json'
 if p.exists():
  o=json.loads(p.read_text());full=GEN/'LUA_BINDINGS_full_before_pack.json'
  if not full.exists():full.write_bytes(p.read_bytes())
  for b in BUILDS:
   o[b]['files']=unpack_records(o[b]['files'])
   for f in o[b]['files']:
    if not f['path'].endswith('/newgame_plus.lua'):
     for call in f['calls']:call.pop('excerpt',None)
   o[b]['source_excerpt_policy']='All file hashes and literal call line/name records retained; full matching Lua/XML bodies are manifest-pinned under generated/lua_sources. Only the short New Game+ excerpts remain inline.'
   o[b]['files']=pack_records(o[b]['files'])
  savecompact(p,o)
 for b in BUILDS:
  p=OUT/('STRUCT_COPIES_'+b+'.json');o=json.loads(p.read_text());allruns=o['runs']
  eligible=[r for r in allruns if r['base_class'] in ('GAME','UNKNOWN')]
  o['runs']=eligible;o['NOT_GAME_runs_outside_requested_destination_scope']=o.get('NOT_GAME_runs_outside_requested_destination_scope',0)+len(allruns)-len(eligible);o['unfiltered_runs_manifest_path']='generated/'+b+'_struct_store_runs.json';savecompact(p,o)
  p=OUT/('LIFECYCLE_'+b+'.json');o=json.loads(p.read_text())
  if isinstance(o.get('per_function'),dict) and o['per_function'].get('encoding')!='presence-mask-and-values-v1':
   rows=[]
   for f,rec in o['per_function'].items():
    r=dict(function=f,**rec);callers=unpack_records(r['direct_callers']);r['direct_callers']=[[c['function'],c['site'],c['kind']] for c in callers];rows.append(r)
   table=pack_records(rows);assert unpack_records(table)==rows;o['per_function']=table;o['direct_caller_columns']=['function','site','kind'];savecompact(p,o)
 dump(OUT/'PACKING.json',dict(schema='presence-mask-and-values-v1',definition='Each row is [presence mask, values]. Bit k means columns[k] is present; values follow present columns in column order. If dictionaries[str(k)] exists, that column value is an index into its dictionary. Missing keys and explicit null are preserved exactly.',census_roundtrips=packing,full_SSA_and_checkpoint_outputs='Ignored generated files are individually pinned in MANIFEST.json.',unknown_rows_dropped=0))
 clock('compact_receipts_complete',files=[dict(path=p.name,bytes=p.stat().st_size) for p in OUT.glob('*.json')]);print(json.dumps(packing,indent=2))
if __name__=='__main__':main()
