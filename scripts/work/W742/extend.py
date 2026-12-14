"""Symmetric or one-sided extension from each expanded short survivor."""
from common import *
from assign import Limit
from capacity import certificate
from complete import decide
from widen import all_data


def main():
    before=time.process_time()
    packets=json.loads((OUT/'widen.json').read_text())
    complete=iter(json.loads((OUT/'complete.json').read_text())['cells'])
    wires,_=inputs()
    rows=[]
    for st,r in zip(settings(),packets['cells']):
        if not r['remaining']:continue
        src=all_data(st.lang)
        limit=Limit(before+1500)
        gs=[w[st.start:st.start+64] for w in wires]
        p,q=[packet(st,g,True) for g in gs]
        for md,i,j in r['remaining']:
            status=next(complete)
            if status['status']==3:continue
            u,v=divmod(md,2)
            assert u!=v
            ans=[]
            for da,db in [(1,1),(1,0),(0,1)]:
                last=limit.nodes
                z=4;proof=None
                for d in range(45):
                    a,b=24+da*d,20+db*d
                    if max(a,b)>64:break
                    comb=p.head(a).pair(q.head(b))
                    s=src[u][i:i+a]+src[v][j:j+b]
                    assert len(s)==a+b
                    limit.visit(True)
                    z,book=decide(comb,s,limit)
                    if z!=4:
                        if z==3:proof=certificate(comb,s)
                        break
                    forward(st,book,s[:a],gs[0][:a])
                    forward(st,book,s[a:],gs[1][:b])
                ans.append(dict(direction=[da,db],at=[a,b],code=z,proof=proof,nodes=limit.nodes-last))
            rows.append(dict(cell=label(st),mode=md,starts=[i,j],word_starts=[
                    not i or src[u][i-1]==26,not j or src[v][j-1]==26],extensions=ans))
            print(rows[-1],flush=True)
    save('extend.json',dict(cpu=time.process_time()-before,cells=rows))


if __name__=='__main__':main()
