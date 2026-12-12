"""Reconcile the archived scores, rankings, readings and physical coordinates."""
import json
import random
import hashlib
import time
from screen import data, A, B, OUT, score, forward
from audit import inverse, KEY, run

start = time.perf_counter()
raw,chart,rows = data()
assert A==__import__('audit').A and KEY==B
assert chart==list(range(83))
primary,labels,extra = [json.loads((OUT/(k+'.json')).read_text()) for k in ('screen','labels','position')]
messages = json.load(open('data/derived/messages.json'))['messages']
for arm,result in enumerate(primary['eyes']+extra['eyes']):
    for i,name in enumerate(('east1','west1','east2','west2','east3','west3','east4','west4','east5')):
        text = result['text'][i]
        j = result['arm']
        if arm<6:
            wire = forward(text,j)
        else:
            nofeedback = forward(text,j-1)
            position = 0
            wire = []
            for x in nofeedback:
                position += KEY.index(A[x])
                wire.append(A.index(KEY[position%83]))
        source = messages[name]['rows']
        restored = [[None]*len(line) for line in source]
        for t,v in enumerate([raw[i][0],66]+wire):
            r = messages[name]['trigrams'][t]['coordinates']
            for row,col in reversed(r):
                assert restored[row][col] is None
                restored[row][col] = v%5
                v //= 5
            assert not v
        assert source==restored
assert len({tuple(r['text']) for r in primary['eyes']+extra['eyes']})==9
for mode,receipt in [('labels',labels),('N',primary)]:
    peaks = []
    for case in range(1,200):
        rng = random.Random(int(hashlib.sha256(f'W513|{mode}|{case}'.encode()).hexdigest(),16))
        if mode=='labels':
            key = [c for c in chart if c!=66]
            rng.shuffle(key)
            key.insert(66,66)
            packet = [[key[x] for x in c] for c in rows]
            for arm in range(6):
                readings = [inverse(c,arm) for c in packet]
                assert [forward(text,arm) for text in readings]==packet
                assert score(readings)[0]==receipt['null'][case-1][arm]
        else:
            from screen import shuffled
            packet = list(shuffled(rows,66,case))
        for ix,arm in enumerate((1,3,5)):
            # Strip previous keyed index from the input before applying zero feedback.
            texts = []
            for row in packet:
                fixed = []
                z = 0
                for c in row:
                    y = KEY.index(A[c])
                    fixed.append(A.index(KEY[(y-z)%83]))
                    z = y
                texts.append(inverse(fixed,arm-1))
            assert run(texts)[0]==extra[mode]['null'][case-1][ix]
        peaks.append(receipt['null'][case-1]+extra[mode]['null'][case-1])
    for n in (6,9):
        x,i,j = max((x,-case,-a) for case,row in enumerate(peaks,1) for a,x in enumerate(row[:n]))
        target = receipt['best'] if -j<6 else extra[mode]['best_new']
        assert (x,-i,(-j if -j<6 else 2*(-j-6)+1))==(target['n'],target['case'],target['arm'])
        assert sum(max(row[:n])>=18 for row in peaks)==(receipt if n==6 else extra[mode])['tail']
print('verified',time.perf_counter()-start)
