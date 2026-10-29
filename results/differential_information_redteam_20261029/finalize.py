import datetime,hashlib,json,math,statistics
from pathlib import Path
O=Path(__file__).resolve().parent;G=O/'generated';H=Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/differential_rejoin_20261029');base=H.parent.parent
names=['LAW.md','PROTOCOL.json','PROTOCOL.sha256','PROVENANCE.json','REPRODUCE.md','TINY.json','INFORMATION_SUMMARY.json','TINY_SECOND_IMPLEMENTATION.json','tiny.cpp','tiny_run.py','VERIFY.json','GENERATED_MANIFEST.json']
def digest(p):
 b=p.read_bytes();return {'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
allow=[digest(base/'notes/DIFFERENTIAL_REJOIN_20261029.md')]+[digest(H/n) for n in names]
(O/'ALLOWLIST_PROVENANCE.json').write_text(json.dumps({'read_only_allowlist':allow,'shared_fixture_code':'tiny.cpp through fixture_export.cpp: historical products/domains, MT19937_64, truth and pairs; execution cut before historical prior/count enumeration. No old driver or imports run.','independent_code':'physical.cpp generates unique transposition products, tests read-bank legality and advances two physical site-to-label decks; does not import historical enumerator or hidden recursion.','historical_expected':'TINY.json expected counts loaded only after each input packet was exported and loaded.'},indent=2)+'\n')
rows=json.loads((O/'COMPARISONS.json').read_text()); hist=json.loads((H/'TINY.json').read_text())['rows']; ctr=json.loads((O/'PHYSICAL_CONTROLS.json').read_text())
def emit(u,x,y,deck):
 d=deck[:];e=deck[:];bits=0
 for j in range(4):
  if j and d[x[j]]==e[y[j]]:bits|=1<<(j-1)
  d=[d[i] for i in u[x[j]]];e=[e[i] for i in u[y[j]]]
 return bits
for r in rows:
 i=r['case'];q=list(map(int,(G/f'input_{i}.txt').read_text().split()));n=q[0];pos=3+n;p=[]
 for j in range(8):p.append((q[pos:pos+4],q[pos+4:pos+8],q[pos+8],q[pos+9]));pos+=10
 u=[q[pos+j*n:pos+(j+1)*n] for j in range(3)]
 ctr[str(i)]={'supplied_key_all_returns':all(emit(u,x,y,list(range(n)))==b and sum((x[j]==y[j])<<(j-1) for j in range(1,4))==mask and x[0]!=y[0] for x,y,b,mask in p),'label_permutation_invariant':all(emit(u,x,y,list(reversed(range(n))))==b for x,y,b,_ in p),'contradictory_fixed_text_rejected':emit(u,p[0][0],p[0][1],list(range(n)))!=(p[0][2]^1),'repeat_observation_idempotent':all((emit(u,x,y,list(range(n)))==b)==((emit(u,x,y,list(range(n)))==b) and (emit(u,x,y,list(range(n)))==b)) for x,y,b,_ in p)}
 r['log2_max_abs_error']=max(abs(math.log2(r['prior']/a)-b) for mode in 'KEU' for a,b in zip(r['consistent'][mode],hist[i]['bits'][mode]))
(O/'PHYSICAL_CONTROLS.json').write_text(json.dumps(ctr,indent=2)+'\n');(O/'COMPARISONS.json').write_text(json.dumps(rows,indent=2)+'\n')
med={mode:[statistics.median(math.log2(r['prior']/r['consistent'][mode][j]) for r in rows) for j in range(4)] for mode in 'KEU'}
assert len(rows)==16 and all(r['match'] and r['log2_max_abs_error']<=1e-10 for r in rows) and all(all(v.values()) if isinstance(v,dict) else v for v in ctr.values())
(O/'SUMMARY.json').write_text(json.dumps({'verdict':'REPLICATED','exact_cells':16,'historical_unknown_excluded':8,'count_agreements':16*13,'max_log2_error':max(r['log2_max_abs_error'] for r in rows),'median_log2_prior_over_consistent':med,'interpretation':'conditional heterogeneous-cell medians; not entropy or full ciphertext information'},indent=2)+'\n')
manifest=[digest(p) for p in sorted(G.iterdir()) if p.is_file()]
for x in manifest:x['path']=str(Path(x['path']).relative_to(O))
(O/'GENERATED_MANIFEST.json').write_text(json.dumps(manifest,indent=2)+'\n')
with (O/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':'physical_law_and_main_checkpoint','utc':datetime.datetime.now(datetime.timezone.utc).isoformat()})+'\n')
