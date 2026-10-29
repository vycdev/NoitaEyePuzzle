"""Post-census: 32 distinct matched early/late perturbations of saved packets."""
import json,hashlib
from pathlib import Path
from measure import direct,stream
from structure import lcp
p=Path(__file__).parent;src=[json.loads(x) for x in (p/'generated/saved8.jsonl').read_text().splitlines()];out=[]
for q in src:
 S=q['S'];d=lcp(S[0],S[1]);assert d==24
 candidates=[t for t in range(d+1,d+33) if S[0][t]!=S[1][t]]
 early=[t for t in candidates if t-d<=8];late=[t for t in candidates if t-d>8]
 assert len(early)>=1 and len(late)>=4
 for ix in range(4):
  e,l=early[ix%len(early)],late[ix];a=[s[:] for s in S];b=[s[:] for s in S]
  a[1][e]=a[0][e];b[1][l]=b[0][l]
  # Independently calculate exact change from affected paired observations.
  def delta(t):
   total=near=0
   for j in range(9):
    if j==1:continue
    div=lcp(S[1],S[j]);assert div<t
    if 0<div<t<=div+32 and t<len(S[j]):
     change=int(S[0][t]==S[j][t])-int(S[1][t]==S[j][t]);total+=change
     if t<=div+8:near+=change
   return total,near
  base=direct(S);x=direct(a);y=direct(b);dx=delta(e);dy=delta(l)
  assert (x['S2']-base['S2'],x['early']-base['early'])==dx
  assert (y['S2']-base['S2'],y['early']-base['early'])==dy
  for z,seq in ((base,S),(x,a),(y,b)):assert all(z[k]==v for k,v in stream(seq).items())
  h=hashlib.sha256(json.dumps([q['trial'],e,l,S],separators=(',',':')).encode()).hexdigest()
  out.append({'trial':q['trial'],'early_pos':e,'late_pos':l,'control_hash':h,'early_delta_S2_early':dx,'late_delta_S2_early':dy,'observed_E8':[base['E8'],x['E8'],y['E8']]})
assert len(out)==32 and len({x['control_hash'] for x in out})==32
(p/'INJECTION_AUDIT.json').write_text(json.dumps({'timing':'post-census supplemental audit; does not repair pre-census gate','status':'PASS','distinct_saved_packet_fixtures':len(out),'unchanged_control_per_fixture':True,'rows':out},indent=2)+'\n')
print('32 distinct post-census perturbation fixtures PASS')
