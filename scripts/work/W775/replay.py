from common import *
import subprocess
def main():
    null='--null' in sys.argv
    src=json.loads((OUT/'arm_a.json').read_text())['rows']
    rows=[]
    for name,w,d in packets():
        if null==(name=='eye'):continue
        for key,B in d.items():
            vs=set()
            for wire in w:
                g=wire[2]
                for t,x in enumerate(wire[3:]):
                    cards=list(B);cards.remove(g)
                    a=B.index(g)%82
                    b=(a+cards.index(x))%82
                    vs.add((a,b,t))
                    g=x
            inp=''.join('%d %d %d\n'%z for z in sorted(vs))
            p=subprocess.run([GEN/'replay'],input=inp,capture_output=True,text=True,check=True)
            checks,F,R,cpu=p.stdout.splitlines()
            tested,valid=map(int,checks.split())
            for s,row in zip('FR',(F,R)):
                r,edges,nodes,extensions,depth=map(int,row.split())
                orig=next(z for z in src if z['packet']==name and z['deck']==key and z['sampler']==s)
                assert edges==orig['edges'] and valid==orig['pools'] and not orig['cap']
                rows.append(dict(deck=key,sampler=s,subsets=tested,pools=valid,edges=edges,nodes=nodes,extensions=extensions,depth=depth,both_cpu=float(cpu)))
                if null:rows[-1]["packet"]=name
                print(rows[-1],flush=True)
        save('replay_null' if null else 'replay',rows)
if __name__=='__main__':main()
