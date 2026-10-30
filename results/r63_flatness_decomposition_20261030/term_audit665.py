import json,math
from engine665 import D,G,clock,lines,dump
clock('term_audit_before');sel=json.load(open(D/'VALIDATION_SELECTION.json'));ids={x['trial'] for x in sel['physical']};seen=[];err=0
for r in lines(G/'contributions.jsonl'):
 if r['trial'] not in ids:continue
 h=r['counts'];n=[sum(x) for x in h];N=sum(n);y=[[83*v-n[i] for v in row] for i,row in enumerate(h)];z=[sum(row[a] for row in y) for a in range(83)];den=83*N
 label=[v*v/den for v in z];self_=[sum(v*v for v in row)/den for row in y];cross=[[0 if i==j else 2*sum(y[i][a]*y[j][a] for a in range(83))/den for j in range(9)] for i in range(9)];alloc=[sum(row[a]*z[a] for a in range(83))/den for row in y]
 for a,b in [(label,r['label']),(self_,r['self']),(alloc,r['alloc'])]+list(zip(cross,r['cross'])):
  for x,v in zip(a,b):err=max(err,abs(x-v));assert math.isclose(x,v,abs_tol=1e-9)
 seen.append([r['trial'],r['arm']])
assert len(seen)==32;dump(D/'TERM_AUDIT.json',{'method':'integer-centered 83*n_ia - n_i; denominator 83*N; independent direct loops','packets':seen,'max_absolute_error':err,'terms':'83 labels, nine self, 36 signed cross, nine symmetric allocations'});clock('term_audit_checkpoint')
