"""Recheck timed fork-removal cases with redundant links on repeated clock meetings."""
from split import *
from practice import tiny

def main():
    before=time.monotonic()
    A,B=Route('turns'),Route('channel')
    stats=tiny(A,B)
    ok=controls(A,B)
    pack,names=traces()
    data=json.loads((OUT/'split.json').read_text())
    assert data['packets']==names and len(data['rows'])==len(names)*172
    rows=[]
    for j,arm,label,s,x,y in data['rows']:
        if 'cap' not in (x[0],y[0]):continue
        if max(A.cpu,B.cpu)>130:break
        ev=parts(pack[j])[arm]
        if x[0]=='cap':x=A.trial(ev,books()[label],s,limit=1)
        if y[0]=='cap':y=B.trial(ev[::-1],books()[label],s,limit=1)
        if 'cap' not in (x[0],y[0]):assert (x[0]=='yes')==(y[0]=='yes')
        rows.append([j,arm,label,s,x,y])
        if len(rows)%50==0:print(len(rows),x,y,A.cpu,B.cpu,flush=True)
    A.close();B.close()
    print(len(rows),Counter((x[0],y[0]) for j,a,l,s,x,y in rows),A.cpu,B.cpu,flush=True)
    save('recheck.json',dict(positive=ok,tiny=stats,fields=data['fields'],entry=Route.fields,
                 packets=names,rows=rows,cpu=[A.cpu,B.cpu],elapsed=time.monotonic()-before))
if __name__=='__main__':main()
