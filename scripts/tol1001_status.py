"""Declare unmeasured tolerance cells after the frozen power pilot."""
from tol1001_common import *
def main():
 p=read(R/'PILOT1001.json');assert not p['passed'];rows=[]
 for A,model,shape,e,style in itertools.product([27,30],['M61_A4','M61_A1'],[188,211,225],[1,2,4,8],['uniform','edition']):rows.append(dict(A=A,model=model,shape=shape,e=e,error_style=style,label='NOT_RUN_POWER_PILOT',calls=0,L_star=None))
 write(R/'LADDER1001.json',dict(label='TOL_POWERLESS',cells=rows,L_star=[dict(A=A,model=model,e=e,shortest_TOL_OK=None,status='NOT_ESTABLISHED; frozen pilot stops ladder, not a tested wall')for A,model,e in itertools.product([27,30],['M61_A4','M61_A1'],[1,2,4,8])],reason='Both A4/A27 e2 plants fail exact recovery, and negative call caps prevent separation. No tolerance ladder, tolerant owner gate or tolerant Eye authorization. Continue exact deterministic-variant fallback.'))
 clock('stage2_checkpoint',label='TOL_POWERLESS',ladder_calls=0)
if __name__=='__main__':main()
