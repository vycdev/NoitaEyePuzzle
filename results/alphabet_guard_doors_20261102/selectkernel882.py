from searchstage882 import *
def run():
 checkpoint('kernel_selection_before');grid=read(D/'KERNEL_GRID.json');arms={};allbest={}
 for arm,alphas in [('ALPHA',list(range(21,27))),('GUARD',[27,30])]:
  machine=[22,23]if arm=='ALPHA'else[27,30];gridsize=math.prod(len(grid[arm][str(A)])for A in machine);byA={}
  for A in alphas:
   candidates=read(D/('KERNEL_CONFIRM_A'+str(A)+'.json'));menuprice=math.log2(gridsize)if A in machine else math.log2(len(grid[arm][str(A)]))
   for q in candidates:q['grid_bits']=menuprice;q['price_bits']=None if q['action_bits']is None else q['action_bits']+menuprice;q['in_box']=loss(q['mean'])<1e-20;q['eligible']=q['in_box']and q['price_bits']is not None and q['price_bits']<=64 and q['not_built']==0
   good=[q for q in candidates if q['eligible']];q=min(good,key=lambda q:(q['price_bits'],digest(q['spec'])))if good else min(candidates,key=lambda q:(q['loss'],q['price_bits']if q['price_bits']is not None else 1e9));allbest[str(A)]=q
   if A in machine:byA[str(A)]=q
  survives=all(q['eligible']for q in byA.values());arms[arm]=dict(status='SURVIVES'if survives else'NO_KERNEL',by_A=byA,grid_size=gridsize,scope='One alphabet-indexed key law, independently selected specs charged product of both language menus. Exact raw-bank finite-reset kernel; W has no guards and equals output; K physical guarded output is tested subsequently, not inferred from raw-bank mass.')
 write(D/'KERNEL_BEST.json',allbest);write(D/'KERNEL_SELECTION.json',dict(arms=arms,selected_before_text=True,rule='Both language alphabets require a fresh128-key prior mean in box and price<=64, no NOT_BUILT. Lowest price then canonical spec digest; else closest mean by squared distance. Grid-product price pays both selected alphabet-indexed descriptions.'))
 checkpoint('kernel_selection_complete',statuses={a:q['status']for a,q in arms.items()})
if __name__=='__main__':run()
