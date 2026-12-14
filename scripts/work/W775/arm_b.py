"""Finite-domain turn and partition solver driver. No output of witnesses."""
from common import *
import subprocess
def run(ev,s,A,dr,budget,n=82,truth=None,delta=0):
    mode=1 if truth else 2 if delta else 0
    inp=f'{n} {len(ev)} {int(s=="R")} {A} {mode} {delta} {budget} {n-A+1}\n'
    inp+=''.join(f'{g} {y} {dr[t]}\n' for g,y,t in ev)
    if truth:
        turn,book=truth
        inp+=' '.join(map(str,list(turn)+list(book)))+'\n'
    r=subprocess.run([GEN/'turns'],input=inp,text=True,capture_output=True,check=True)
    stats,*wit=r.stdout.splitlines()
    result,*counts,cpu=stats.split()
    if result=='SAT':
        z=list(map(int,wit[0].split()))
        turn,book=z[:n+1],z[n+1:]
        assert len(book)==n and len(set(book))==A and all(0<=a<n for a in turn)
        if delta: assert set(turn)<={0,delta}
        assert validate(ev,turn,book,s,dr)
    return dict(result=result,cpu=float(cpu),**dict(zip(('branches','singleton','bound','leaves','cover','depth'),map(int,counts))))

def main(budget=.4):
    rows=[]
    for name,w,d in packets():
        for i,f,s in SETTINGS:
            key,sig=L.NAMED[i];B=d[key]
            ev=trace(w,B,f)
            dr=L.draws(sig,max(t for g,y,t in ev)+1)
            for A in A_LIST:
                stats=run(ev,s,A,dr,budget)
                print(name,i,f,s,A,stats,flush=True)
                rows.append(dict(packet=name,stop=i,frame=f,sampler=s,A=A,**stats))
                assert stats['result']!='UNSAT','require replay'
        save('arm_b',dict(rows=rows,cap=budget))
if __name__=='__main__': main()
