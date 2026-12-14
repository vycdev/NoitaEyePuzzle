"""Small-image follow-up for arbitrary-turn CP, separate derivations for bounds."""
from common import *
import subprocess
def run(ev,s,dr,K,alt,cap=20,fixed=False):
    inp=f'{len(ev)} {int(s=="R")} {alt} {K} {cap} {int(fixed)}\n'
    inp+=''.join(f'{g} {y} {dr[t]}\n' for g,y,t in ev)
    r=subprocess.run([GEN/'images'],input=inp,text=True,capture_output=True,check=True)
    *v,cpu=r.stdout.split()
    row=dict(zip(('done','total','cap','depth','nodes','closures'),map(int,v)))
    row.update(cpu=float(cpu))
    if row['done']==row['total']:assert row['nodes']==K*(row['closures']-row['done'])//(K-1)
    return row

def check():
    sys.path.insert(0,str(HERE))
    import controls
    rng=random.Random(775)
    count=0
    for K,lang,j in itertools.product((2,3),range(2),range(12)):
        B,f,s,book,_,dr=controls.material(rng,'B',lang,j,136)
        turn=[g%K for g in range(83)]
        txt=controls.P.kal(lang);alpha=W.ALPHA[lang]
        ws=[]
        for i,l in enumerate(controls.P.LENS):
            st=rng.randrange(len(txt)-150)
            letters=[alpha.index(x) for x in txt[st:st+l-f]]
            xs=controls.encode(B,f,s,book,turn,dr,letters)
            ws.append([W.C0[i],66,5][:f]+xs)
        ev=trace(ws,B,f)
        assert validate(ev,turn,book,s,dr)
        for alt in (0,1):
            row=run(ev,s,dr,K,alt,fixed=True)
            assert not row['cap'] and row['done']==0 and row['depth']==len({g for g,y,t in ev}), (row,K,lang,j,alt)
            count+=1
    save('images_controls',dict(plants=48,checks=count))

def main(K,which):
    rows=[]
    for name,w,d in packets():
        if (which=='eye')!=(name=='eye'):continue
        for i,f,s in SETTINGS:
            key,sig=L.NAMED[i];B=d[key]
            ev=trace(w,B,f)
            dr=L.draws(sig,max(t for g,y,t in ev)+1)
            for alt in (0,1):
                row=run(ev,s,dr,K,alt,cap=65 if name=='eye' else (2 if K==2 else 1))
                print(name,i,f,s,K,alt,row,flush=True)
                rows.append(dict(packet=name,stop=i,frame=f,sampler=s,K=K,alt=alt,**row))
            save(f'images{K}_{which}',rows)
if __name__=='__main__':
    if len(sys.argv)==1:check()
    else:main(int(sys.argv[1]),sys.argv[2])
