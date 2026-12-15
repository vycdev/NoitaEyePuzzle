"""Anonymous reuse categories. The scanner receives no passage offsets."""
import subprocess
import sys
import json
import time
from prepare import inputs, reset, rng, GEN, save


def generate():
    g,decks = inputs()
    tables = (GEN/'tables').read_bytes()
    rand = rng('schedule')
    with (GEN/'schedule_plants').open('wb') as f:
        for i in range(48):
            lang = i%2
            n = 30 if lang else 27
            book = (GEN/('FI' if lang else 'EN')).read_bytes()
            rev,b,frame = i//2%2,i//4%2,1+2*(i//8%2)
            w = rand.randrange(167)
            bits = [rand.randrange(2) for _ in range(83)]
            slots = rand.sample(range(1,82),n-1)+[82]
            rand.shuffle(slots)
            d = reset(decks[b],g[0][:frame])
            out = bytearray(g[0][:frame])
            length = 99-frame
            start = rand.randrange(len(book)+1-length)
            if frame==3 and i>=40:
                start = len(book)-length
            for c in book[start:start+length]:
                r = slots[c]
                out.append(d[r])
                offset = (82*w+(82-r if rev else r-1))*82
                q = tables[offset:offset+82]
                tail = d[1:r]+d[:1]+d[r+1:]
                new = bytearray(82)
                for x,y in enumerate(q):
                    if bits[r]:
                        new[y] = tail[x]
                    else:
                        new[x] = tail[y]
                d = d[r:r+1]+new
            assert len(out)==99
            f.write(bytes([w,rev,b,frame,lang])+decks[b]+out)


def parse(lines):
    records,tests = [],[]
    for line in lines:
        if not line[0].isdigit():
            tests.append(line.strip())
            continue
        pid,a,b,calls,verified,*data = line.split()
        assert len(data)==132
        row = dict(packet=int(pid),cumulative=[float(a),float(b)],calls=int(calls),
                   replayed=int(verified))
        for i,label in enumerate(('c1_EN','c1_FI','c3_EN','c3_FI')):
            hist = list(map(int,data[i*33:i*33+33]))
            assert sum(hist)==668
            row[label] = {str(k):n for k,n in enumerate(hist) if n}
        records.append(row)
    assert len(records)==17
    return dict(tests=tests,records=records)


if __name__=='__main__':
    if sys.argv[1:]==['--collect']:
        # Initial calculation: forward replay was added as a separate audit.
        from prepare import OUT
        previous = json.loads((OUT/'schedule.json').read_text())
        result = parse((GEN/'schedule_verified.log').read_text().splitlines())
        assert previous['tests']==result['tests']
        for before,checked in zip(previous['records'],result['records']):
            assert before['packet']==checked['packet'] and before['calls']==checked['calls']
            for name in ('c1_EN','c1_FI','c3_EN','c3_FI'):
                assert before[name]==checked[name]
            checked['cumulative']=[x+y for x,y in zip(before['cumulative'],checked['cumulative'])]
        result['original_elapsed_before_replay']=previous['elapsed']
    else:
        generate()
        start = time.monotonic()
        result = parse(subprocess.check_output(['./schedule'],cwd=GEN,text=True).splitlines())
        result['elapsed'] = time.monotonic()-start
    print(result['tests'],result['records'][-2:])
    save('schedule',result)
