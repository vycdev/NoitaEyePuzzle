"""A separate terminal-set test on the most resolved single panel."""
from common827 import load,save,W
from tie import test
def main():
    rows=load('individual_eye')['eye']
    assert len(rows)==9
    gaps=[[(z['m'],z['f']) for z in v if z['code']!=0] for v in rows]
    if min(map(len,gaps))==0:return
    h=min(range(9),key=lambda j:len(gaps[j]))
    panel=W.eyes()[0][h]
    result=dict(h=h,checks=[])
    allowance=1800
    for m,f in gaps[h]:
        if allowance<1:z=dict(code=-2)
        else:
            z=test(*W.deals()[m],[panel[f:]],5,seconds=allowance-0.5)
            allowance-=z['cpu']
        result['checks'].append(dict(m=m,f=f,**z))
        print(h,m,f,z['code'],z.get('splits'),round(allowance,2),flush=True)
        save('individual_gap',result)
        if z['code']==1:break
if __name__=='__main__':main()
