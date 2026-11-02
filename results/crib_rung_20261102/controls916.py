from common916 import *
from source916 import packet
from solve916 import *
def run():
 clock('stage2_KP_LABELS_CR_ALL_before');work=[];outs=[]
 for i in range(2):
  p,t=packet('kp_context_'+str(i),i,91602500+i);crib=t['source']['pt'];public=dict(p,D=t['key']['D'],read=t['key']['read'],crib=crib);write(G/'solver_inputs'/(p['id']+'.json'),public)
  op=G/'outputs'/(p['id']+'.json');z=labels(p,dict(D=public['D'],read=public['read']),crib,op,600);work.append((p,z,t,public,crib));outs.append(pin(op));clock('stage2_true_case_complete',id=p['id'],status=z['status'],seconds=z['seconds'])
 write(D/'KP_ALL_SEAL.json',dict(outputs=outs,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),before_plaintext_or_key_grade=True))
 rows=[grade(*x) for x in work];write(D/'KP_ALL.json',dict(rows=rows,complete_witnesses=sum(r['legal_witness'] for r in rows),exact_texts=sum(r['exact_plaintext'] for r in rows),exact_keys=sum(r['exact_original_key'] for r in rows),rung='KP_LABELS',level='CR_ALL',prerequisite_pass=all(r['legal_witness'] and r['exact_plaintext'] for r in rows)))
 clock('stage2_true_controls_complete',passed=all(r['legal_witness'] and r['exact_plaintext'] for r in rows))
if __name__=='__main__':run()
