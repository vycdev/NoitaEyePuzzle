"""Add lower-prefix replays to the independent chronological checks."""
from common827 import load,save,check,packets,time

def main():
    old=load('first')['packets']
    record={}
    start=time.process_time()
    for name,laws,wires in packets():
        rows=[]
        for c in old[name]['cells']:
            if c['replay'] is None:continue
            m,f=c['m'],c['f']
            z=check(*laws[m],[w[f:] for w in wires],5,83)
            assert z[:3]==c['old'][:3] and z[:3]==c['replay'][:3]
            assert z[3:4]==c['replay'][3:4]
            assert z[-1]==c['old'][6]
            rows.append([m,f,*z])
        record[name]=rows
    save('check_old',dict(packets=record,cpu=time.process_time()-start))
if __name__=='__main__':main()
