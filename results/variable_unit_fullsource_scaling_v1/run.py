#!/usr/bin/env python3
"""One capped whole-public-corpus scaling check for frozen v2 plants."""
import argparse, hashlib, json, subprocess, sys, time, unicodedata
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]; HERE=Path(__file__).resolve().parent
SOLVER=ROOT/'scripts'/'variable_unit_source_search.py'; PG=ROOT/'scripts'/'homophonic_source_screen.py'
FIXTURES={
 'EN':(ROOT/'scratch'/'variable_unit_natural_calibration_v2'/'EN_result.json','data/reference_texts/kalevala_english_pg5186.txt','e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017','ABCDEFGHIJKLMNOPQRSTUVWXYZ'),
 'FI':(ROOT/'scratch'/'variable_unit_natural_calibration_v2'/'FI_result.json','data/reference_texts/kalevala_finnish_pg7000.txt','23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631','ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ'),
}
SETTINGS={'schema':'variable-unit-fullsource-scaling-started-v1','hypothesis':'The unchanged solver recovers each fixed v2 natural-text plant from the entire normalized Gutenberg body rather than an 8000-character window.','source_scope':'entire exact PG envelope body, NFC uppercase, retain exact alphabet A-Z for EN and A-ZÅÄÖ for FI','fixed_plants':'reuse v2 planted code bodies, 83-entry keys, plaintext chunks and source offsets verbatim; no replanting, reseeding, or key/text changes','solver':'scripts/variable_unit_source_search.py::solve unchanged','max_unit_length':3,'node_cap':200000,'per_language_process_timeout_seconds':60,'timeout_scope':'includes corpus byte read/hash, PG parse, normalization, solver indexing/search, and verification','decision':'record exact literal witness, UNKNOWN_NODE_CAP, or UNKNOWN_PROCESS_CAP; no budget increases or reruns','reference_hashes':{k:v[2] for k,v in FIXTURES.items()}}
def sha(b):return hashlib.sha256(b).hexdigest()
def ident(p):
 b=p.read_bytes();return {'path':str(p.relative_to(ROOT)),'bytes':len(b),'sha256':sha(b)}
def worker(lang):
 m=json.loads((HERE/f'{lang}_STARTED.json').read_text(encoding='utf-8'))
 if m['settings']!=SETTINGS:raise ValueError('frozen settings mismatch')
 fp,rel,expected,alphabet=FIXTURES[lang]
 for name,p in [('driver',Path(__file__)),('solver',SOLVER),('pg_reader',PG),(f'plant_fixture_{lang.lower()}',fp)]:
  if sha(p.read_bytes())!=m['sources'][name]['sha256']:raise ValueError('frozen source/fixture changed: '+name)
 fixture=json.loads(fp.read_text(encoding='utf-8'))
 if fixture.get('solver_result',{}).get('status')!='MATCHED_FINITE_SOURCE' or fixture.get('plant',{}).get('status')!='PLANTED':raise ValueError('v2 positive fixture missing')
 if fixture['reference']['path']!=rel or fixture['reference']['sha256']!=expected:raise ValueError('v2 reference authority mismatch')
 blob=(ROOT/rel).read_bytes();observed=sha(blob)
 if observed!=expected:raise ValueError('reference digest mismatch')
 import types
 pg=types.ModuleType('pg_helper');pg.__file__=str(PG);exec(compile(PG.read_bytes(),str(PG),'exec'),pg.__dict__)
 body=pg.pg_body(blob.decode('utf-8',errors='strict'))
 norm=unicodedata.normalize('NFC',unicodedata.normalize('NFC',body).upper())
 normalized=''.join(c for c in norm if c in alphabet)
 cipher=fixture['plant']['bodies'];plains=fixture['plant']['plaintexts'];starts=fixture['plant']['starts'];ends=fixture['plant']['ends'];units=fixture['dictionary']
 if any(len(b)!=n for b,n in zip(cipher,(98,102,117,101,136,123,118,119))):raise ValueError('fixed cipher lengths mismatch')
 sources=[normalized]*len(cipher)
 sys.path.insert(0,str(ROOT/'scripts'));import variable_unit_source_search as solver
 result=solver.solve(cipher,sources,max_unit_length=3,node_cap=200000)
 solver.verify(cipher,sources,result,max_unit_length=3)
 recovered=None if result['key'] is None else [''.join(result['key'][c] for c in b) for b in cipher]
 planted_key_exact=(result['key'] is not None and all(result['key'].get(c)==units[c] for b in cipher for c in set(b)))
 planted_offsets_exact=(result['placements'] is not None and all(result['placements'][i]==[starts[i]+fixture['window_start_in_normalized_text'],ends[i]+fixture['window_start_in_normalized_text']] for i in range(8)))
 # Each original span must still match the normalized complete source at its translated source offset.
 planted_literal=all(normalized[starts[i]+fixture['window_start_in_normalized_text']:ends[i]+fixture['window_start_in_normalized_text']]==plains[i] for i in range(8))
 out={'schema':'variable-unit-fullsource-scaling-result-v1','language':lang,'status':result['status'],'reference':{'path':rel,'sha256':observed,'bytes':len(blob)},'normalized_source_length':len(normalized),'fixed_cipher_lengths':[len(x) for x in cipher],'fixed_used_labels':sorted({c for b in cipher for c in b}),'fixed_plant_source_offsets':[starts[i]+fixture['window_start_in_normalized_text'] for i in range(8)],'plant_literals_still_exact':planted_literal,'solver_result':result,'recovered_plaintexts':recovered,'planted_key_exact_on_used_labels':planted_key_exact,'planted_offsets_exact':planted_offsets_exact,'recovered_plaintexts_exact':recovered==plains,'cap_scope':'single 60-second child process, including preprocessing and exact-witness checks'}
 (HERE/f'{lang}_result.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--worker',choices=['EN','FI']);a=ap.parse_args();marker=HERE/'STARTED.json'
 if a.worker:worker(a.worker);return
 if marker.exists():raise FileExistsError('exclusive STARTED already exists')
 src={n:ident(p) for n,p in [('driver',Path(__file__)),('solver',SOLVER),('pg_reader',PG)]}
 for lang,(fp,_,_,_) in FIXTURES.items():src[f'plant_fixture_{lang.lower()}']=ident(fp)
 with marker.open('x',encoding='utf-8') as f:json.dump({'settings':SETTINGS,'sources':src,'created_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'reference_data_read_after_marker':True},f,ensure_ascii=False,indent=2);f.write('\n')
 for lang in ('EN','FI'):
  # worker expects a language-specific fixture identity; select it without changing the frozen fixture digests.
  marker_data=json.loads(marker.read_text(encoding='utf-8'))
  (HERE/f'{lang}_STARTED.json').write_text(json.dumps(marker_data,ensure_ascii=False,indent=2),encoding='utf-8')
  try:
   p=subprocess.run([sys.executable,str(Path(__file__)),'--worker',lang],cwd=ROOT,timeout=60,capture_output=True,text=True)
   if p.returncode: (HERE/f'{lang}_error.txt').write_text(f'exit={p.returncode}\n{p.stderr[-2500:]}',encoding='utf-8')
  except subprocess.TimeoutExpired:
   (HERE/f'{lang}_result.json').write_text(json.dumps({'schema':'variable-unit-fullsource-scaling-result-v1','language':lang,'status':'UNKNOWN_PROCESS_CAP','stage':'timeout may have occurred during reference read, normalization, indexing, solve, or validation; exact stage unknown'},indent=2),encoding='utf-8')
if __name__=='__main__':main()
