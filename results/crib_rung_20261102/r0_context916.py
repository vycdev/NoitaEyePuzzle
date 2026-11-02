"""Post-repair fresh oracle replay through the byte-pinned original867 solver."""
from common916 import *
from source916 import packet
from r0_916 import solve867

def run():
    clock('stage5_repaired_R0_before');tic=time.monotonic();work=[];outs=[]
    for i in range(2):
        p,t=packet('r0ctx_'+str(i),i,91602600+i)
        assert all(t['ciphertext_isomorphs'])
        op=G/'outputs'/(p['id']+'.json');z=solve867(p,t['key'],op)
        work.append((p,t,z,op));outs.append(pin(op))
    write(D/'R0_CONTEXT_SEAL.json',dict(outputs=outs,before_grades=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
    rows=[]
    for p,t,z,op in work:
        rows.append(dict(id=p['id'],status=z['status'],exact_plaintext=z['plaintext']==t['source']['pt'],exact_key=z['T']==maps(t['key']),exact_reencryption=all(PH.encrypt(t['key'],b)==c for b,c in zip(z['plaintext'],p['cipher'])),seconds=z['seconds'],output=str(op.relative_to(G)),isomorphs=18))
    assert all(r['exact_plaintext'] and r['exact_key'] and r['exact_reencryption'] for r in rows)
    # This conservative charge includes its two already charged solver calls,
    # so they are deliberately counted twice rather than omitted.
    charge('repaired_R0_source_generation_and_replay',time.monotonic()-tic)
    write(D/'R0_CONTEXT.json',dict(passed=True,rows=rows));clock('stage5_repaired_R0_complete',rows=rows)
if __name__=='__main__':run()
