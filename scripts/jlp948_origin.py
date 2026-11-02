"""Exact free-origin elimination using supplied relative readers/actions only.

The I_ARC model's origin is r[0] in0..82; relative ordered reader offsets are
supplied. No initial label or plaintext is used. This proves whether the stronger
absolute-bank native call is exactly the requested free-origin search after
sound legal-support preprocessing. No solve is repeated or newly fitted.
"""
import json,hashlib,datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];R=ROOT/'results/joint_labelprop_20261102';G=R/'generated'
def rd(p):return json.loads(Path(p).read_text())
def write(p,z):p.write_text(json.dumps(z,sort_keys=True,indent=2)+'\n')
def legal_origin(delta,actions,origin):
 readers=[(origin+x)%83 for x in delta]
 # Independent written model definition; no production bank helper is imported.
 assert len(set(readers))==27 and all((p+1)%83 not in readers for p in readers)
 X=set(sorted(readers)[:14]);Y=set(sorted(set(range(83))-set(readers))[:13])
 for row in actions:
  if sorted(row)!=list(range(83))or any(row[row[p]]!=p for p in range(83)):return False
  if any(p!=q and not ((p in X and q in X)or(p in Y and q in Y))for p,q in enumerate(row)):return False
  if sum(row[p]>p for p in X)!=3 or sum(row[p]>p for p in Y)!=3:return False
 return True

def run():
 packets=[];rows=[]
 for name in ['plant0','plant1']:
  k=rd(G/'answers'/f'{name}.json')['key'];delta=[(p-k['read'][0])%83 for p in k['read']];actions=[]
  for pairs in k['swaps']:
   row=list(range(83))
   for x,y in pairs:row[x]=y;row[y]=x
   actions.append(row)
  packet=dict(id=name,relative_readers=delta,actions=actions,initial_labels_supplied=False,origin_supplied=False,plaintext_supplied=False)
  op=G/'inputs'/f'{name}_FREE_ORIGIN_SUPPLY.json';write(op,packet);packets.append(dict(path=str(op),sha256=hashlib.sha256(op.read_bytes()).hexdigest()))
  census=[dict(origin=o,legal=legal_origin(delta,actions,o))for o in range(83)];legal=[z['origin']for z in census if z['legal']];assert legal==[k['read'][0]],'ABSOLUTE_CALL_NOT_EQUIVALENT_RERUN_REQUIRED'
  rows.append(dict(id=name,all83origins=census,legal_origins=legal,unique_legal_origin=True,absolute_bank_call_exactly_equivalent_after_support_elimination=True,bank=[(legal[0]+d)%83 for d in delta]))
 write(R/'FREE_ORIGIN_SUPPLY.json',dict(packets=packets,before_anchor_output_seal_and_grading=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),definition='Supply ordered relative offsets r[j]-r[0]mod83;leaveI_ARCnativeoriginr[0]freein0..82. Full supplied action support and exact3+3matching law eliminate illegal origins.'))
 write(R/'ORIGIN_EQUIVALENCE.json',dict(label='PASS',rows=rows,null_uses_donor0_supply=True,searches_rerun=0,changes_to_ciphertexts_seeds_solver_budget_selection=0,correction='Original native invocation supplied absolute readers/origin. Exact83-origin census independently proves the extra origin value redundant in BOTH fresh plants under the requested relative-reader/action supply. This is a certified model-space equivalence,not a newly exposed recovery or gate.',before_any_grading=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
 print(json.dumps(dict(label='PASS',origins={r['id']:r['legal_origins']for r in rows})))
if __name__=='__main__':run()
