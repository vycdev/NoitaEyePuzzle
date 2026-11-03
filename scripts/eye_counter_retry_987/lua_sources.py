"""Read only Lua/XML callers of the requested recovered native bindings."""
import hashlib,json,re,struct
from pathlib import Path
from common import *
def wak_index(data):
 version,count,first,pad=struct.unpack_from('<4I',data)
 assert version==pad==0 and 16<=first<=len(data) and count<1000000
 cursor=16;out={}
 for _ in range(count):
  offset,size,n=struct.unpack_from('<3I',data,cursor);cursor+=12;name=data[cursor:cursor+n].decode('utf8');cursor+=n
  assert cursor<=first and offset>=first and offset+size<=len(data) and name.startswith('data/') and '..' not in name.split('/') and name not in out
  out[name]=(offset,size)
 assert cursor==first;return out
def main():
 clock('stage4_lua_sources_start');result={}
 for build,cfg in BUILDS.items():
  regfile=GEN/(build+'_registrations.json');regs=json.loads(regfile.read_text()) if regfile.exists() else []
  # Lifecycle primitives are explicit owner-requested anchors. Additional names
  # are included only if a native caller path to a Game writer was recovered.
  names={'BiomeMapLoad_KeepPlayer','BiomeMapLoad','SessionNumbersSetValue','SessionNumbersGetValue'}
  native=GEN/(build+'_lifecycle_all_paths.json')
  if native.exists():
   for r in json.loads(native.read_text()):
    if r['base_class']=='GAME' and int(r['function'],16)!=cfg['ctor']:
     for e in r['paths']['entry_candidates']:names.update(e['Lua_name_candidates'])
  wak=Path.home()/'noita_game'/cfg['folder']/'data/data.wak';b=wak.read_bytes();index=wak_index(b);rows=[];counts=0;calls=0
  wanted=[n for n in sorted(names) if len(n)>3];pattern=re.compile(r'\b(?:'+'|'.join(map(re.escape,wanted))+r')\s*\(')
  for name,(off,size) in index.items():
   if not name.lower().endswith(('.lua','.xml')):continue
   counts+=1;raw=b[off:off+size];text=raw.decode('utf8',errors='replace');lines=text.splitlines();hits=[]
   for k,line in enumerate(lines):
    match=pattern.search(line)
    if not match:continue
    calls+=1;hits.append(dict(line=k+1,binding=match.group(0).split('(')[0].strip(),excerpt='\n'.join(lines[max(0,k-2):min(len(lines),k+3)])))
   if hits:
    dest=GEN/'lua_sources'/build/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(raw)
    rows.append(dict(path=name,bytes=size,sha256=hashlib.sha256(raw).hexdigest(),calls=hits))
  tables=pack_records([dict(name=r['name'],function=r['function'],source_address=r.get('table_address',r.get('name_site')),format=r['format'],status=r['status']) for r in regs])
  (OUT/('LUA_TABLES_'+build+'.json')).write_text(json.dumps(tables,separators=(',',':'))+'\n')
  result[build]=dict(native_binding_candidate_count=len(regs),native_binding_tables_receipt='LUA_TABLES_'+build+'.json',requested_anchor_candidates=[r for r in regs if r['name'] in names],queried_names=sorted(names),Lua_XML_members_scanned=counts,matching_source_files=len(rows),literal_call_count=calls,files=rows,qualification='Only matching Lua/XML bodies were extracted. Constructor reachability is conditional lazy Game creation, not a counter reset. Literal syntax is not proof a call executes in an ordinary run. Dynamic or computed binding calls remain UNKNOWN.')
 dump(OUT/'LUA_BINDINGS.json',result);clock('stage4_lua_sources_complete',files={b:result[b]['matching_source_files'] for b in BUILDS})
if __name__=='__main__':main()
