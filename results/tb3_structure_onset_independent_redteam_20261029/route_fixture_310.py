import copy,json,hashlib,time
from pathlib import Path
from fractions import Fraction
from production_310 import D,FIELDS,encode,validate,analysis,report
from rebuild_310 import onset

def make_rows():
 rows=[]
 for idx in range(256):
  language='en' if idx<128 else 'fi'; n=900; b=Fraction(83*n*n-n*n,n); c6=Fraction(166*36*10000-2*36*10000,n)
  active=(idx%128)<(5 if language=='en' else 6);lags=[0]*32;lags[10]=33 if active else 70
  g=dict(passages=0,extras=0,max_offsets=0,closures=0,closure_status='EXACT',closure_certificates=[],noncommuting=0,triangle_agreements=0,triangle_failures=0,triangle_certificate=None)
  rows.append(dict(trial=310000000+idx,source_trial=311000000+idx,key_trial=312000000+idx,language=language,book=idx%9,source_hash=str(idx),key_hash=str(idx),cipher_hash=str(idx),nchar=1027,b=str(b),C6=str(c6),S2=lags[10],early=0,lags=lags,opportunities=[100]*32,n=n,counts=[{'0':100} for _ in range(9)],onset=active,E8_only=True,sensitivity_15_66=active,hits={f:False for f in FIELDS[:6]},graph=g,passages=[]))
 return rows

def check_file(p,expected):
 rows=[json.loads(x) for x in p.read_text().splitlines()];validate(rows,{(r['trial'],r['source_trial'],r['key_trial']) for r in expected})
 # Independent fixture factory defines expected semantic values; digest alone is not trusted.
 assert rows==expected
 a=analysis(rows); text=report(a);assert len(a['tests'])==9 and 'Onset hit/miss' in text
 # Historical row-schema adapter, retaining each requested field.
 for r in rows:
  z={k:r[k] for k in ('C6','E8_only','S2','b','book','early','key_trial','language','onset','source_trial','trial')}
  z.update(closure_status=r['graph']['closure_status'],triangle_failures=r['graph']['triangle_failures'],hits=r['hits'])
  assert len(z)==14
 return encode(a),text

def main():
 start=time.monotonic();rows=make_rows();base=D/'route_fixture';base.mkdir(exist_ok=True);p=base/'rows.jsonl';p.write_bytes(b''.join(encode(x) for x in rows));a,text=check_file(p,make_rows());
 p2=base/'clean.jsonl';p2.write_bytes(b''.join(encode(x) for x in make_rows()));a2,text2=check_file(p2,make_rows());assert p.read_bytes()==p2.read_bytes() and (a,text)==(a2,text2)
 def fault(name,fn):
  r=copy.deepcopy(rows);fn(r);p.write_bytes(b''.join(encode(x) for x in r))
  try:check_file(p,make_rows())
  except (AssertionError,ValueError,KeyError,json.JSONDecodeError,ZeroDivisionError):return name
  raise AssertionError('fault accepted: '+name)
 faults=[]
 faults.append(fault('omission',lambda r:r.pop()))
 faults.append(fault('duplicate',lambda r:r.__setitem__(0,copy.deepcopy(r[1]))))
 faults.append(fault('wrong_language',lambda r:r[0].__setitem__('language','fi')))
 faults.append(fault('wrong_onset',lambda r:r[0].__setitem__('onset',False)))
 faults.append(fault('denominator',lambda r:r[0].__setitem__('n',901)))
 faults.append(fault('floor',lambda r:r[0]['hits'].__setitem__('passages',True)))
 faults.append(fault('status',lambda r:r[0]['graph'].__setitem__('closure_status','AT_LEAST')))
 faults.append(fault('semantic_resealed',lambda r:r[0].__setitem__('book',999)))
 p.write_bytes(b''.join(encode(x) for x in rows)[:-10])
 try:check_file(p,make_rows())
 except (AssertionError,ValueError,KeyError,json.JSONDecodeError):faults.append('truncation')
 else:raise AssertionError('truncation accepted')
 (D/'route_fixture_receipt.json').write_text(json.dumps({'status':'PASS','rows':256,'faults_rejected':faults,'clean_regeneration':'PASS','seconds':time.monotonic()-start},indent=2)+'\n')
 print('route fixture pass',faults,flush=True)
if __name__=='__main__':main()
