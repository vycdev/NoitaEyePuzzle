"""Final documentation and delivery checks; no puzzle search is launched."""
from ct1085_common import *
def main():
 clock('stage5_final_before')
 from ct1085_stage0 import fold
 from ct1085_closeout import manifest
 folded=fold();checks=[]
 for cmd in [[PY,'-B','scripts/build_research_map.py'],['node','tests/test_research_map.cjs']]:
  r=subprocess.run(cmd,cwd=ROOT,text=True,capture_output=True);assert r.returncode==0,r.stdout+r.stderr;checks.append(dict(command=cmd,returncode=r.returncode,output=r.stdout+r.stderr))
 for p in(ROOT/'scripts').glob('ct1085_*.py'):ast.parse(p.read_text())
 T=[[1,2,3,0],[2,3,1,1]];trace=[]
 for q in [0,1]:
  row=[]
  for _ in range(8):q=T[0][q];row.append(q)
  trace.append(row)
 assert pattern(trace[0])==pattern(trace[1]);h={x:(x+1)%4 for x in range(4)};assert h[T[1][1]]!=T[1][h[1]]
 write(R/'PATH_COUNTEREXAMPLE1085.json',dict(status='PASS',transitions=T,source=[0]*8,entering_states=[0,1],output=trace,relabelling=h,untraversed_edge_disagrees=True,scope='An isomorphic copied path need not be an automorphism of the full induced labelled graph, even when it visits every visible state.'))
 manifest()
 p=R/'VALIDATION1085.json';z=read(p);z['final_checks']=checks;z['final_pending_fold_count']=len(folded);z['final_bulk_manifest_after_helpers_returned']=True;z['editorial_note']='Final prose spacing and explicit source-prior/partial-automorphism qualifications added; every frozen scientific model, solver, source, input, output and grade is unchanged.';z['final_awake_minutes']=(dt.datetime.now(dt.timezone.utc)-START).total_seconds()/60;write(p,z)
 clock('stage5_final_complete')
 checkpoint('finalize readable report and ledger with fresh map tests and manifest',extra=['.gitignore','README.md','notes/COPYTRANSPORT_20261105.md','notes/IDEAS.md','data/research-map.json','research-map.html',*[x['path']for x in folded]])
 assert subprocess.check_output(['git','status','--porcelain'],text=True)==''
 print('FINAL_DELIVERED',subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),flush=True)
if __name__=='__main__':main()
