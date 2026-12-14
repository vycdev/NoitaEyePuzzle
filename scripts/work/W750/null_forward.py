"""Feed each null interval and one adjacent start on each side to the physical checker."""
import json
import subprocess
from model import OUT, P, M, MENU, POLICIES, save
from census import BIN

if __name__=='__main__':
    rows=[]
    for x,results in json.loads((OUT/'null.json').read_text())['trials']:
        for i,u,v in results:
            a,k,h,r,f,m,s=MENU[i]
            rows.append([x,x*pow(M,-v-1,P)%P,v-u+1,k,POLICIES.index(h),r,f,m,s])
    data=''.join(' '.join(map(str,row))+'\n' for row in rows)
    out=subprocess.check_output([BIN/'null_forward'],input=data,text=True).split()
    values=list(map(int,out[:-1]))
    assert values[:2]==[464734,2484]
    labels=['inside','outside','row_calls','rows','forced','leading','max']
    report=dict(zip(labels,values,strict=True),cpu=float(out[-1]))
    print(report)
    save('null_forward',report)
