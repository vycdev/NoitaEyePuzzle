"""Independent saved dev-witness and historical bank pin audit; no search."""
from bb1373_run import *

def audit():
    clock('dev_witness_audit_before'); rows=[]
    old=read(ROOT/'results/bank2_1358_20261117/STAGE1.json')
    for tag in TAGS:
        path=ROOT/f'generated/b2_1358/outputs/{tag}_answer_diagnostic.in'
        it=iter(map(int,path.read_text().split())); n,a,m=[next(it) for _ in range(3)]
        rs=[next(it) for _ in range(a)]; q=[next(it) for _ in range(n)]
        T=[[next(it) for _ in range(n)] for _ in range(a)]; pt=[]; cts=[]
        for _ in range(m):
            z=next(it); pt.append([next(it) for _ in range(z)]); cts.append([next(it) for _ in range(z)])
        assert next(it,None) is None
        saved=truth(tag); p=read(packet(tag)); banks=bankread(bank(tag)); key=dict(q=q,T=T)
        assert saved==dict(key=key,plaintext=pt)
        assert rs==p['readers'] and cts==p['ciphertext'] and certificate(p,key,pt)
        assert physical(pt,key,n)==cts
        prior_pin=old['banks'][tag]['two']['bank']; assert pin(bank(tag))==prior_pin
        present=[tuple(t) in banks[i] for i,t in enumerate(T)]
        rows.append(dict(plant=tag,diagnostic=pin(path),saved_round_key_and_text_identical=True,bank_matches1358_seal=True,true_rows_present=present,nonfixed_exact_rows_present=sum(present[1:]),nonfixed_rows=26,missing_nonfixed=[i for i in range(1,a) if not present[i]],historical_equivalent_coverage=old['banks'][tag]['two_coverage']['coverage'],certificate=True))
    adapter=[]
    for tag in ('EN1','FI_a'):
        oldpath=LB/f'inputs/{tag}_BEAM.txt'; newpath=G/f'inputs/PILOT_{tag}.txt'
        oldlines=oldpath.read_text().splitlines(); newlines=newpath.read_text().splitlines()
        assert len(oldlines)==len(newlines)
        oldhead=oldlines[0].split(); newhead=newlines[0].split()
        assert oldhead[:3]+oldhead[4:]==newhead[:3]+newhead[4:]
        changed=[i for i,(a,b) in enumerate(zip(oldlines,newlines)) if a!=b]
        assert changed==[0,len(oldlines)-3], changed
        adapter.append(dict(plant=tag,old_input=pin(oldpath),new_input=pin(newpath),only_changed='time cap900to600 and supplied row bank; all other serialized tokens identical'))
    checkpoint('DEV_WITNESS_AUDIT',status='PASS',rows=rows,input_adapter=adapter,correction='The real banks match1358 seals, but FI_a lacks true row14 and EN1 lacks true row23. Historical25 means25/26 nonfixed equivalent rows, not complete25/25 used-row coverage. The fully supplied1370/1369 round witnesses equal the original1358 dev diagnostics exactly. No answer is used by search.')
    print(json.dumps(rows),flush=True)

if __name__=='__main__': audit()
