#!/usr/bin/env python3
import csv, hashlib, json, pathlib, subprocess, sys, time
R=pathlib.Path(__file__).resolve().parent
ARMS=['K0','LF4-core1','LF4-core2','TC8','AS2','AS3']
def sha(b): return hashlib.sha256(b).hexdigest()
def run(out):
 out=pathlib.Path(out);out.mkdir(parents=True,exist_ok=False)
 binary=R/'generated/tmp/census'
 rows=[]; times={}
 for n in (6,7):
  for a in (2,3):
   pair=[]
   for engine in (0,1):
    t=time.monotonic(); raw=subprocess.check_output([str(binary),str(n),str(a),str(engine)],text=True); times[f'{n}/{a}/{engine}']=round(time.monotonic()-t,6)
    pair.append(raw)
   if pair[0]!=pair[1]: raise RuntimeError('FAILED_CONTROL engine mismatch')
   for row in csv.reader(pair[0].splitlines()):
    v=list(map(int,row)); assert len(v)==25 and v[0:2]==[n,a]
    assert sum(v[6:12])==v[5] and sum(v[16:22])==v[15] and v[5]==v[4]*a**8
    assert v[13]<=2*v[5] and v[14]<=8*v[5] and v[13]<=v[14] and v[12]<=4*v[5]
    assert v[23]<=v[13] and v[24]<=v[14]
    rows.append(v)
 assert len(rows)==24 and len({tuple(x[:3]) for x in rows})==24
 b=('\n'.join(','.join(map(str,r)) for r in rows)+'\n').encode();(out/'COUNTS.csv').write_bytes(b)
 derived=[]
 for x in rows:
  d=x[5];aligned=x[15]
  derived.append({'N':x[0],'A':x[1],'arm':ARMS[x[2]],'candidates':x[3],'retained':x[4],'draws':d,'support_pmf':[v/d for v in x[6:12]],'support_mean':sum(i*x[6+i] for i in range(6))/d,'rho2':x[12]/(4*d),'pooled_early_ratio':x[13]/x[14] if x[14] else None,'aligned':aligned,'aligned_support_pmf':[v/aligned for v in x[16:22]] if aligned else None,'aligned_rho2':x[22]/(4*aligned) if aligned else None,'aligned_early_ratio':x[23]/x[24] if x[24] else None})
 (out/'DERIVED.json').write_text(json.dumps(derived,sort_keys=True,indent=2)+'\n')
 (out/'TIMES.json').write_text(json.dumps(times,sort_keys=True,indent=2)+'\n')
 print(json.dumps(times,sort_keys=True))
if __name__=='__main__':run(sys.argv[1])
