"""Preserve exact Noita identifiers and full English names as additional literal keys."""
import json,re,csv,io,unicodedata,struct,hashlib
from pathlib import Path
import dictionary_key_sweep as base
from historical_wak_source import read_index
ROOT=base.ROOT;GEN=base.GEN;OUT=base.OUT
ALLOWED=set(chr(i) for i in range(32,127))|set('ÅÄÖ')
def main():
 base.save('NOITA_SOURCE_SCOPE.json',dict(inputs=['results/tier1_keyword_autokey_20261010/generated/KEYS.json','results/historical_runtime_translations_20261016/generated/payload-2326595580679356504-retry3/data/translations/common_new.csv','C:/Program Files (x86)/Steam/steamapps/common/Noita/data/translations/common.csv'],WAKs=['results/historical_first_release_v1/generated/payload-2326595580679356504/data/data.wak','C:/Program Files (x86)/Steam/steamapps/common/Noita/data/data.wak'],members=['data/scripts/gun/gun_actions.lua','data/materials.xml','data/biome/_biomes_all.xml'],translation_rows='id starts action_,perk_,item_,biome_,material_; retain exact row identifier, full English text and concatenated alphabetic words as explicitly separate spellings.',normalization='NFC uppercase; collapse whitespace only. Keep spaces, underscores, digits, punctuation and paths literally. Only printable ASCII andÅÄÖ eligible; omitted source forms counted, never repaired. For English names also explicitly enumerate the word-concatenation spelling already used in literal/pair menus.',Eye_reads=0))
 origins={};inputs=[];omitted=0
 def read(path):
  b=Path(path).read_bytes();inputs.append(dict(path=str(path),bytes=len(b),sha256=hashlib.sha256(b).hexdigest()));return b
 def add(s,origin):
  nonlocal omitted
  key=' '.join(unicodedata.normalize('NFC',s).upper().split())
  if not key:return
  if not set(key)<=ALLOWED:omitted+=1;return
  origins.setdefault(key,[]).append(origin)
 p=ROOT/'results/tier1_keyword_autokey_20261010/generated/KEYS.json';raw=read(p);assert hashlib.sha256(raw).hexdigest()=='40e8bdd6b3aa404a1572742406e338d33f36b93cee3d68448582afd95568b835'
 for r in json.loads(raw)['keys']:add(r['normalized'],dict(source='original1176literal_registry',id=r['id']))
 paths=[ROOT/'results/historical_runtime_translations_20261016/generated/payload-2326595580679356504-retry3/data/translations/common_new.csv',Path('C:/Program Files (x86)/Steam/steamapps/common/Noita/data/translations/common.csv')]
 for p in paths:
  rows=list(csv.reader(io.StringIO(read(p).decode('utf-8-sig'))));header=rows[0];en=header.index('en')
  for row in rows[1:]:
   if not row or not row[0].startswith(('action_','perk_','item_','biome_','material_')):continue
   origin=dict(source=str(p),row_id=row[0]);add(row[0],dict(origin,spelling='exact identifier'))
   if en<len(row) and row[en]:
    add(row[en],dict(origin,spelling='full English field'))
    concat=''.join(re.findall('[A-Za-zÅÄÖåäö]+',row[en]));add(concat,dict(origin,spelling='explicit concatenation of alphabetic words'))
 for p in [ROOT/'results/historical_first_release_v1/generated/payload-2326595580679356504/data/data.wak',Path('C:/Program Files (x86)/Steam/steamapps/common/Noita/data/data.wak')]:
  with p.open('rb') as f:
   count=struct.unpack('<4I',f.read(16))[1];f.seek(0);_,idx=read_index(f,p.stat().st_size,count)
   for member in ('data/scripts/gun/gun_actions.lua','data/materials.xml','data/biome/_biomes_all.xml'):
    e=idx[member];f.seek(e['offset']);b=f.read(e['bytes']);inputs.append(dict(archive=str(p),member=member,bytes=len(b),sha256=hashlib.sha256(b).hexdigest()));text=b.decode('utf-8-sig')
    pattern=r'\bid\s*=\s*[\"\']([^\"\']+)[\"\']' if member.endswith('.lua') else r'\b(?:name|biome_filename)=\"([^\"]+)\"'
    for value in re.findall(pattern,text):add(value,dict(archive=str(p),member=member,spelling='literal ID/name/path'))
 primary=set((GEN/'keys.txt').read_text('utf8').splitlines());new=sorted(set(origins)-primary)
 (GEN/'noita_keys.txt').write_text('\n'.join(new)+'\n',encoding='utf8');(GEN/'noita_origins.json').write_text(json.dumps({k:origins[k] for k in sorted(origins)},ensure_ascii=True),encoding='utf8')
 base.save('NOITA_LITERAL_KEYS.json',dict(raw_distinct_normalized_literals=len(origins),already_in_primary_dictionary=len(set(origins)&primary),additional_keys=len(new),unsupported_source_forms=omitted,key_list_sha256=base.sha((GEN/'noita_keys.txt').read_bytes()),origins_sha256=base.sha((GEN/'noita_origins.json').read_bytes()),inputs=inputs,Eye_reads=0))
 print(json.dumps(base.load('NOITA_LITERAL_KEYS.json')),flush=True)
if __name__=='__main__':main()
