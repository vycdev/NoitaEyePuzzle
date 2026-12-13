import time,subprocess,json
import replay
import link as c
start=time.monotonic()
rows=replay.read()
chart=sorted(set(x for r in rows.values() for x in r))
arms=json.loads((c.OUT/'link.json').read_text())['arms']
a,b=arms[0]['tokens']
assert all(replay.prefix(a[26:31]+b[:5],x[i:i+5]+y[j:j+5])<10
           for p,x in rows.items() for q,y in rows.items() if p!=q
           for i in range(len(x)-4) for j in range(len(y)-4))
a,b=arms[1]['tokens']
types=sorted(set(tuple(v) for v in a+b))
packet=[[1+types.index(tuple(v)) for v in t] for t in (a,b)]
packet+=[[i for i,w in enumerate(words) for j in range(0,len(w),2)] for words in c.source()]
packet+=[[1+chart.index(x) for x in r] for r in rows.values()]
raw='\n'.join(' '.join(map(str,[len(d)]+d)) for d in packet)
result=subprocess.check_output(['generated/work_W621/short_check'],input=raw.encode()).decode().splitlines()
print(result,time.monotonic()-start,flush=True)
d=json.loads((c.OUT/'shorten.json').read_text())['arms'][1]
assert int(result[0].split()[0])==d['anchors']
for key,line in zip(['crop','word','all'],result[1:]):
    fields=line.split()
    assert dict(zip(fields[::2],map(int,fields[1::2])))==d[key]['hist']
