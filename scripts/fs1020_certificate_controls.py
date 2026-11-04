"""Fresh supplied-key controls for the c0-aware constructive certificate.

A verification supplement only; sealed pilot grades and eligibility stay intact.
"""
from fs1020_common import *
from fs1020_certificate import certificate
from tol1001_physical import physical_key
import copy

def main():
    checkpoint('role_certificate_controls_before');rng=random.Random(1020600000);rows=[];faults=[]
    for A in [27,30]:
        for i in range(4):
            w=[rng.randrange(A),rng.randrange(A),0,0];aa=[(b-w[1])%A for b in range(1,10)];bb=[(b-w[1])%A for b in range(2,11)]
            r,chart,m=physical_key('M61_A4',w,list(range(83)),A);h=[None]*83
            for y,a in zip(C0,aa):h[y]=r[a]
            free=list(set(range(83))-set(x for x in h if x is not None));rng.shuffle(free)
            for y in range(83):
                if h[y]is None:h[y]=free.pop()
            q=[chart.index(p)for p in h];text=[[rng.randrange(A)for _ in range(n)]for n in LENGTHS]
            pl=dict(w=w,q=q,text=text,leading=aa)
            inv=[m[bb[0]].index(p)for p in range(83)];T=[inv[m[aa[0]][p]]for p in range(83)];newq=[chart.index(T[p])for p in h]
            selected=dict(w=w,q=newq,text=text,leading=bb);c=certificate('CT',selected,pl,A)
            assert c['certified']and c['status']=='CERTIFIED_ROLE_LEADING'and c['correct']==1027 and c['total']==1036
            rows.append(dict(A=A,i=i,certificate=c))
            for kind in ['illegal_key','later_letter','wrong_leading_label']:
                bad=copy.deepcopy(selected)
                if kind=='illegal_key':bad['q'][0]=bad['q'][1]
                elif kind=='later_letter':bad['text'][0][-1]=(bad['text'][0][-1]+1)%A
                else:bad['leading'][0]=(bad['leading'][0]+1)%A
                cc=certificate('CT',bad,pl,A);assert not cc['certified'];faults.append(dict(A=A,i=i,fault=kind,caught=True,reason=cc['reason']))
    write(G/'role_certificate_control_proofs.json',rows)
    write(R/'ROLE_CERTIFICATE_CONTROLS1020.json',dict(status='PASS',fresh_supplied_key_variants=8,faults_rejected=len(faults),faults=faults,bulk_sha256=sha(G/'role_certificate_control_proofs.json'),certificate_sha256=sha(ROOT/'scripts/fs1020_certificate.py'),scope='Universal constructive extension of1008/1011 to different c0-leading letters. No recovery run or regrading of a historical/frozen pilot; future gate use needs its own pre-plant freeze.'))
    checkpoint('role_certificate_controls_checkpoint',variants=len(rows),faults=len(faults))
if __name__=='__main__':main()
