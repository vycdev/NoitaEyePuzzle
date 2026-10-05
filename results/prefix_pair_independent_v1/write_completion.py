import hashlib,json
root='results/prefix_pair_independent_v1/'
paths=['STARTED.json','candidate_frozen.py','run_oracle.py','result.json']
h={p:hashlib.sha256(open(root+p,'rb').read()).hexdigest() for p in paths}
obj={'status':'PASS','candidate_solver_sha256':'4a2349ec020e1b0a44bfaa686ff530a058ff458447325a5a7d286e0ce20998ae','hashes':h,'summary':'Exact agreement with full-deck literal oracle on 48 bounded deterministic cases plus one planted path (reported in total oracle cases49); all initial-pair and event-local q supports matched. Explicit cap returned UNKNOWN_CAP with empty supports and partial_support_discarded=true.','limits':'Synthetic exact-pair relaxation only; the independent oracle intentionally treats nontracked observations as anonymous inequalities and imposes no cross-event q equality.'}
with open(root+'COMPLETION.json','w',encoding='utf-8',newline='\n') as f:json.dump(obj,f,indent=2);f.write('\n')
print(json.dumps(obj,indent=2))
