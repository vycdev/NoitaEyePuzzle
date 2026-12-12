"""Check whether any E3 and W3 period choices can share 30 sites."""
from period import word
from screen import OUT, eyes, json, piles, plant, solve, time, verify
import subprocess


def candidates(pair,cap):
    data = [2,cap,3]
    for row in pair:
        data.extend([len(row),*row])
    proc = subprocess.run(['generated/work_W539/pair'],input=' '.join(map(str,data))+'\n',
                          text=True,capture_output=True,check=True)
    by_panel = [[],[]]
    for line in proc.stdout.splitlines():
        if line.startswith('-1 '):
            total = int(line.split()[1])
            break
        i,p,w,low,high = map(int,line.split())
        mask = low+(high<<64)
        by_panel[i].append((mask,word(p,w)))
        if i==1:
            by_panel[i].append((int(f'{mask:083b}'[::-1],2),word(p,((1<<p)-1)^w)))
    for i,options in enumerate(by_panel):
        if cap<=4:
            brute = []
            for p in range(1,cap+1):
                for v in range(1-i,1<<p,2-i):
                    w = word(p,v)
                    mask = {a for a,b,_,t,j in piles([pair[i]],w) if j>=0}
                    if len(mask)<=30:
                        brute.append((sum(1<<j for j in mask),w))
            assert sorted(brute)==sorted(options)
    return by_panel,total


def solve_pair(pair,cap):
    (east,west),total = candidates(pair,cap)
    # Index W choices by membership of each position. Track which W choices
    # use at most j positions not present in the chosen E mask.
    transposed = [bytearray((len(west)+7)//8) for _ in range(83)]
    for i,(sites,_) in enumerate(west):
        while sites:
            bit = sites & -sites
            transposed[bit.bit_length()-1][i//8] |= 1<<(i%8)
            sites ^= bit
    index = [int.from_bytes(b,'little') for b in transposed]
    hits = full = 0
    for m,u in east:
        keep = [(1<<len(west))-1]*(31-bin(m).count('1'))
        for j,s in enumerate(index):
            if m>>j&1:
                continue
            for k in range(len(keep)-1,0,-1):
                keep[k] &= ~s|keep[k-1]
            keep[0] &= ~s
            if not keep[-1]:
                break
        subset = keep[-1]
        while subset:
            bit = subset & -subset
            n,v = west[bit.bit_length()-1]
            assert bin(n|m).count('1')<=30
            hits += 1
            ds = [(a,b,i,t,j) for i,w in enumerate((u,v))
                  for a,b,_,t,j in piles([pair[i]],w)]
            sol = solve(ds)
            verify(ds,sol)
            full += sol['complete']<=30
            subset ^= bit
    assert hits==total
    summary = dict(cap=cap,descriptions=[len(east),len(west)],
                   distinct=[len({m for m,w in bank}) for bank in (east,west)],
                   pairs=len(east)*len(west),hits=hits,full=full)
    print(summary,flush=True)
    return summary


if __name__=='__main__':
    start = time.perf_counter()
    controls = []
    for k,w in [(27,'FBF'),(30,'FFBB')]:
        packet,_ = plant(k,w,0)
        control = solve_pair(packet[4:6],4)
        assert control['full']>0
        controls.append(control)
    result = solve_pair(eyes()[4:6],24)
    (OUT/'pair.json').write_text(json.dumps(dict(seconds=time.perf_counter()-start,
                                    controls=controls,result=result))+'\n')
