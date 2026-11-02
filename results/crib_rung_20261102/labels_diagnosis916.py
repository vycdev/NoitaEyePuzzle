from common916 import *
from solve916 import *
clock('stage2_exposed_labels_ladder_before');p=read(G/'inputs/kp_context_0.json');t=read(G/'answers/kp_context_0.json');sup={k:t['key'][k] for k in ['D','read']};write(D/'LABELS_DIAG_FREEZE.json',dict(input=pin(G/'inputs/kp_context_0.json'),source=pin(D/'source916.py'),solver=pin(D/'solver916.cpp'),levels=LEVELS[:-1],cap=600,scope='exposed stage2 construction diagnostic, not the fresh pilot',frozen_before_solves=True));work=[];outs=[]
for level in LEVELS[:-1]:
 crib=crib_matrix(p,t['source']['pt'],t['source']['masks'][level]);op=G/'outputs'/('diag_'+level+'.json');z=labels(dict(p,id='diag_'+level),sup,crib,op,600);work.append((level,p,z,t,sup,crib));outs.append(pin(op));clock('stage2_labels_diagnosis_case_complete',level=level,status=z['status'],seconds=z['seconds'],max_prefix=z['max_prefix'])
write(D/'LABELS_DIAG_SEAL.json',dict(outputs=outs,before_grades=True));rows=[]
for level,p,z,t,sup,crib in work:
 r=grade(p,z,t,sup,crib);r.update(level=level,regime='KP_LABELS',supplied_characters=t['source']['counts'][level]);rows.append(r)
write(D/'LABELS_DIAG.json',dict(rows=rows,scope='exposed-source development controls; zero fresh-pilot or recovery-gate credit'));clock('stage2_labels_diagnosis_complete',complete=sum(r['legal_witness'] for r in rows))
