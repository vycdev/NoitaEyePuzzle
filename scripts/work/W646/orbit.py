"""Find sustained isolated inverse errors on a constant clean tail."""
from draws import *
import time

def orbit(a,b,x,e):
    d=1+(x+a)%13
    errors=[]
    while e not in errors:
        if e==0 or ((x+e)%82+a)%13%d==0:
            return []
        errors.append(e)
        e=(-b*e)%82
    return errors

def check(a,b,x,e,errors):
    d=1+(x+a)%13
    key=[a,b,0]
    # Longest body first internally, fill the remaining panels with a
    # prescribed full-support walk (unrestricted alphabet).
    n=max(LENGTHS)-1
    clean=[x]*n
    wire=emit([[0]+clean],key)[0]
    z=running.mix(clean,(a,b))
    for t in range(14,n-13):
        r=(z[t-1]+17*t+e)%82
        w=audit.CHART[wire[t-1]][r]
        if w==wire[t+1] or (w<wire[t+1])!=(wire[t]<wire[t+1]):
            continue
        alt=wire[:]
        alt[t]=w
        assert hamming(running.ranks([wire]),running.ranks([alt]))==1
        walk=[[(66+i)%83 for i in range(m)] for m in LENGTHS]
        for row in [alt,wire]:
            walk[4]=row
            packet_shape(walk)
            assert emit(audit.invert(walk,key),key)==walk
        # Compare actual full trajectories for more than two orbit lengths.
        length=n+t+13*(len(errors)*2+3)
        seq=running.mix([x]*length,(a,b))
        seq[t-1]=(seq[t-1]+e)%82
        decoded=running.restore(seq,(a,b))
        assert decoded==audit.scan(seq,a,b,True)
        assert [0]+decoded[:n]==audit.invert([alt],key)[0]
        assert running.mix(decoded,(a,b))==seq
        assert decoded[t-1:t-1+len(errors)*d:d]==[(x+v)%82 for v in errors]
        for i,y in enumerate(decoded,1):
            assert (y!=x)==(i>=t and (i-t)%d==0)
        return dict(x=x,d=d,e=e,t=t,old=wire[t],new=w,orbit=errors)
    return None

def main():
    start=time.process_time()
    rows=[]
    for a,b in running.PAIRS:
        count=alpha=0
        best=None
        for x in range(29):
            for e in range(1,82):
                errors=orbit(a,b,x,e)
                if not errors:continue
                count+=1
                alphabetic=all((x+v)%82<29 for v in errors)
                alpha+=alphabetic
                rank=(not alphabetic,-(1+(x+a)%13),x,e)
                if best and rank>=best[0]:continue
                witness=check(a,b,x,e,errors)
                if witness:best=rank,witness
        rows.append(dict(a=a,b=b,orbits=count,alpha=alpha,best=best))
    print([(r['a'],r['b']) for r in rows if not r['best']])
    print([(r['a'],r['b'],r['alpha']) for r in rows if r['alpha']])
    write(OUT/'orbit.json',dict(cpu=time.process_time()-start,rows=rows))

if __name__=='__main__':main()
