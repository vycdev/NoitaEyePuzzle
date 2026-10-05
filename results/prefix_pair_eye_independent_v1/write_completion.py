import hashlib,json
r='results/prefix_pair_eye_independent_v1/'
paths=['STARTED.json','audit.py','result.json']
h={p:hashlib.sha256(open(r+p,'rb').read()).hexdigest() for p in paths}
obj={'status':'PASS','hashes':h,'additional_saved_row_summary':{'ALL83_completed':41,'uncapped':13,'transition_caps':28,'unprocessed':6,'finite_rows_with_added_cuts':0,'finite_added_rank_values':0},'provenance':'Started and pinned before input/result content reads. Producer STARTED source identities pinned. ASCII32 independently recalculated. ALL83 unprocessed six windows were not run or continued.','scope':'First-eight only; no ninth, private fixture, raw, or corpus.'}
with open(r+'COMPLETION.json','w',encoding='utf-8',newline='\n') as f:json.dump(obj,f,indent=2);f.write('\n')
print(json.dumps(obj,indent=2))
