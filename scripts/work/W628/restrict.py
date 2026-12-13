from joint_bound import *

def valid(parts,blocked):
    for p in parts:
        if all(not all(any(m&b==b for m in p) for b in key) for key in blocked):
            yield p

def run(frame):
    f=Family(frame)
    parts=list(options(f.groups))
    bans={}
    start=time.perf_counter()
    for m in sorted(f.groups,key=lambda m:(size(m),m)):
        if size(m)<2 or any(b[0]&m==b[0] for b in bans):continue
        z=f.solve([m])
        if z:bans[m,]=z
        print(frame,m,bool(z),round(time.perf_counter()-start,1),flush=True)
        (TMP/f'{frame}_bans.json').write_text(json.dumps({str(b[0]):w for b,w in bans.items()}))
    keep=list(valid(parts,bans))
    print(frame,Counter(map(len,keep)),keep[:4])

if __name__=='__main__':run(sys.argv[1])
