"""Independent Python recount of the already fixed64 diagnosis packets."""
from m61_common import *
from m61_card_independent import noncommuting,triangles,closures
def main():
 checkpoint('stage1_before_independent_recount');started=time.monotonic();packets=read(G/'diagnosis_packets.json');rows=[]
 for p in packets:
  S,H=p['ciphertext'],p['detected_maps'];old=p['counter'];nc,opp=noncommuting(H);tri,bad,cert,cae=triangles(S,H);cl,status,nodes=closures(S,H)
  assert (nc,tri,bad,cl)==tuple(old[k] for k in ['noncommuting','triangle_agreements','triangle_failures','closures'])
  def is_translation(h):return len({(v-u)%83 for u,v in h['arrows']})==1
  trs=[h for h in H if is_translation(h)];tnc,top=noncommuting(trs);assert tnc==0
  rows.append(dict(model=p['model'],index=p['index'],passages=len(H),translation_maps=len(trs),nontranslation_maps=len(H)-len(trs),noncommuting=nc,translation_only_noncommuting=tnc,noncommuting_opportunities=opp,independent_algebra_exact=True))
 d=read(R/'DIAGNOSIS.json')
 for m in d['models']:m['requested_four_joint']=sum(all(x['hits'][k] for k in ['passages','closures','noncommuting','triangle_agreements']) for x in m['rows'])
 write(R/'DIAGNOSIS.json',d);write(R/'DIAGNOSIS_RECOUNT.json',dict(rows=rows,all_64_exact=True,translation_submaps_commute=True))
 doc=(R/'DIAGNOSIS.md').read_text().split('\n## Fixed-cohort independent recount and design decision')[0];doc+='\n## Fixed-cohort independent recount and design decision\n\nThe four floors explicitly requested in the task are reached JOINTLY by '+', '.join(m['model']+' '+str(m['requested_four_joint'])+'/16' for m in d['models'])+'. No one of those four floors is a uniform miss. The next structural candidate is the local chronological legal-transition law, with reset/opening forks and affine naming retained as separate possibilities. All64 native algebra rows agree exactly with an independent Python implementation; every translation-only subcollection has0 noncommutator failures. The nonzero native values involve detected nontranslation maps.\n\nThe fuller historical card adds extras≥13 and offsets≥4; these remain reported unchanged. Every explicit repeated-source body pair in934’s inherited map frame has only ONE prescribed offset. The observed0/64 offset-floor hits therefore expose a source-frame limitation; they do not prove an additive-carrier limitation. New designs address the requested nonabelian-transport alternative without claiming that the measured four floors explain938’s empty key census.\n'
 (R/'DIAGNOSIS.md').write_text(doc);charge('stage1_independent_recount',time.monotonic()-started);checkpoint('stage1_audit_complete',packets=64)
if __name__=='__main__':main()
