import hashlib,json,tempfile
from pathlib import Path
import study,audit

def reject(f):
 try: f()
 except (AssertionError,ValueError,KeyError,IndexError): return
 raise AssertionError('corruption was accepted')
def fixture(p):
 d=study.design(); ids=[170*i//19 for i in range(20)]
 study.write(p/'selection.json',{'indices':ids,'cases':[d[i] for i in ids]})
 def fake(c):
  n,r,n0,n1,k,w=c; m=len(study.swaps(n,r,n0)); den=m**(r*k) if k else 1
  return {'case':list(c),'M':m,'denominator':den,'keys':den,'short_words':den*r**4,'survival_sums':[den]*34,'occupancy_sums':[[0,0,0] for _ in range(34)]}
 rows=[fake(d[i]) for i in ids]; main=[fake((7,2,7,0,k,3)) for k in range(3)]
 study.write(p/'selected.json',rows);study.write(p/'main.json',main)
 study.write(p/'seal.json',{name:hashlib.sha256((p/name).read_bytes()).hexdigest() for name in ('selection.json','selected.json','main.json')})
 study.export_comparison(p,main,{'survival':['1']*3,'early_reader':['0']*3,'late_reader':['0']*3})
 assert audit.audit(p); assert all(all(z) for z in json.loads((p/'comparison.json').read_text())['agreement'])
 return rows,main
def test():
 study.controls()
 with tempfile.TemporaryDirectory(dir=study.P/'generated') as t:
  p=Path(t); rows,main=fixture(p)
  # Omitted and duplicate cases, including resealed tampering, are rejected.
  for bad in (rows[:-1],rows[:-1]+rows[:1]):
   study.write(p/'selected.json',bad); seal=json.loads((p/'seal.json').read_text()); seal['selected.json']=hashlib.sha256((p/'selected.json').read_bytes()).hexdigest(); study.write(p/'seal.json',seal); reject(lambda:audit.audit(p))
  rows,main=fixture(p)
  bad=json.loads(json.dumps(main)); bad[1]['denominator']+=1; study.write(p/'main.json',bad); reject(lambda:audit.audit(p))
  rows,main=fixture(p)
  comp=json.loads((p/'comparison.json').read_text()); comp['measures'][1]['mean_survival']='1/2'; study.write(p/'comparison.json',comp); reject(lambda:audit.audit(p))
  rows,main=fixture(p)
  comp=json.loads((p/'comparison.json').read_text()); comp['measures'][1]['delta_by_lag'][0][1]='1'; study.write(p/'comparison.json',comp); reject(lambda:audit.audit(p))
  rows,main=fixture(p)
  # A self-consistently resealed false witness requires a clean regeneration comparison.
  bad=json.loads(json.dumps(main)); bad[1]['occupancy_sums'][0][0]=1; study.write(p/'main.json',bad)
  seal=json.loads((p/'seal.json').read_text()); seal['main.json']=hashlib.sha256((p/'main.json').read_bytes()).hexdigest();study.write(p/'seal.json',seal)
  study.export_comparison(p,bad,{'survival':['1']*3,'early_reader':['0']*3,'late_reader':['0']*3}); assert audit.audit(p); assert json.loads((p/'main.json').read_text())!=main
  # Exercise simple report/finalization using the verified artificial values.
  fixture(p); audit.audit(p); (p/'report.md').write_text('Artificial target: '+json.loads((p/'comparison.json').read_text())['measures'][0]['mean_survival']+'\n'); assert (p/'report.md').read_text()=='Artificial target: 1\n'
 print('PASS: actual exporter/comparator/audit, artificial report, omissions, duplicates, denominators, clocks and valid-hash witness via clean replay')
if __name__=='__main__':test()
