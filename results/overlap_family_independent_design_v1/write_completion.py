import hashlib,json
r='results/overlap_family_independent_design_v1/'
paths=['attempt_02/STARTED.json','attempt_02/run_checks.py','result.json','DESIGN.md']
hashes={p:hashlib.sha256(open(r+p,'rb').read()).hexdigest() for p in paths}
obj={'status':'PASS','proof':'Connected equality graph forces common border positions; full coverage when 2r>=w makes all words identical; otherwise injectivity requires N<=K^(w-2r). Universal constant-border/interior construction makes the bound exact.','prior_art_scope':'Generalizes already-recorded fixed cases; no new Eye data result.','controls':'3026 exhaustive N=2 satisfying graph-word assignments; 81 exact constructions; disconnected limitation control passed.','first_attempt':'Preserved in parent directory; failed only in synthetic constructor when 2r>w. Corrected attempt frozen before rerun.','limits':'Shared injective fixed-width codebook/common overlap/common adjacency graph premise; no actual input tested.','hashes':hashes}
with open(r+'completion.json','w',encoding='utf-8',newline='\n') as f:json.dump(obj,f,indent=2);f.write('\n')
print(json.dumps(obj,indent=2))

