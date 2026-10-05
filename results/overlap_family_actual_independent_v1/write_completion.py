import hashlib,json
root='results/overlap_family_actual_independent_v1/'
paths=['attempt_03/STARTED.json','attempt_03/audit.py','result.json','STARTED.json','audit.py','attempt_02/STARTED.json']
h={p:hashlib.sha256(open(root+p,'rb').read()).hexdigest() for p in paths}
out={'status':'PASS','audit':'Independent actual first-eight graph/certificate validation and fixed illustration DSU checks','result_path':root+'result.json','hashes':h,'provenance_caveats':['Attempt1 and attempt2 are preserved. Attempt1 mislabeled the root control-result SHA as the graph-result SHA and stopped before parsing either JSON; attempt2 made no content read and was superseded after the root completion receipt supplied the actual result SHA. Attempt3 is the executed attempt and pins both correct digests.'],'scope':'Only the first-eight projection and root graph result; no ninth, private fixture, or other actual input.'}
with open(root+'COMPLETION.json','w',encoding='utf-8',newline='\n') as f:json.dump(out,f,indent=2);f.write('\n')
print(json.dumps(out,indent=2))
