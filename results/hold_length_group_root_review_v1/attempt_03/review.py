import importlib.util,json,hashlib,time
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from independent import build_tables,group_cost,old_dp,outer_dp,exact_partition

ROOTSRC=Path('scripts/hold_length_group_bound.py')
ROOTCTRL=Path('results/hold_length_group_controls_v1/result.json')
OWN=Path('results/hold_length_group_root_review_v1/attempt_02/synthetic_result.json')
EXPECTED='3e8fc4e0eb6ada9699f8dfbea0670f39257cde3a948acb77fc4f47f903684b29'

def load_mod():
 spec=importlib.util.spec_from_file_location('root_length_group',ROOTSRC);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m

def test_case(label,times,k,rootmod,expected=None):
 n=len(times);rt,heavy,U=build_tables(times,k);g=old_dp(rt,heavy,U,n);ng,steps=outer_dp(rt,heavy,U,n);ex=exact_partition(times)
 if not g<=ng<=ex:raise AssertionError(('independent bound bad',label,g,ng,ex))
 ind,groups,meta=rootmod.tables(times,k)
 width=1<<len(heavy); cells=0
 for L in range(1,n+1):
  for mask in range(width):
   if ind[L][mask]!=rt[L]['F'][mask]:raise AssertionError(('individual table mismatch',label,L,mask,ind[L][mask],rt[L]['F'][mask]))
   cells+=1
  for copies in range(1,n//L+1):
   for mask in range(width):
    our=group_cost(rt[L],L,copies,mask,len(heavy))
    exp=None if our is None else our[0]
    got=groups[L][copies][mask]
    if got!=exp:raise AssertionError(('group cell mismatch',label,L,copies,mask,got,exp))
    cells+=1
 rootbound,trace=rootmod.length_partition(groups,len(heavy))
 if rootbound!=ng:raise AssertionError(('outer bound mismatch',label,rootbound,ng))
 # Trace must cover labels and designated bits exactly once; each length at most once.
 lens=[x[0] for x in trace]
 if len(lens)!=len(set(lens)):raise AssertionError(('length repeated in trace',label,trace))
 if sum(L*r for L,r,mask,cost in trace)!=n:raise AssertionError(('trace position count',label,trace))
 m=0;sumcost=0
 for L,r,sub,cost in trace:
  if m&sub:raise AssertionError(('designated repeated',label,trace))
  m|=sub;sumcost+=cost
  if groups[L][r][sub]!=cost:raise AssertionError(('trace cost wrong',label,trace))
 if m!=(1<<len(heavy))-1 or sumcost!=rootbound:raise AssertionError(('trace reconstruction wrong',label,trace))
 if expected is not None and (g,ng,ex)!=(expected['individual'],expected['grouped'],expected['exact']):
  raise AssertionError(('control result mismatch',label,(g,ng,ex),expected))
 return {'label':label,'individual':g,'grouped':ng,'exact':ex,'table_cells':cells,'trace':trace}

def main():
 t=time.monotonic()
 if hashlib.sha256(ROOTSRC.read_bytes()).hexdigest()!=EXPECTED:raise ValueError('root source hash mismatch')
 rootmod=load_mod();own=json.loads(OWN.read_text(encoding='utf-8-sig')); root=json.loads(ROOTCTRL.read_text(encoding='utf-8-sig'))
 checks=[]
 for row in own['random_cases']:
  times={int(x):set(v) for x,v in row['times'].items()};checks.append(test_case('independent-'+str(row['case']),times,2,rootmod))
 rootchecks=[]
 for row in root['cases']:
  times={int(x):set(v) for x,v in row['times'].items()};expected={'individual':row['individual'],'grouped':row['grouped'],'exact':row['exact']}
  rootchecks.append(test_case('root-'+str(row['case']),times,2,rootmod,expected))
 w=root['strict_global_witness'];times={int(x):set(v) for x,v in w['times'].items()};strict=test_case('root-witness',times,2,rootmod,{'individual':w['individual'],'grouped':w['grouped'],'exact':w['exact']})
 return {'status':'PASS','root_source_sha256':hashlib.sha256(ROOTSRC.read_bytes()).hexdigest(),'root_control_sha256':hashlib.sha256(ROOTCTRL.read_bytes()).hexdigest(),'independent_result_sha256':hashlib.sha256(OWN.read_bytes()).hexdigest(),'independent_cases':checks,'root_cases':rootchecks,'strict_witness':strict,'trace_checks':'All root traces reconstruct total n positions and each designated label once; every cycle length appears at most once, as required by snapshot DP.','elapsed_seconds':time.monotonic()-t}
if __name__=='__main__':
 from pathlib import Path
 start=time.monotonic();r=main();(Path(__file__).resolve().parent/'review.json').write_text(json.dumps(r,indent=2)+'\n',encoding='utf-8');print(json.dumps({'status':r['status'],'independent_cases':len(r['independent_cases']),'root_cases':len(r['root_cases']),'strict':r['strict_witness'],'elapsed':r['elapsed_seconds']}))


