"""Distance from affine tables. First column of centers is the constant table."""
from common import *
import subprocess
sys.path.insert(0,str(HERE))
import controls
ADAPT="--adapt" in sys.argv
NAME="adapt" if ADAPT else "distance"

def run(B,ev,s,dr,num):
    n=len(B)-1
    inp=f'{n} {len(ev)} {int(s=="R")} {num}\n'+' '.join(map(str,slot(B)))+'\n'
    inp+=''.join(f'{g} {y} {dr[t]}\n' for g,y,t in ev)
    r=subprocess.run([GEN/'distance']+(['--adapt'] if ADAPT else []),input=inp,text=True,capture_output=True,check=True)
    *lines,last=r.stdout.splitlines()
    matched,checks,cpu=last.split()
    assert len(lines)==num and int(matched)==((13*num+36*int(num>1)) if ADAPT else num)*n*min(n,56)
    return [list(map(int,l.split())) for l in lines],int(checks),float(cpu)
def check():
    rng=random.Random(775)
    count=0;rows=[]
    for i in range(120):
        n=6+i%3;B=list(range(n+1));rng.shuffle(B)
        dr=L.draws(rng.randrange(1,L.P),10)
        ev=sorted(set((rng.randrange(n+1),rng.randrange(n),rng.randrange(10)) for j in range(30)))
        _,c,_=run(B,ev,'RF'[i%2],dr,2*n-1)
        count+=c
    for lang in (0,1):
        for j in range(12):
            B,f,s,book,_,dr=controls.material(rng,'B',lang,j,136)
            d=rng.randrange(82)
            mode=(j//2)%2
            center=[d*(g if mode else B.index(g))%82 for g in range(83)]
            turn=center[:]
            for g in rng.sample(range(83),[0,4,10,20,40,60][j//2]):
                turn[g]=(turn[g]+rng.randrange(1,82))%82
            txt=controls.P.kal(lang);alpha=W.ALPHA[lang]; ws=[]
            for i,l in enumerate(controls.P.LENS):
                st=rng.randrange(len(txt)-150)
                letters=[alpha.index(x) for x in txt[st:st+l-f]]
                xs=controls.encode(B,f,s,book,turn,dr,letters)
                ws.append([W.C0[i],66,5][:f]+xs)
            ev=trace(ws,B,f)
            assert validate(ev,turn,book,s,dr)
            # Rotate slot labels for a glyph-based center or simply use identity as B.
            base=B if not mode else tuple(range(83))
            lines,_,_=run(base,ev,s,dr,d+1)
            dist=min(sum((v-u)%82!=h for v,u in zip(turn,center)) for h in range(82))
            assert lines[d][lang]<=dist
            rows.append([lang,j,dist,lines[d][lang]])
    save(NAME+'_controls',dict(tiny_local_checks=count,fields='lang setting true_distance lower_bound',rows=rows))
def main():
    rows=[];start=time.monotonic()
    for name,w,d in packets():
        for i,f,s in SETTINGS:
            key,sig=L.NAMED[i];B=d[key];ev=trace(w,B,f)
            dr=L.draws(sig,max(t for g,y,t in ev)+1)
            values,_,cpu=run(B,ev,s,dr,163)
            r=dict(packet=name,stop=i,frame=f,sampler=s,cpu=cpu,slot=values[1],
                   worst=list(map(min,zip(*values))),largest=list(map(max,zip(*values))))
            if name=='eye':r['all']=values
            print(name,i,f,s,r['slot'],r['worst'],cpu,flush=True)
            rows.append(r)
        save(NAME,dict(rows=rows,elapsed=time.monotonic()-start))
if __name__=='__main__':check();main()
