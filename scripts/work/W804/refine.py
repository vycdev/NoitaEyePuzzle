"""New root order, unchanged equations. Revisit only incomplete suffix decisions."""
import json
from time import process_time,monotonic
from collections import Counter
import model as M
import practice,repeated,robust
from decision import process,decide


def controls(proc):
    small=practice.tiny(proc)
    pos=[]
    for cid in M.IDS:
        for mode in ('literal','supplied','free'):
            c,w,js,r,H,k=repeated.build(cid,mode)
            pos.append(repeated.evaluate(proc,c,w,(js,r,H,k)))
    verse=practice.practice(proc,['refine'])
    return dict(small=small,repeat=pos,verse=verse)


if __name__=='__main__':
    M.prepare()
    t,w=process_time(),monotonic()
    report={}
    with process('fast') as proc:
        report['controls']=controls(proc)
        M.save('refine',report)
        previous=json.loads((M.OUT/'robust.json').read_text())
        packets=list(M.packets(M.prepare(True)))
        for key,xx in [('nulls',packets[:-1]),('eyes',packets[-1:])]:
            start=process_time()
            a=b=0
            todo=[(name,packet,decks,row) for name,packet,decks in xx
                  for row in previous['packets'][name] if row['F']=='UNKNOWN']
            stats=[]
            for j,(name,packet,decks,row) in enumerate(todo):
                c=M.I.cell(row['cid'],decks)
                old,edges,rev,skip=robust.reduce(c,packet)
                assert all(row[k]==v for k,v in old.items())
                limits=(180,180) if key=='eyes' else tuple(max(0,(37-(process_time()-start)-x)/(len(todo)-j)) for x in (a,b))
                status,sol=decide(proc,30,edges,rev,limits)
                a+=status['a']
                b+=status['b']
                if sol is not None:
                    robust.verify(c,packet,sol,skip)
                stats.append(dict(packet=name,cid=row['cid'],**status))
                if key=='eyes':
                    print(stats[-1],flush=True)
            print(key,Counter(r['F'] for r in stats),a,b,flush=True)
            report[key]=dict(cases=stats,search=a,replay=b,common=process_time()-start)
            report.update(wall=monotonic()-w,python=process_time()-t)
            M.save('refine',report)
