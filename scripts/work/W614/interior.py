"""Reproduce the maximal ambiguous runs with direct two-key simulations."""
from draws import *
import subprocess,time

def direct(a,b,row,mode):
    l,r=running.PAIRS[a],running.PAIRS[b]
    if mode=='free':
        z=running.mix(row,l)[1:]
        return any(max(audit.scan([v]+z,*r,True))<29 for v in range(82))
    for p in (range(29) if mode!='reset' else [0]):
        z=running.mix([p]+row,l)[1:]
        for q in (range(29) if mode!='reset' else [0]):
            y=audit.scan(running.mix([q],r)+z,*r,True)[1:]
            if y==row or (mode!='same' and max(y)<29):return True
    return False

def main():
    start=time.process_time()
    books=sources()[0]
    lines=[books[l][n] for l in ['EN','FI'] for n in range(17,26)]
    feed='\n'.join(' '.join(map(str,[len(t),*t])) for t in lines)
    data=subprocess.check_output([str(BULK/'interior')],input=feed,text=True).splitlines()
    native=float(data.pop())
    result={}
    for l in ['EN','FI']:
        result[l]={}
        for mode in ['reset','same','interior','free']:
            rec=list(map(int,data.pop(0).split()))
            length,_,_,_,a,b,r,s=rec
            text=books[l][r]
            assert direct(a,b,list(text[s:s+length]),mode)
            if s+length<len(text):assert not direct(a,b,list(text[s:s+length+1]),mode)
            result[l][mode]=rec
        for field in ['equal','valid']:
            result[l][field]=list(map(int,data.pop(0).split()))
        print(l,{k:v for k,v in result[l].items() if len(v)==8})
    write(OUT/'interior.json',dict(data=result,cpu=[time.process_time()-start,native]))
if __name__=='__main__':main()
