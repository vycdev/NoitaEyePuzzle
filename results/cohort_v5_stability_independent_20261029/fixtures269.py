#!/usr/bin/env python3
"""Pre-freeze capability, order boundary, and production verifier adversarial tests."""
import copy,datetime,json,random,sys
from pathlib import Path
from engine import *
from pipeline import audit,canonical,write_export,render

def synthetic():
 return [{'metric':dict(REF),'values':{'C6':'40'},'hits':{k:True for k in STRUCT},'closure_status':'EXACT','doubles':0,'language':'en' if i<64 else 'fi','trial':269000000+i} for i in range(128)]
def run():
 checks={};idx=list(range(128));base=synthetic();c=Compiled(base);r=c.score(idx);assert r['v3'] and r['v5'];checks['complete']=True
 for k in STRUCT:
  rows=synthetic()
  for i in range(116):rows[i]['hits'][k]=False
  assert not Compiled(rows).score(idx)['structure_flags'][k]
  rows[115]['hits'][k]=True;assert Compiled(rows).score(idx)['structure_flags'][k]
 checks['six_floor_boundaries']=True
 rows=synthetic()
 for i in range(128):rows[i]['metric']['E8']=F('.227')
 a=Compiled(rows).score(idx);assert a['endpoints']['E8']['contains'] and not a['literal']['E8']
 for r0 in rows:r0['metric']['E8']=F(15,66)
 a=Compiled(rows).score(idx);assert not a['endpoints']['E8']['contains'] and a['literal']['E8'];checks['both_e8_targets']=True
 # Exact inclusive lower and upper rank boundaries, including ties.
 rows=synthetic();t=REF['b']
 for i,row in enumerate(rows):row['metric']['b']=t-1 if i<4 else t+1
 assert Compiled(rows).score(idx)['endpoints']['b']['contains']
 rows[0]['metric']['b']=t+1;assert not Compiled(rows).score(idx)['endpoints']['b']['contains']
 checks['inclusive_rank_boundary_and_ties']=True
 for field in FIELDS:
  rows=synthetic()
  for r0 in rows:r0['metric'][field]=None
  a=Compiled(rows).score(idx);assert not a['endpoints'][field]['contains'] and a['endpoints'][field]['valid']==0
 checks['empty_all_fields']=True
 rows=synthetic()
 for r0 in rows:r0['metric']['ratio']=math.inf
 a=Compiled(rows).score(idx);assert a['endpoints']['ratio']['infinity']==128 and not a['endpoints']['ratio']['contains'];checks['infinity']=True
 rows=synthetic();rows[0]['doubles']=1;assert not Compiled(rows).score(idx)['v3'];checks['double']=True
 rows=synthetic()
 for r0 in rows[:116]:r0['closure_status']='UNKNOWN'
 assert not Compiled(rows).score(idx)['structure_flags']['closures'];checks['unknown_closure']=True
 rows=synthetic();rows[0]['metric']['S2']=0;rows[0]['metric']['E8']=None;assert Compiled(rows).score(idx)['endpoints']['E8']['valid']==127;checks['zero_return']=True
 # Bin counts are explicit; a one-count transfer preserves S2 and E8.
 def set_counts(row,c,o=None):
  o=o or [144,144,288,576];total=sum(c);row['metric']['S2']=F(total);row['metric']['E8']=F(c[0]+c[1],total)
  row['metric']['early']=F(c[0],total);row['metric']['late']=F(c[3],total)
  x=[2.5,6.5,12.5,24.5];y=[math.log((a+.5)/b) for a,b in zip(c,o)];sw=sum(o);xm=math.fsum(w*a for w,a in zip(o,x))/sw;ym=math.fsum(w*a for w,a in zip(o,y))/sw
  row['metric']['slope']=math.fsum(w*(a-xm)*(b-ym) for w,a,b in zip(o,x,y))/math.fsum(w*(a-xm)**2 for w,a in zip(o,x))
  early=F(c[0],o[0])/F(sum(c[1:]),sum(o[1:]));flat=F(c[3],o[3])/F(sum(c[1:3]),sum(o[1:3]));row['metric']['ratio']=early/flat
  row['fixture_counts']=list(c);row['fixture_opportunities']=list(o)
 rng=random.Random(269000000);flips=0
 for j in range(32):
  rows=synthetic();late_only=j>=16
  for i,row in enumerate(rows):
   if late_only:
    c1=4 if i%4==0 else 5;c2=rng.randint(5,20);c4=33 if i<4 else 34;o=[144,144,288,rng.randint(300,900)]
   else:
    c1=4 if i<4 else 5;c2=rng.randint(6,18);c4=rng.randint(20,39);o=[144,144,288,576]
   c3=66-c1-c2-c4;set_counts(row,[c1,c2,c3,c4],o)
  before=Compiled(rows).score(idx);assert before['v3'] and before['v5'],(j,before)
  control=Compiled(copy.deepcopy(rows)).score(idx);assert control==before
  row=rows[j%4];c=row['fixture_counts'][:]
  if late_only:c[2]-=1;c[3]+=1
  else:c[0]+=1;c[1]-=1
  set_counts(row,c,row['fixture_opportunities'])
  after=Compiled(rows).score(idx);assert after['v3'] and not after['v5'];flips+=1
 checks['planted_flips']={'total':flips,'early_bin':16,'late_bin':16,'matched_unchanged_controls':32}
 groups={k:synthetic() for k in COHORTS};root=ROOT/'generated';root.mkdir(exist_ok=True);p=root/'fixture_grid.jsonl'
 for n in (2,64):
  write_export(p,groups,n);validation=audit(p,groups,n);render(validation,root/'fixture_table.md')
  assert 'Component failures' in (root/'fixture_table.md').read_text() and 'Onset-count distribution' in (root/'fixture_table.md').read_text()
 checks['actual_small_and_full_grid']=[2,64]
 # All corruptions get a freshly valid footer; the real comparator/finalizer must reject them.
 lines=p.read_text().splitlines();records=[json.loads(s) for s in lines[:-1]]
 def test(name,modify):
  data=copy.deepcopy(records);modify(data);digest=hashlib.sha256();t=root/('corrupt_'+name+'.jsonl')
  with t.open('w') as f:
   for rec in data:
    line=canonical(rec);f.write(line);digest.update(line.encode())
   f.write(canonical({'footer':{'records':len(data),'sha256':digest.hexdigest(),'replicates_per_cell':64}}))
  try:audit(t,groups,64)
  except (ValueError,KeyError,StopIteration,IndexError,TypeError):return
  raise AssertionError('accepted corruption '+name)
 test('missing',lambda a:a.pop(0));test('duplicate',lambda a:a.__setitem__(1,copy.deepcopy(a[0])))
 test('index',lambda a:a[0]['indices'].__setitem__(0,999));test('endpoint',lambda a:a[0]['result']['endpoints']['b'].__setitem__('low','0'))
 test('flag',lambda a:a[0]['result']['endpoints']['b'].__setitem__('contains',False));test('denominator',lambda a:a[0]['result']['endpoints']['b'].__setitem__('valid',127))
 test('paired_mapping',lambda a:a[64]['indices'].reverse())
 t=root/'truncated.jsonl';t.write_text(p.read_text()[:-100])
 try:audit(t,groups,64)
 except (ValueError,KeyError,StopIteration,IndexError,json.JSONDecodeError):pass
 else:raise AssertionError('truncation accepted')
 # An exporter interrupted by a worker exception cannot produce a valid footer.
 t=root/'worker_error.jsonl'
 def boom(rec):raise RuntimeError('injected worker error')
 try:write_export(t,groups,2,boom)
 except RuntimeError:pass
 else:raise AssertionError('worker failure lost')
 try:audit(t,groups,2)
 except ValueError:pass
 else:raise AssertionError('worker failure accepted')
 checks['rejected_corruptions']=['missing','duplicate','index','endpoint','flag','denominator','paired_mapping','truncation','worker_error']
 (ROOT/'CAPABILITY.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'checks':checks},indent=2)+'\n');print(json.dumps(checks),flush=True)
if __name__=='__main__':run()
