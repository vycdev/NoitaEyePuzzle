"""Supplementary exact inverse controls activate triple boundaries and four-cell tails."""
from ck1144_solver import *
def run():
 clock('stage6_supplement_before');rows=[];total=0;active=[]
 for host in HOSTS:
  for vv in VARIANTS:
   v=vv['id']
   for i in range(8):
    n=5+i%2*2;P=1+(i//2)%2;d=descriptor(host,n,2,P);lengths=[1]*6 if i>=6 else [5,1] if i<4 else [4,2];rng=random.Random(1144060000+i);flat=[rng.randrange(2) for _ in range(6)];pt=[];at=0
    for l in lengths:pt.append(flat[at:at+l]);at+=l
    key=key_draw(host,1144060000+i,n,P);ct=literal(d,v,key,pt) if i%2==0 else [[rng.randrange(n) for _ in range(l)] for l in lengths];expected=[];tested=0
    for kk in keyspace(d):
     found=False
     for word in itertools.product(range(2),repeat=6):
      pp=[];at=0
      for l in lengths:pp.append(word[at:at+l]);at+=l
      cy=literal(d,v,kk,pp);assert cy==encode(d,v,kk,pp);tested+=1
      if cy==ct:found=True
     if found:expected.append(kk)
    o=solve(d,v,ct,10);assert o['complete'] and (o['status']=='SAT')==bool(expected),(host,v,i,o,len(expected))
    if o['status']=='SAT':assert literal(d,v,o['key'],o['plaintext'])==ct and tuple(o['key']) in expected
    if host==HOSTS[1] or v in CT_OR_PUBLIC:assert o.get('key_count',0)==len(expected),(host,v,i,'KEYCOUNT')
    if i>=6 and v=='TRIPLE_FINAL':
     sample=literal(d,v,key,pt);reset=literal(d,'RESET',key,pt);active.append(dict(host=host,case=i,carried_rule_differs_from_reset=sample!=reset,expected_alias=host==HOSTS[0]));assert (sample==reset)==(host==HOSTS[0])
    rows.append(dict(host=host,variant=v,case=i,n=n,A=2,P=P,lengths=lengths,key_source_tuples=tested,expected_keys=len(expected),status=o['status'],all_returned_keys_literal_verified=o['status']=='SAT',complete=True));total+=tested
 write(R/'SOLVER_CONTROLS1144.json',dict(status='PASS',reduced_packets=len(rows),all_key_source_tuples=total,rows=rows,active_triple_cases=active,scope='Additional8packetsperpairactivatefour-source-cellprimersandtheboundaryafterathree-bodygroup; completeforwardkey/sourceenumerationiscomparedwiththeactualinverseconsumerincludingall24plaintext-primerCPcalls. These supplementtheoriginal256Z3/treechecks; models/gates/Eyeoutputsarenotchanged.'))
 clock('stage6_supplement_complete',packets=len(rows),tuples=total)
if __name__=='__main__':run()
