"""Same prefix screen on remaining comparisons, skip the expensive search
on settings eliminated by the 56-size relaxation. No confirmed cell regraded."""
from prefix import *


def fits(ev,parts,mode):
    # For each rank, sort same-h clock conflicts once. For each panel pair
    # retain exactly those sizes having no cross-family contradiction.
    regular={}
    all_bits=(1<<56)-1
    allowed=[[all_bits for _ in range(7)] for _ in range(82)]
    share={(j,k):[i for i,p in enumerate(parts) if p[j]==p[k]] for j in range(9) for k in range(9)}
    for r,x,s,k in ev:
        seen=regular.setdefault((r,x%16),set())
        for t,j in seen:
            if t==s:continue
            bits=1
            for m in range(2,57):
                shift=(P//2)*mode
                if ((m-mode)*s+shift)//P==((m-mode)*t+shift)//P:bits|=1<<(m-1)
            for i in share[j,k]:allowed[r][i]&=bits
        seen.add((s,k))
    out=[]
    for group in zip(*allowed):
        sizes=sorted(v.bit_length() for v in group)
        i=0
        lo=0
        while i<82:
            i+=sizes[i]
            lo+=1
        out.append(lo)
    return out


def main():
    before=cpu()
    existing=json.load((OUT/'prefix.json').open())
    parts=existing['partitions']
    supplemental={}
    for pid,d,msgs in packets():
        if pid in existing['packets']:continue
        start=cpu()
        known={}
        lookup={}
        for i,rule,mode in MENU:
            base,stop=PAIRS[i]
            B=d[base]
            tr=trace(B,rule,msgs)
            if tr is None:continue
            name=label((i,rule,mode))
            known[name]=fits(split_events(tr,stop),list(parts.values()),mode)
            lookup[name]=(B,rule,mode,stop,tr,msgs)
        results={}
        for j,(route,part) in enumerate(parts.items()):
            stats={}
            for A in c.WIDTHS:
                active=sorted((row[j],k) for k,row in known.items() if row[j]<=A)
                rejected=c.Counter(capacity=len(known)-len(active))
                witness=None
                # A verified success is sufficient. Keep unresolved cells if
                # all the first candidates fail, with no expensive deepening.
                for v,k in active[:4]:
                    answer,tab=deferred([solve_split(lookup[k],part,A)],16,9,100000,100,prog='wide_defer')[0]
                    if tab is not None:
                        confirm(lookup[k],part,tab)
                        witness=k
                        break
                    if answer[4]==0:rejected['wide_defer']+=1
                status=1 if witness else 0 if sum(rejected.values())==len(known) else -1
                stats[A]=[status,len(known),dict(rejected),witness]
            results[route]=stats
        supplemental[pid]=dict(cpu=cpu()-start,results=results)
        print(pid,round(cpu()-start,3),[tuple(v[0] for v in stats.values()) for stats in results.values()],flush=True)
        save('prefix_more',dict(packets=supplemental))
        if cpu()-before>20:break


if __name__=='__main__':main()
