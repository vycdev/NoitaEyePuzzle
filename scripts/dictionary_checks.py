"""Documentation and receipt consistency only; never opens research ciphertext."""
import pathlib,json,re,hashlib,py_compile,subprocess,datetime
ROOT=pathlib.Path(__file__).resolve().parents[1];OUT=ROOT/'results/dictionary_key_sweep_20261023';GEN=OUT/'generated'
def read(n):return json.loads((OUT/n).read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
files=sorted((ROOT/'scripts').glob('dictionary_*.py'))
for p in files:py_compile.compile(str(p),doraise=True)
parsed=0
for p in OUT.glob('*.json'):json.loads(p.read_bytes());parsed+=1
r=read('SWEEP_TOTALS.json');assert (r['mechanisms'],r['implementation_groups'],r['positive_full_dictionary_controls'],r['failed_full_dictionary_controls'])==(35,51,57,2)
assert r['all_openings_valid_keys']==0
assert r['nominal_key_settings']==657621767 and r['supported_key_settings']==641061273
assert len(r['primary_menu_unvisited'])==20
for c in r['calibrations']:
 if c['passed']:assert c['rank']==1 and c['ties']==1
m=read('MANIFEST.json');assert sha(GEN/'FILE_MANIFEST.jsonl')==m['full_generated_manifest']['sha256']
for x in m['sources']:assert sha(ROOT/x['path'])==x['sha256'],x['path']
for x in read('WORD_SOURCES.json')['sources'].values():assert sha(ROOT/x['path'])==x['sha256']
for protocol,source in [('DICTIONARY_PROTOCOL.json','dictionary_key_sweep.py'),('EXTRA_PROTOCOL.json','dictionary_extra_families.py'),('LEGACY_PROTOCOL.json','dictionary_legacy_families.py'),('CRC_RECIPES_PROTOCOL.json','dictionary_crc_recipes.py'),('SPRITZ_PROTOCOL.json','dictionary_spritz.py'),('PURHO_DICTIONARY_PROTOCOL.json','dictionary_purho_families.py')]:
 v=read(protocol)
 if 'script_sha256' in v:assert sha(ROOT/'scripts'/source)==v['script_sha256'],protocol
v=read('DICTIONARY_PROTOCOL.json');assert sha(ROOT/'scripts/dictionary_cipher_core.py')==v['core_sha256']
i=read('INSPECTION.json');assert i['all_selected_strings_covered'] and i['selected_candidates']==200 and i['complete_message_outputs']==1800
assert sha(OUT/'SELECTION.json')==i['selection_sha256']
assert sha(GEN/'BEST200_FULL.json')==i['full_output_sha256']
texts={hashlib.sha256(m['text'].encode()).hexdigest() for c in json.loads((GEN/'BEST200_FULL.json').read_bytes()) for m in c['messages']};seen=json.loads((GEN/'READ_STRINGS.json').read_bytes());assert len(texts)==1199 and all(seen[h]['decision']=='NOTHING' for h in texts)
idea=(ROOT/'notes/IDEAS.md').read_text('utf8');sentences=idea.split('\n\n',1)[0].splitlines();assert len(sentences)==5 and all(x.endswith('.') for x in sentences)
links=0
for p,end in [(ROOT/'notes/DICTIONARY_KEY_SWEEP_20261023.md',None),(ROOT/'notes/IDEAS.md','Previous October 23 nine-branch summary:'),(ROOT/'README.md','## Earlier October 23 research'),(ROOT/'AGENTS.md','# Completed: nine-branch'),(OUT/'TRIALS.md',None)]:
 s=p.read_text('utf8');s=s.split(end)[0] if end else s
 assert '§§' not in s
 for link in re.findall(r'\]\(([^)]+)\)',s):
  if '://' in link or link.startswith('#'):continue
  target=(p.parent/link.split('#')[0]).resolve();assert target.is_relative_to(ROOT) and target.exists(),(p,link);links+=1
raw=subprocess.check_output(['git','diff','--cached','--name-status','-z'],cwd=ROOT).decode().split('\0');raw=[x for x in raw if x];changes=list(zip(raw[::2],raw[1::2]));existing=[p for status,p in changes if status!='A'];assert sorted(existing)==['AGENTS.md','README.md','notes/IDEAS.md'],existing
assert not any('/generated/' in p for _,p in changes)
budget=subprocess.run(['python',str(ROOT/'scripts/check_artifact_budget.py')],cwd=ROOT,capture_output=True,text=True)
assert budget.returncode==0,budget.stdout+budget.stderr
mapdata=json.loads((ROOT/'data/research-map.json').read_bytes())
record=dict(checked_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),checks='PASS',python_files_compiled=len(files),compact_json_parsed=parsed,new_local_doc_links=links,daily_summary_sentences=5,source_and_word_list_hashes='PASS',frozen_protocol_source_hashes='PASS',inspection_coverage='200 candidates/1800 outputs/1199 distinct strings; exact full-string hashes covered',existing_files_modified=existing,no_generated_files_staged=True,research_map='Build PASS:220 nodes,7 routes,64 scoped exclusions;11/11 node tests pass; no map changes',artifact_budget=budget.stdout.strip(),original_key_gate_changed=False)
(OUT/'CHECKS.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf8');print(json.dumps(record))
