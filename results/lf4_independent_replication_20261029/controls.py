import json,os,random,importlib.util,hashlib,time,datetime
from pathlib import Path
from detector_audit import fast,test as detect_test
from counts import test as count_test,check
from instrument import test as machine_test
from floors import evaluate,scalars,LIMIT
from pipeline import create,report,seal,canon
from pilot import select
O=Path(__file__).resolve().parent;G=O/'generated'
def clock(stage):
 now=datetime.datetime.now(datetime.timezone.utc);used=(now-datetime.datetime.fromisoformat('2026-10-29T20:57:50+00:00')).total_seconds()
 with (O/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':stage,'utc':now.isoformat(),'charged_seconds':used})+'\n')
 if used>=9600:raise RuntimeError('delivery reserve reached')

def carrier(t):
 r=random.Random(t)
 a=[]
 for i in range(70):
  v=r.randrange(83)
  while a and a[-1]==v:v=r.randrange(83)
  a.append(v)
 b=a[:24]
 for i in range(24,70):
  match=25<=i<=34
  if match:v=a[i]
  else:
   v=(a[i]+17)%83
   while v==b[-1] or v==a[i] or (i+1<70 and v==a[i+1]):v=(v+1)%83
  if v==b[-1]:raise AssertionError('construction')
  b.append(v)
 others=[]
 for j in range(7):
  seq=[]
  for i in range(70):
   v=r.randrange(83)
   while (i==0 and v in [a[0],b[0]]+[x[0] for x in others]) or (seq and v==seq[-1]):v=r.randrange(83)
   seq.append(v)
  others.append(seq)
 base=[a,b,*others]; shift=[x[:] for x in base]
 # first early matching event and first available late nonmatching event
 d=24; early=next(k for k in range(1,9) if a[d+k]==b[d+k]);late=next(k for k in range(9,33) if a[d+k]!=b[d+k])
 pos=d+early; v=(a[pos]+17)%83
 while v in (shift[1][pos-1],shift[1][pos+1],a[pos]):v=(v+1)%83
 shift[1][pos]=v;shift[1][d+late]=a[d+late]
 assert all(x!=y for s in shift for x,y in zip(s,s[1:]))
 x=check(base)['E8'];y=check(shift)['E8'];assert x==[8,10] and y==[7,10]
 return {'trial':t,'language':'en' if t%9<3 else 'fi','arms':{'K0':{'S':base},'LF4':{'S':shift}}}

def main():
 clock('start_instrument_completion'); started=time.monotonic()
 machine=machine_test();counts=count_test();det=detect_test()
 # Independent canonical floor oracle, pin verified before import.
 p=Path('/Users/vycdev/code/NoitaEyePuzzle/results/canonical_saved_card_census_20261029/counters.py');pins=json.loads((O/'INPUTS.json').read_text())['paths'];pin=next(x for x in pins if x['path']==str(p));assert hashlib.sha256(p.read_bytes()).hexdigest()==pin['sha256']
 spec=importlib.util.spec_from_file_location('reference_counts',p);ref=importlib.util.module_from_spec(spec);spec.loader.exec_module(ref)
 pilot=[json.loads(s) for s in (G/'pilot.jsonl').read_text().splitlines()];ss=[r['arms'][a]['S'] for r in pilot for a in ('LF4','K0','TB3')];hs=fast(ss)
 for S,H in zip(ss,hs):
  a=evaluate(S,H);b=ref.structure_count(S,H)
  assert all(a[k]==b[k] for k in list(LIMIT)+['triangle_failures','hits','joint'])
  x=scalars(S);y=ref.scalar_count(S,H)
  assert abs(x['b']-y['b'])<1e-9 and abs(x['C6']-y['C6'])<1e-9 and x['doubles']==y['doubles']
 # Full exporter, nulls and actual report validation, first 8 pilot groups.
 pilot_path=G/'pilot_closed.jsonl';
 if not pilot_path.exists():create(pilot,pilot_path,True)
 expected=[(g['trial'],arm,ctrl) for g in pilot for arm in ('LF4','K0','TB3') for ctrl in (False,True)]
 full=report(pilot_path,expected); assert full['signs']['decreases']==7
 # Corrupt through disk; final report, not a dummy validator, must reject.
 rows=pilot_path.read_text().splitlines();pbad=G/'tmp'/'bad_export.jsonl';r=json.loads(rows[0]);r['row']['metrics']['returns']['S2']+=1;r=seal(r['row']);bad=[json.dumps(r),*rows[1:]]
 failures=[]
 for label,lines in [('valid_hash_semantic',bad),('missing',rows[:-1]),('duplicate',rows+[rows[0]])]:
  pbad.write_text('\n'.join(lines)+'\n')
  try:report(pbad,expected)
  except ValueError:failures.append(label)
  else:raise AssertionError(label+' escaped')
 # Deterministic predeclared count-shift carriers, through disk and final report.
 carriers=[carrier(t) for t in select(305000100,64)];pp=G/'plant_closed.jsonl';
 if not pp.exists():create(carriers,pp,False)
 expect=[(g['trial'],arm,False) for g in carriers for arm in ('LF4','K0')];plant=report(pp,expect);assert plant['signs']['decreases']==64 and plant['signs']['p']<.01
 z={'machine':machine,'count_controls':counts,'detector_audit':det,'floor_oracle_packets':len(ss),'export_and_null_records':len(expected),'report_rejects':failures,'planted_shift':plant['signs'],'runtime_seconds':time.monotonic()-started}
 (O/'CONTROLS.json').write_text(json.dumps(z,indent=2)+'\n');clock('instrument_controls_pass');print(json.dumps(z,indent=2),flush=True)
if __name__=='__main__':main()
