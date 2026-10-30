#!/usr/bin/env python3
import json,subprocess,sys,time
from fractions import Fraction
from pathlib import Path
from menu543 import actions,validate
P=Path(__file__).resolve().parent
NAMES=['PN41','JUG3','BRAID','THROAT','WARD40','HUNT41','CREASE','COR30','D41','Q80','ADD83','AFF83']
def calculate(u,r,counts,hist,kt):
    n=len(u[0]); A=len(r)
    s=f'{n} {A} {kt}\n'+' '.join(map(str,counts))+'\n'+' '.join(map(str,hist[1:9]))+'\n'+' '.join(map(str,r))+'\n'+'\n'.join(' '.join(map(str,p)) for p in u)+'\n'
    lines=subprocess.run([str(P/'generated/phase543')],input=s,text=True,stdout=subprocess.PIPE,check=True).stdout.splitlines()
    vals=[]
    for line in lines:
        lag,a,b,c,d=map(int,line.split()); vals.append((Fraction(a,b),Fraction(c,d)))
    return vals

def main():
    source=json.loads((P.parent/'marathon29_rising_onset_20261030/SOURCE_LAWS.json').read_text());output={};start=time.monotonic()
    for name in (sys.argv[1:] or NAMES):
        output[name]={}
        for book in source['books']:
            A=len(book['counts']);u,r=actions(name,A);validate(u,r)
            vals=calculate(u,r,book['counts'],book['K_histogram'],book['K_total'])
            output[name][str(book['book'])]={'unequal':[str(x) for x,y in vals],'common':[str(y) for x,y in vals]}
            print(name,book['book'],round(time.monotonic()-start,2),file=sys.stderr,flush=True)
    print(json.dumps(output,sort_keys=True,indent=2))
if __name__=='__main__':main()
