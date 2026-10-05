import hashlib, json
root='results/hold_cycle_assignment_design_v1/'
files=['STARTED.json','run_design.py','result.json','DESIGN.md']
hashes={p:hashlib.sha256(open(root+p,'rb').read()).hexdigest() for p in files}
obj={'status':'PASS','scope':'Synthetic only; no Eye numeric data or actual inputs read.','result':'Exact all-label/all-cycle-partition minimum-support formulation is a genuinely stronger finite invariant than the recorded reuse-enabled four-heavy relaxation. Fixed negative synthetic case separates them (exact=6 versus relaxation=1); planted positive case survives at support2; 30 random small cases agree with direct enumeration.','limits':'Direct exact algorithm is exponential/factorial at 82 labels. No actual 82-label minimum was computed; practical feasibility remains open.','hashes':hashes}
with open(root+'completion.json','w',encoding='utf-8',newline='\n') as f:json.dump(obj,f,indent=2);f.write('\n')
print(json.dumps(obj,indent=2))
