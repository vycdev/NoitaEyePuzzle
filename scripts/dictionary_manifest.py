"""Hash only this task's generated tree and explicit reproducible source files."""
import pathlib,json,hashlib,sys,platform,datetime
ROOT=pathlib.Path(__file__).resolve().parents[1];OUT=ROOT/'results/dictionary_key_sweep_20261023';GEN=OUT/'generated'
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
files=sorted(p for p in GEN.rglob('*') if p.is_file() and p.name!='FILE_MANIFEST.jsonl')
entries=[dict(path=str(p.relative_to(GEN)).replace('\\','/'),bytes=p.stat().st_size,sha256=sha(p)) for p in files]
full=GEN/'FILE_MANIFEST.jsonl';full.write_text(''.join(json.dumps(x,ensure_ascii=True,separators=(',',':'))+'\n' for x in entries),encoding='utf8')
versions={}
for p in sorted((GEN/'deps').glob('*.dist-info/METADATA')):
 lines=p.read_text('utf8').splitlines();name=next(x[6:] for x in lines if x.startswith('Name: '));version=next(x[9:] for x in lines if x.startswith('Version: '));versions[name]=version
sources=sorted((ROOT/'scripts').glob('dictionary_*.py'))
sources += [ROOT/'scripts'/x for x in ['card_trick_key_sweep.py','purho_card_magic.py','build_research_map.py','check_artifact_budget.py']]
record=dict(created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),python=sys.version,platform=platform.platform(),start_head='4f5e5dba21c7b4b3ec6dd7c72b7437668dc5fc46',generated_root=str(GEN.relative_to(ROOT)).replace('\\','/'),generated_files=len(entries),generated_bytes=sum(e['bytes'] for e in entries),full_generated_manifest=dict(path='generated/FILE_MANIFEST.jsonl',bytes=full.stat().st_size,sha256=sha(full)),dependencies=versions,sources=[dict(path=str(p.relative_to(ROOT)).replace('\\','/'),bytes=p.stat().st_size,sha256=sha(p)) for p in sources],input_receipts=['WORD_SOURCES.json','NOITA_SOURCE_SCOPE.json','NOITA_LITERAL_KEYS.json','PURHO_DICTIONARY_PROTOCOL.json','H6_PROTOCOL.json','DICTIONARY_PROTOCOL.json'],word_list_hashes=json.loads((OUT/'WORD_SOURCES.json').read_bytes())['sources'],reproduction='Exact executed sources and hashes; named input receipts pin data and public source bytes. Use a fresh checkout/output tree and preserve this run unchanged. Future research needs new owner authorization and a new deadline; do not bypass the retained original gate. Lists, dependencies, JIT caches, full candidates, failed source snapshots and logs remain ignored. No private tree traversal occurred.',hash_scope='This task generated directory only; explicit task scripts and named public implementation files. No broad scratch/results/raw/truth scan.')
(OUT/'MANIFEST.json').write_text(json.dumps(record,indent=2,ensure_ascii=True)+'\n',encoding='utf8')
print(json.dumps(dict(generated_files=len(entries),generated_bytes=record['generated_bytes'],manifest_bytes=full.stat().st_size,source_files=len(sources),dependencies=versions)))
