"""Two full-size naming-hidden fault premises per original puzzle design."""
from m103_1187_models import *
from m103_1187_independent import output
from concurrent.futures import ThreadPoolExecutor

def one(job):
 name,kind=job;a=read(G/f'answers/dev_{name}.json');ct=[r[:] for r in a['ciphertext']];crib=[[None]*n for n in L];x=output(name,0,0);y=output(name,0,1);assert x!=y
 if kind==0:
  ct[0][0]=0;ct[1][0]=1;crib[0][0]=crib[1][0]=0;proof='Differentglyphs0/1atindependentbodyreset0haveknownsameletter0andidentitychart;bothinverseimagesmustbeonephysicalcoordinate,contradictinginjectivity.'
 else:
  ct[0][0]=ct[0][28]=0;crib[0][0]=0;crib[0][28]=1;proof='Oneglyph0atbody0resetclocks0and28hasknownletters0and1;independentliteralemissionprovestheirtwophysicalcoordinatesdistinct,contradictingoneinverseimage.'
 tag=f'fullfault_{name}_{kind}';premise=dict(name=name,kind=kind,proof=proof,coordinate_a0=x,coordinate_a1=y,full_cells=sum(map(len,ct)),key_hidden=True,before_engine_call=True);pp=G/f'inputs/{tag}_premise.json';write(pp,premise);ip=G/f'inputs/{tag}.json';op=G/f'outputs/{tag}.json';write(ip,dict(name=name,ct=ct,crib=crib,seconds=60,tag=tag));cr=child('scripts/m103_1187_engine.py',[ip,op],68,tag);r=read(op) if op.exists() else dict(status='CAPPED');assert r['status']=='UNSAT',(name,kind,r);return premise|dict(status='UNSAT',seconds=r['seconds'],premise=pin(pp),input=pin(ip),output=pin(op))

def main():
 clock('stage2_full_fault_controls_before');names=[r['name'] for r in read(R/'A2C1187.json') if r['verdict']=='PASS']
 with ThreadPoolExecutor(max_workers=2) as pool:rows=list(pool.map(one,[(n,k) for n in names for k in range(2)]))
 write(R/'FULL_FAULTS1187.json',dict(status='PASS',models=len(names),faults=len(rows),rows=rows,independent_scalar_premises=True));clock('stage2_full_fault_controls_complete');checkpoint('stage2 two independently proved full-size naming-hidden faults per tested decoder')
if __name__=='__main__':main()
