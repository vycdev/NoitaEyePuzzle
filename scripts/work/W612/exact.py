from propose import *
def decide(q,target,limit):
    c=certs[str(q)]
    g=np.empty(n,dtype='int64')
    assert price(c['v'],g)[0]<=0
    rem=c['price']-(target-1)*scale
    ix=np.flatnonzero(g<=rem)
    a=columns(ix)
    text=f'{q} {len(ix)} {rem} {limit}\n'+''.join(
         f'{i} {r[5]} {g[i]} '+" ".join(map(str,r[:5]))+'\n' for i,r in zip(ix,a))
    status,nodes,*ids=subprocess.check_output([bulk/'exact'],input=text.encode()).decode().split()
    print(q,target,len(ix),status,nodes,flush=True)
    hit=witness(q,list(map(int,ids))) if status=='yes' else None
    if hit:assert hit['score']>=target
    return dict(q=q,target=target,remaining=rem,rows=len(ix),status=status,nodes=int(nodes),hit=hit)
if __name__=='__main__':
    t=time.monotonic()
    out=[]
    for q in range(4,15):
        ws=json.loads((OUT/'proposals.json').read_text())
        high=certs[str(q)]['upper']
        low=ws.get(str(q),{}).get('score',0)
        while high>low:
            if high<certs[str(q)]['upper']-5:break
            r=decide(q,high,60 if q==4 else 20)
            out.append(r)
            save('exact',out)
            if r['status']!='no':break
            high-=1
    print(time.monotonic()-t)
