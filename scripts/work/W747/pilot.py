from tapes import *
if __name__=='__main__':
    rows=inputs()['D9-SD-c1']
    rec=[]
    for m in (2,3,4):
        v=stream([task(82,rows,m)],'graph')[0]
        print(v,flush=True)
        rec.append(v)
        save('pilot',rec)
