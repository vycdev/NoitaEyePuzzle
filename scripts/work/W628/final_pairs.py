"""Include even the singleton W3 panel in the two remaining payload relaxations."""
from joint_bound import *
if __name__=='__main__':
    f=Family('payload')
    path=TMP/'payload_sets.json'
    bans=json.loads(path.read_text())
    for part in [[65,18,260,136,32],[129,18,260,72,32]]:
        start=time.perf_counter()
        z=f.solve(part)
        print(part,bool(z),time.perf_counter()-start,flush=True)
        if z:
            bans[','.join(map(str,part))]=z
            path.write_text(json.dumps(bans))
