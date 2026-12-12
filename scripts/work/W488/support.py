"""Translation-invariant plaintext support certificates, no primer estimation."""
import json
import subprocess
import time
from collections import defaultdict
from screen import MENU, OUT, data, verses, decode, h, ABC


def sets(packet,arm,late,repeat):
    key,s,b = arm
    m = len(key)
    groups = defaultdict(set)
    for c in packet:
        p = decode(c,'A'*m,s,b)
        for t in range(max(3*m if late else 0,m if b=='C' else 0),len(c)):
            letter = key[t%m] if repeat else t%m
            parity = (t//m)%2 if s==1 else 0
            groups[(letter,parity) if b!='C' else ('C',0)].add(p[t])
    return groups


def relative(packet,arm,late,repeat):
    # Compare each strand to its own zero input, using the literal recurrence
    # on observed data. Within a group subtract any one observed reference.
    k,s,b = arm
    m = len(k)
    cells = defaultdict(list)
    for row in packet:
        plain = h.strands(row,*arm)
        for i,ch in enumerate(k):
            for g,t in enumerate(range(i,len(row),m)):
                if late and g<3 or b=='C' and not g:
                    continue
                tag = ('C',0) if b=='C' else (ch if repeat else i, g%2 if s>0 else 0)
                cells[tag].append(ABC.index(plain[t]))
    return {tag:{(v-r[0])%83 for v in r} for tag,r in cells.items()}


def holes(groups,ids):
    if ids[0]<0:
        return max(map(len,groups))
    U = set(range(83))
    a,b,c = [U-groups[i] for i in ids]
    bs,cs = [[{(x-d)%83 for x in holes} for d in range(83)] for holes in [b,c]]
    return 83-max(len((a&y)&z) for y in bs for z in cs)


def main():
    start = time.perf_counter()
    jobs = []
    feed = []
    for source in [v[:900] for v in verses()]+[None]:
        for arm in MENU:
            packet = [h.encrypt(source,*arm)] if source else data()[2]
            for late in [False,True]:
                for repeat in [False,True]:
                    groups = sets(packet,arm,late,repeat)
                    ref = relative(packet,arm,late,repeat)
                    assert groups.keys()==ref.keys()
                    for k,g in groups.items():
                        assert any({(v-d)%83 for v in g}==ref[k] for d in g)
                    feed.append(str(len(groups)))
                    feed.extend(''.join('1' if v in g else '0' for v in range(83))
                                for g in groups.values())
                    jobs.append((source,arm,late,repeat,list(groups),[ref[k] for k in groups]))
    lines = subprocess.check_output(['generated/work_W488/unions'],
                                    input='\n'.join(feed)+'\n',text=True).splitlines()
    assert len(lines)==len(jobs)
    receipt = []
    for line,(source,arm,late,repeat,keys,ref) in zip(lines,jobs):
        bound,*ids = map(int,line.split())
        single = max(map(len,ref))
        assert bound==holes(ref,ids)
        if source:
            assert bound<=len(set(source))
        else:
            receipt.append(dict(arm=arm,late=late,repeat=repeat,single=single,bound=bound,
                                witness=[keys[i] for i in ids if i>=0]))
    (OUT/'support.json').write_text(json.dumps(receipt)+'\n')
    for j in range(0,len(receipt),4):
        print(receipt[j]['arm'],[(x['single'],x['bound']) for x in receipt[j:j+4]])
    print('seconds',time.perf_counter()-start)


if __name__=='__main__':
    main()
