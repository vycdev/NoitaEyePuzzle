"""Location-only addendum from sealed audit outputs; no Eye input or new fit."""
from cs1221_common import *
def main():
 hits=read(R/'CORE7511221.json')['hits'];audit=read(G/'outputs/audit_Eye.json');out=[]
 def member(b,t):
  return [dict(passage=i,side='source'if b==h['i']else'target',bodies=[h['i'],h['j']],offset=h['d'])for i,h in enumerate(hits)if (b==h['i']and h['s']<=t<h['t'])or(b==h['j']and h['u']<=t<h['v'])]
 for w in audit['windows']:
  a,b=w['bodies'];coords=[]
  for off in sorted({o for c in w['conflicts']for o in c['offsets']}):
   left,right=w['source_start']+off,w['target_start']+off;coords.append(dict(offset=off,window_border=off in(0,33),left=dict(body=a,cell=left,physical_passages=member(a,left)),right=dict(body=b,cell=right,physical_passages=member(b,right)),same_pair_alignment_passages=[i for i,h in enumerate(hits)if(h['i'],h['j'],h['d'])==(a,b,w['offset'])and h['s']<=left<h['t']]))
  out.append(dict(bodies=[a,b],source_start=w['source_start'],target_start=w['target_start'],offset=w['offset'],length=34,classification=w['classification'],violating_cells=coords))
 pp=G/'outputs/physical_memberships.json';write(pp,dict(windows=out));summary=dict(utc=utc(),code=pin(Path(__file__)),inputs=[pin(G/'outputs/audit_Eye.json'),pin(R/'CORE7511221.json')],rows=pin(pp),violating_offsets=sum(len(w['violating_cells'])for w in out),physical_interior_offsets=sum(bool(v['left']['physical_passages']or v['right']['physical_passages'])for w in out for v in w['violating_cells']),same_alignment_interior_offsets=sum(bool(v['same_pair_alignment_passages'])for w in out for v in w['violating_cells']),scope='Location-onlypostprocessing. PhysicalmembershipinanotherpassagewithanotheroffsetdoesnotcertifytheinheritedS2alignmentorproveaplaintextvariantinsideacertifiedmap. NoEyeinputread,realignment,changedkeep-rule,rootselection,gateornewciphertrial.')
 dump('PHYSICAL_MEMBERSHIP1221',summary)
 with(ROOT/'notes/COPYSPAN_20261109.md').open('a')as f:f.write('\nPHYSICAL_MEMBERSHIP1221 additionally records every violating cell against all certified passages, not only same-pair/same-offset passages: '+str(summary['physical_interior_offsets'])+' of '+str(summary['violating_offsets'])+' offending offsets physically overlap a certified passage, but '+str(summary['same_alignment_interior_offsets'])+' belong to a certified passage at the inherited pair alignment. Physical overlap at another offset does not validate that alignment. S2c and every frozen call remain unchanged.\n')
 print(summary,flush=True)
if __name__=='__main__':main()
