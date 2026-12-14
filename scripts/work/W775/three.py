"""One independent ternary traversal per worker process. Easier cells first."""
from images import *
def main(alt):
    name,w,d=next(packets())
    rows=[]
    for i,f,s in sorted(SETTINGS,key=lambda r:(r[2],-r[1],r[0])):
        key,sig=L.NAMED[i];B=d[key]
        ev=trace(w,B,f)
        dr=L.draws(sig,max(t for g,y,t in ev)+1)
        row=run(ev,s,dr,3,alt,cap=480)
        print(name,i,f,s,alt,row,flush=True)
        rows.append(dict(packet=name,stop=i,frame=f,sampler=s,K=3,alt=alt,**row))
        save(f'images3_eye_{alt}',rows)
if __name__=='__main__':main(int(sys.argv[1]))
