"""Full W827 decisions after the chronological pass. The physical checks run in tandem."""
from common827 import load,save,packets,solve,time

def main():
    first=load('first')['packets']
    assert len(load('practice')['cases'])==48
    assert sum(x['cases'] for x in load('tiny')['exhaust'])==668556
    results={}
    allowance=600-sum(sum(v['cpu']) for name,v in first.items() if name!='eye')
    for name,laws,wires in packets():
        if name=='eye':allowance=1800-sum(first[name]['cpu'])
        rows=results[name]=[]
        for cell in first[name]['cells']:
            if cell['replay'] is not None:continue
            m,f=cell['m'],cell['f']
            start=time.process_time()
            if allowance>1:
                z=solve(*laws[m],[w[f:] for w in wires],seconds=allowance-0.5)
            else:z=dict(code=-2)
            allowance-=time.process_time()-start
            print(name,m,f,z['code'],z.get('splits'),round(z.get('cpu',0),4),round(allowance,2),flush=True)
            rows.append(dict(m=m,f=f,**z))
            save('decision',results)
            if name=='eye' and z['code']==1:return
if __name__=='__main__':main()
