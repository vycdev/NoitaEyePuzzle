"""Every Capstone Game/UNKNOWN access receives an independent Ghidra disposition."""
import collections,hashlib,json,re
from common import *
def splitargs(s):
 depth=0;start=0;out=[]
 for k,ch in enumerate(s):
  if ch=='(':depth+=1
  elif ch==')':depth-=1
  elif ch==',' and depth==0:out.append(s[start:k]);start=k+1
 out.append(s[start:]);return out
def origin(expr,ctor=False):
 if expr=='GAME':return ('GAME',0)
 if expr.startswith('C:'):
  try:return ('CONST',int(expr[2:],16))
  except ValueError:return ('UNKNOWN',None)
 # Ghidra's known constructor ECX input is the independently observed Game this.
 if ctor and expr.startswith('INPUT:register:') and ('in_ECX' in expr or expr.endswith(':this')):return ('GAME',0)
 m=re.fullmatch(r'([A-Z_0-9]+)\((.*)\)',expr)
 if not m:return ('UNKNOWN',None)
 op,body=m.groups();a=[origin(s,ctor) for s in splitargs(body)]
 if op in ('COPY','CAST') and len(a)==1:return a[0]
 if op in ('INT_ADD','PTRSUB','INT_SUB') and len(a)==2:
  if a[0][0]=='GAME' and a[1][0]=='CONST':return ('GAME',a[0][1]+a[1][1]*(-1 if op=='INT_SUB' else 1))
  if op=='INT_ADD' and a[0][0]=='CONST' and a[1][0]=='GAME':return ('GAME',a[0][1]+a[1][1])
 if op=='PTRADD' and len(a)==3 and a[0][0]=='GAME' and a[1][0]==a[2][0]=='CONST':return ('GAME',a[0][1]+a[1][1]*a[2][1])
 if op=='MULTIEQUAL' and a and all(v==a[0] for v in a):return a[0]
 return ('UNKNOWN',None)
def main():
 clock('stage2_reconcile_start');path=GEN/'ghidra_review.jsonl';reviews=[]
 if path.exists():
  for line in path.read_text().splitlines():
   try:reviews.append(json.loads(line))
   except json.JSONDecodeError:pass
 ops=collections.defaultdict(list);byrequest={};functions={}
 for r in reviews:
  byrequest[int(r['requested'],16)]=r
  if r.get('function'):functions[int(r['function'],16)]=r
  for op in r.get('accesses',[]):ops[int(op['address'],16)].append((r,op))
 requests=json.loads((OUT/'REVIEW_REQUESTS.json').read_text());owners={int(r['capstone_owner'],16):byrequest.get(int(r['site'],16),{}).get('function') for r in requests['requests']}
 c=load_census('october');rows=[]
 for a in c['accesses']+c['range_copy_candidates']:
  if a['base_class'] not in ('GAME','UNKNOWN'):continue
  site=int(a['address'],16);p=[];g='UNKNOWN';off=None
  for r,op in ops.get(site,[]):
   if 'pointer' in op:
    v=origin(op['pointer'],int(r['function'],16)==BUILDS['october']['ctor']);p.append(dict(operation=op['operation'],pointer=op['pointer'],classification=v[0],Game_offset=v[1],function=r['function'],guided_boundary_creation=r.get('guided_boundary_creation',False)))
    if v[0]=='GAME':g='GAME';off=v[1]
   else:
    args=op.get('inputs',[]);v=origin(args[1],int(r['function'],16)==BUILDS['october']['ctor']) if len(args)>1 else ('UNKNOWN',None)
    p.append(dict(operation=op['operation'],function=r['function'],inputs=args,classification=v[0],destination_Game_offset=v[1],qualification='First explicit call input after target; memory-family meaning comes from the Stage1 named bulk-call/range candidate.'))
    if v[0]=='GAME' and a['kind'] in ('RANGE','COPY'):g='GAME';off=v[1]
  reason='Independent SSA Game origin' if g=='GAME' else ('Independent SSA retains unresolved input/alias' if p else 'No SSA memory operation at this instruction; absent function, failed decompilation, address-only LEA, optimization, or collapsed range must be reviewed')
  if site==0x429af9:reason='Capstone has a call-site-derived Game+0x94 string-member context; standalone Ghidra SSA retains an untyped generic string-move formal. Source length controls memmove size; counter overlap is not proved. Under valid short-string lengths, the move ends before Game+0xb8.'
  actual=owners.get(int(a['function'],16));boundary_same=bool(actual and int(actual,16)==int(a['function'],16))
  eq=g==a['base_class'];rows.append(dict(address=a['address'],capstone_function=a['function'],Ghidra_function=actual,function_boundary_agreement=boundary_same,boundary_reason='same entry' if boundary_same else 'Capstone candidate-entry interval differs from the Ghidra CFG body, or no function was recovered; both owners are retained.',kind=a['kind'],Capstone=a['base_class'],Ghidra=g,Ghidra_Game_offset=off,agreement=eq,reason=reason,SSA=p))
 latest=list(byrequest.values())
 result=dict(status='FUNCTION_AND_ACCESS_RECONCILIATION',review_rows=len(latest),review_attempts=len(reviews),functions_with_success=sum(bool(r.get('success')) for r in latest),unique_Ghidra_functions=len({r['function'] for r in latest if r.get('function')}),guided_functions=sum(bool(r.get('guided_boundary_creation')) for r in latest),requested_functions=requests['functions'],accesses=rows,counts=dict(accesses=len(rows),agreements=sum(r['agreement'] for r in rows),resolved_Game_agreements=sum(r['Capstone']==r['Ghidra']=='GAME' for r in rows),joint_UNKNOWN=sum(r['Capstone']==r['Ghidra']=='UNKNOWN' for r in rows),disagreements=sum(not r['agreement'] for r in rows),function_boundary_disagreements=sum(not r['function_boundary_agreement'] for r in rows),Game_from_Ghidra=sum(r['Ghidra']=='GAME' for r in rows),no_matching_SSA=sum(not r['SSA'] for r in rows)),limits='SSA UNKNOWN is not NOT_GAME, and joint UNKNOWN is not independent confirmation of an object type. Every disagreement and missing operation is listed; observational Game typing is not an RTTI class-name recovery.')
 (OUT/'RECONCILE.json').write_text(json.dumps(result,separators=(',',':'))+'\n');clock('stage2_reconcile_complete',**result['counts']);print(json.dumps({k:v for k,v in result.items() if k!='accesses'},indent=2))
if __name__=='__main__':main()
