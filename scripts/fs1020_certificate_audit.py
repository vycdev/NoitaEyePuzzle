"""Report a constructive role certificate without replacing sealed grades."""
from fs1020_common import *
from fs1020_certificate import certificate

def main():
    assert read(R/'ROLE_CERTIFICATE_CONTROLS1020.json')['status']=='PASS'
    rows=[]
    for z in read(G/'secondary_results_sealed.json'):
        if not z['selected']:continue
        truth=read(G/'answers'/(z['tag']+'.json'));c=certificate(z['role'],z['selected'],truth,z['A'])
        frozen=next(r for r in read(R/'SECONDARY1020.json')['positives']if r['tag']==z['tag']and r['arm']==z['arm'])['grade']
        good=c.get('certified',False) and 100*c.get('correct',0)>=98*c.get('total',1)
        rows.append(dict(tag=z['tag'],label=z['label'],role=z['role'],A=z['A'],frozen_grade=frozen,constructive_role_certificate=c,owner_threshold_with_constructive_proof=good))
    write(R/'ROLE_CERTIFICATE_AUDIT1020.json',dict(rows=rows,does_not_replace_sealed_grades=True,gate_eligibility_changed=False,scope='The universal role-leading construction was written and hash-recorded before the secondary answer seal, then tested on independent supplied-key variants. This is verification of selected outputs, not a solver retry or a regrading of1011. Any future gate must freeze its checker first.'))
    checkpoint('role_certificate_audit_checkpoint',selected_outputs=len(rows),constructively_certified=sum(r['owner_threshold_with_constructive_proof']for r in rows))
if __name__=='__main__':main()
