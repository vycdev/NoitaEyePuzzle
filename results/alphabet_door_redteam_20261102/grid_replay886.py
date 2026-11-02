"""Report-only deterministic replay of 882 saved screening seeds to gap12.
Saved screen rows contain only gaps1..4; no new bank law or selection is made.
"""
from common886 import *
def run():
 checkpoint('grid_spectrum_before');tic=time.monotonic();old=ROOT/'results/alphabet_guard_doors_20261102';dll=C.CDLL(str(old/'generated/search882.dylib'));dll.search882.argtypes=[C.c_int]*9+[C.c_uint64,C.c_int]+[C.c_void_p]*3
 screens=[]
 for slot in [0,1]:
  p=old/f'generated/kernel_screen{slot}.json';logread(p,'frozen screen spectrum replay');screens.extend(read(p))
 maxima={};replays=[]
 for row in screens:
  mean=row['mean'];inside=2<=mean[1]<=8 and 3<=mean[2]<=15 and 18<=mean[3]<=34
  if not inside or row['not_built']:continue
  A=row['A'];spec=row['spec'];z=(C.c_double*36)();counts=(C.c_longlong*3)();tries=(C.c_longlong*A)()
  dll.search882(A,int(row['arm']=='ALPHA'),int(spec['kind']!='natural'),spec.get('n1',0),spec.get('n2',0),spec.get('n3',0),spec.get('n5',0),spec.get('mode',0),row['n'],row['seed'],12,z,counts,tries)
  assert counts[1]==row['accepted_keys']and counts[2]==row['not_built'];assert list(tries)==row['proposed'];assert max(abs(a-b)for a,b in zip(list(z)[:4],mean))<1e-10
  q=dict(A=A,arm=row['arm'],spec=spec,n=row['n'],seed=row['seed'],mean=list(z)[:12],gap9_mean=z[8],in_box=True);replays.append(q);key=str(A)
  if key not in maxima or q['gap9_mean']>maxima[key]['gap9_mean']:maxima[key]=q
 confirmations={}
 for A in [21,22,23,24,25,26,27,30]:
  p=old/f'KERNEL_CONFIRM_A{A}.json';logread(p,'saved confirmation spectra');qs=[q for q in read(p)if q['not_built']==0 and 2<=q['mean'][1]<=8 and 3<=q['mean'][2]<=15 and 18<=q['mean'][3]<=34]
  confirmations[str(A)]=max((dict(gap9_mean=q['mean'][8],spec=q['spec'],n=q['n'])for q in qs),key=lambda x:x['gap9_mean'],default=None)
 write(D/'GRID_GAP9.json',dict(passed=True,screen_rows=len(screens),in_box_replayed=len(replays),maxima={str(A):maxima.get(str(A))for A in [21,22,23,24,25,26,27,30]},saved_confirmation_maxima=confirmations,scope='Original saved screens have gaps1..4 only. Replayed exactly their saved seed, spec and16-key draw with the read-only original compiled kernel to obtain gap9; first4 means, construction counts and every proposal count matched. This replays the frozen menu, not a fresh search; maxima are finite prior-mean estimates, not family attainability bounds.',original_library_sha256=sha(old/'generated/search882.dylib'),seconds=time.monotonic()-tic));write(G/'grid_gap9_replays.json',replays);checkpoint('grid_spectrum_complete',in_box=len(replays),seconds=time.monotonic()-tic)
if __name__=='__main__':run()
