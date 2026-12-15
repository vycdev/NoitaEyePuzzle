"""Follow-up 8. Separate arbitrary marked rules per panel."""
from common827 import load,save,packets,time
from horizons import test
from practice827 import plants
import sys

def controls():
    st=time.process_time()
    count=0
    for info,laws,wires,body,y in plants():
        for w in body:
            z=test(*laws,[w],info['k'],guide=y)
            assert z['code']==1 and z['best']==len(w)
            count+=1
    assert count==432
    save('individual_controls',dict(cpu=time.process_time()-st,count=count))
def main(eye):
    if not eye:controls()
    assert load('individual_controls')['count']==432
    allowance=1800 if eye else 600
    results={}
    for name,laws,wires in packets():
        if name not in (['eye'] if eye else ['label0','head0']):continue
        rows=results[name]=[]
        for h,w in enumerate(wires):
            part=[]
            for m,model in enumerate(laws):
                for f in (1,3):
                    if allowance>1:
                        z=test(*model,[w[f:]],5,seconds=allowance-0.5)
                        allowance-=z['cpu']
                    else:z=dict(code=-2)
                    part.append(dict(m=m,f=f,**z))
            rows.append(part)
            print(name,h,[x['code'] for x in part],round(allowance,2),flush=True)
            save('individual_eye' if eye else 'individual_comparisons',results)
if __name__=='__main__':main(len(sys.argv)>1 and sys.argv[1]=='eye')
