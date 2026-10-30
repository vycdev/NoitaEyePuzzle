"""Measure final per-arm caps on supplied-key controls before the second full rehearsal."""
from experiment import *
from prepare_budget import CAPS

def measure():
 clock('budget supplied-key checks before');base,k,nb,nk=make(8,3,8,332001000);rows=[]
 for mode in MODES:
  for level in LEVELS:
   for kind,bb,kk in [('plant',base,k),('null',nb,nk)]:
    p=packet(bb,kk,mode,level,base);phys=validate({**p,'equalities':[],'known':[]},{'key':kk,'words':bb['words']});cap=case_limit(CAPS,level,kind)
    o=solve(p,cap,256,{'key':kk,'words':bb['words']});rows.append({'mode':mode,'level':level,'kind':kind,'cap_s':cap,'status':o['status'],'classes_found':o['classes_found'],'count_exact':o['count_exact'],'whole_s':o['whole_s'],'uncribbed_physical':phys})
 dump(H/'BUDGET_SUPPLIED.json',{'rows':rows,'complete':True,'before_budget_route_rehearsal':True});clock('budget supplied-key checkpoint');return rows

if __name__=='__main__':print(json.dumps(measure()))
