"""Restore inputs and sealed census bytes; no key search, gate or law rerun."""
from rsync997_common import *
import argparse,shutil
import rsync997_extended as Main
import rsync997_fallback_models as Fallback
import rsync997_lower_models as Lower
import rsync997_source as MainSource
import rsync997_fallback_source as FallbackSource
import rsync997_lower_source as LowerSource
import rsync997_sources as Fetch
import rsync997_nulls as Null

def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--destination',required=True);ap.add_argument('--download-missing',action='store_true');ap.add_argument('--smoke',action='store_true');a=ap.parse_args();dest=Path(a.destination).resolve();assert dest.is_relative_to(G.resolve())and dest!=G.resolve();assert not dest.exists(),'Use a fresh restoration directory'
 for p in[dest,dest/'inputs',dest/'answers',dest/'outputs',dest/'books',dest/'tmp',dest/'cache']:p.mkdir(parents=True,exist_ok=True)
 for k in['TMPDIR','TMP','TEMP']:os.environ[k]=str(dest/'tmp')
 os.environ['CLANG_MODULE_CACHE_PATH']=str(dest/'cache/clang')
 spec=read(R/'RESTORE_SPEC997.json');cases={c['name']:c for c in spec['cases']};books={(b['alphabet'],b['book']):b for b in spec['books']};prepared={};models={'main':Main,'fallback':Fallback,'lower':Lower};MainSource.G=FallbackSource.G=LowerSource.G=Fetch.G=dest
 def book(alpha,bid):
  p=dest/'books'/f'{alpha}_{bid}.txt'
  if not p.exists():
   old=G/'books'/p.name
   if old.exists():shutil.copyfile(old,p)
   elif a.download_missing:Fetch.fetch(alpha,bid)
   else:raise RuntimeError(('MISSING_PUBLIC_BOOK',alpha,bid,'Use --download-missing'))
  assert sha(p)==books[(alpha,bid)]['normalized_sha256'],'PUBLIC_SOURCE_PIN_MISMATCH'
 def case(name):
  if name in prepared:return prepared[name]
  c=cases[name];group=c['group'];j=c['proposal'];M=models[group];alpha='A'+str(M.AA[j]);book(alpha,c['book'])
  src=LowerSource.prepare_for(j,alpha,c['book'],c['source_seed'])if group=='lower'else(FallbackSource.prepare if group=='fallback'else MainSource.prepare)(alpha,c['book'],c['source_seed'])
  ct=M.encode(j,c['key'],src['plaintext']);inp=dest/'inputs'/f'{name}.json';ans=dest/'answers'/f'{name}.json';write(inp,dict(ciphertext=ct,**c['input_fields']));write(ans,dict(key=c['key'],source=src));assert sha(inp)==c['input_sha256']and sha(ans)==c['answer_sha256'];prepared[name]=(ct,src);return ct,src
 selected={'pilot_00_0','fb_pilot_00_0','lowerb_gate_01_0'}if a.smoke else set(cases)
 for name in sorted(selected):case(name)
 if(G/'null.dylib').exists():shutil.copyfile(G/'null.dylib',dest/'null.dylib')
 else:subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/rsync997_null_kernel.cpp'),str(ROOT/'scripts/rsync997_null_detect.cpp'),'-o',str(dest/'null.dylib')],check=True,env=os.environ.copy())
 Null.G=dest;records=[]
 for shard in spec['receipt_shards']:assert sha(ROOT/shard['path'])==shard['sha256'];records.extend(read(ROOT/shard['path'])['rows'])
 packet=json.loads(spec['framed_packet_compact_json']);counts=collections.Counter()
 if not a.smoke:write(dest/'EYE_INPUT.json',packet);assert sha(dest/'EYE_INPUT.json')==spec['framed_packet_sha256']
 # The128 development control inputs use one documented deterministic RNG.
 controls={};rng=random.Random(997190000)
 for j in range(32):
  for i in range(4):
   pt=[[rng.randrange(Main.AA[j])for _ in range(n)]for n in L];key=rng.randrange(Main.DOMAIN);name=f'control_{j:02d}_{i}'
   if not a.smoke or name=='control_00_0':controls[name]=dict(ciphertext=Main.encode(j,key,pt),proposal=j,ranges=[[max(0,key-16),min(Main.DOMAIN,key+17)]])
 for row in records:
  name=row['name']
  if a.smoke and name not in selected and row.get('parent')not in selected and name!='control_00_0':continue
  if name in controls:
   write(dest/'inputs'/f'{name}.json',controls[name]);assert sha(dest/'inputs'/f'{name}.json')==row['input_sha256'];counts['control_inputs']+=1
  elif'parent'in row:
   if row['parent']=='EYE_INPUT':parent=packet['ciphertext'];extra=[]
   else:
    parent,src=case(row['parent']);extra=[p for p in src['pairs']if pattern(parent[p[0]][p[1]:p[1]+p[4]])==pattern(parent[p[2]][p[3]:p[3]+p[4]])]
   null,cert=Null.null904(parent,row['null_seed'],extra);assert null is not None;write(dest/'inputs'/f'{name}.json',dict(ciphertext=null,**row['input_fields']));assert sha(dest/'inputs'/f'{name}.json')==row['input_sha256'];counts['null_inputs']+=1
  payload=dict(row['output'])
  if'selected_plaintext_sha256'in row:
   _,src=case(name);payload['selected_plaintext']=src['plaintext'];assert digest(payload['selected_plaintext'])==row['selected_plaintext_sha256']
  out=dest/'outputs'/f'{name}.json';write(out,payload);assert sha(out)==row['output_sha256'];counts['sealed_outputs']+=1
 write(dest/'RESTORATION.json',dict(known_source_cases=len(prepared),counts=dict(counts),all_reconstructed_bytes_match=True,key_search_calls=0,eye_search_calls=0,law_applications=0,original_case_paths_overwritten=False,smoke=a.smoke));print(canon(read(dest/'RESTORATION.json')))
if __name__=='__main__':main()
