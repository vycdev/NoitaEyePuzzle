"""Match the frozen selector's native implementation and check finalizer statuses."""
from op1099_leaf import *
def main():
 clock('stage1_selector_check_before')
 subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/fs1076_score.cpp'),'-o',str(G/'score')],check=True)
 rng=random.Random(1099120000);texts=[[[rng.randrange(27)for _ in range(n)]for n in L]for _ in range(4)]
 inp='9 '+' '.join(map(str,L))+'\n'+''.join(''.join(chr(97+a)for a in sum(t,[]))+' '+''.join(chr(97+r[0])for r in t)+'\n'for t in texts)
 vals=list(map(float,subprocess.check_output([str(G/'score'),str(G/'selector27.bin'),'27','5'],input=inp,text=True).split()))
 errors=[abs(v-score(t))for v,t in zip(vals,texts)];assert max(errors)<1e-9
 # The status-only changes test selection authorization, not numerical puzzle recovery.
 positive=read(G/'outputs/call_control_full0.json');assert finalize(positive)['status']=='SELECTED'
 for st in ['UNRESOLVED_TIME','UNRESOLVED_STORAGE']:
  q=copy.deepcopy(positive);q['status']=st;f=finalize(q);assert f['status']=='UNRESOLVED'and f['selected']is None and f['observed_top']is not None
 empty=copy.deepcopy(positive);empty['witnesses']=[];assert finalize(empty)['status']=='EMPTY'
 write(R/'SELECTOR_CONTROL1099.json',dict(status='PASS',native_comparisons=len(vals),maximum_error=max(errors),capped_census_never_selected=True,positive_and_empty_finalizer=True,source=pin(Path(__file__))))
 clock('stage1_selector_check_complete')
if __name__=='__main__':main()
