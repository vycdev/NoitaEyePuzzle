"""Check monotone letter-dependent samplers by excluding even pairwise order agreement."""
from common import *
from pack import pools
import subprocess
def run(cons,n,q,alt,budget,target):
    triples=[(b,y,t) for b in sorted(cons) for y,t in cons[b]]
    T=max(t for b,y,t in triples)+1
    inp=f'{n} {T} {len(triples)} {len(q)} {alt} {budget} {target}\n'+''.join('%d %d %d\n'%row for row in triples)
    inp+=''.join(' '.join(map(str,(len(g),)+g))+'\n' for g in q)
    r=subprocess.run([GEN/'mono'],input=inp,text=True,capture_output=True,check=True)
    *v,prep,cpu=r.stdout.split()
    return dict(prep=float(prep),cpu=float(cpu),**dict(zip(('cap','hit','edges','nodes','branches','depth'),map(int,v))))
def main(which):
    rows=[]
    for name,w,d in packets():
        if (which=='eye')!=(name=='eye'):continue
        for key,B in d.items():
            cons=events(trace(w,B,3),slot(B));q,nodes=pools(cons,82)
            for alt in (0,1):
                stats=run(cons,82,q,alt,180,45)
                print(name,key,alt,stats,flush=True)
                rows.append(dict(packet=name,deck=key,alt=alt,**stats))
                save('mono_'+which,rows)
                if stats["cap"]:return
                if alt:assert stats['edges']==rows[-2]['edges']
if __name__=='__main__':main(sys.argv[1])
