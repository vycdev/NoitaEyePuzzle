"""Independent physical replay and explicit result routes."""
import json,sys,os,hashlib,random
from core import dense_action,gates,compose_scatter,provenance

def physical(p):
 k=p['key'];A=len(k['read']);pi=p['pi'];tables={};gate=gates(A,p['trial']);kind=p['mechanism']
 for pt,ct in zip(p['pt'],p['S']):
  d=tuple(k['deck']);h=(A,A);decoded=[];reencrypted=[]
  for c in ct:
   hits=[a for a in range(A) if d[k['read'][pi[a]]]==c]
   if len(hits)!=1:return False
   a=hits[0];decoded.append(a);reencrypted.append(d[k['read'][pi[a]]]);phys=pi[a]
   if kind=='TB3' or (kind=='GX' and h[0]*(A+1)+h[1] not in gate):u=k['actions'][phys]
   else:
    tag=(h,phys)
    if tag not in tables:tables[tag]=dense_action(len(d),k['read'],k['F'],k['N'],h,phys,p['trial'])
    u=tables[tag]
   d=compose_scatter(d,u);h=(h[1],phys)
  if decoded!=pt or reencrypted!=ct:return False
 return provenance(list(map(len,p['pt'])),p['events'],p['edits'])==(p['copy_before'],p['copy_tokens'])
def route(expected,checked,errors):
 if errors:return 'DISCREPANCY'
 if checked!=expected:return 'INCOMPLETE'
 return 'PASS'
def selftest():
 assert route(3,3,[])=='PASS' and route(3,2,[])=='INCOMPLETE' and route(3,3,['corrupt'])=='DISCREPANCY'
 for label, checked, errors in [('PASS',3,[]),('INCOMPLETE',2,[]),('DISCREPANCY',3,['corrupt'])]:
  receipt={'status':route(3,checked,errors),'checked':checked,'errors':errors}; assert json.loads(json.dumps(receipt))['status']==label
 print('PASS output status routes and corruption route')
if __name__=='__main__':selftest()
