"""Explicit post-seal export validation; never changes sealed scientific files."""
import json,sys
from pathlib import Path
from validate import route

def export(dst,expected,rows,errors):
 status=route(expected,len(rows),errors)
 data={'status':status,'expected':expected,'observed':len(rows),'errors':errors}
 if status=='PASS':data['rows']=rows
 Path(dst).write_text(json.dumps(data,indent=2)+'\n')
 return data

def selftest():
 root=Path('results/joint_corner_fresh_redteam_20261029/generated/production_route_checks');root.mkdir(exist_ok=True)
 for label,rows,errors in [('PASS',[{'value':1}],[]),('DISCREPANCY',[{'value':'corrupt'}],['corrupt packet']),('INCOMPLETE',[],[])]:
  dst=root/(label+'.json');z=export(dst,1,rows,errors);read=json.loads(dst.read_text());assert z==read and read['status']==label and ('rows' in read)==(label=='PASS')
 print('PASS production-style PASS/DISCREPANCY/INCOMPLETE exports; performed after scientific freeze')
if __name__=='__main__':selftest()
