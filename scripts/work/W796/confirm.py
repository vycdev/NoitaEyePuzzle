"""Reproduce all 16 single-exchange conditional ranks with confirm.cpp."""
from spread import input_row
import core as c
from fractions import Fraction
import csv
import json
import subprocess
import time

tic = time.monotonic()
rows = list(csv.DictReader((c.OUT/'mixture.tsv').open(),delimiter='\t'))
obs = json.loads((c.OUT/'average.json').read_text())
val = [Fraction(x,obs['den'][i%3]) for i,x in enumerate(obs['nums'])]
targets = max(x for i,x in enumerate(val) if i%3!=2),max(val[2::3])
p = subprocess.Popen([str(c.TMP/'confirm')],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
count=0
for lang in ('EN','FI'):
    keys = [(q,f,b) for q in (50,100) for f in (1,3) for b in (0,1)]
    draws = []
    for phase,n in [('ref',4999),('validation',500)]:
        collected = {k:[] for k in keys}
        i = 0
        while min(map(len,collected.values()))<n:
            packet,_,_ = input_row(i%200==0,lang,'conditionalMean-'+phase+'-'+str(i))
            p.stdin.write(packet)
            p.stdin.flush()
            v = list(map(int,p.stdout.readline().split()))
            assert len(v)==12
            for j,(q,f,b) in enumerate(keys):
                flags,x,y = v[3*(j//2):3*(j//2)+3]
                if (flags>>b)&1 and len(collected[q,f,b])<n:
                    collected[q,f,b].append((x,y))
            i+=1
            if i%5000==0:
                print(lang,i,round(time.monotonic()-tic,2),flush=True)
        draws.append(collected)
    for k in keys:
        q,f,b=k
        r, = [r for r in rows if r['lang']==lang and int(r['q'])==q and int(r['k'])==1 and
              int(r['frame'])==f and int(r['B'])==b]
        for j,h in enumerate(('full','late')):
            data = sorted(x[j] for x in draws[0][k])
            den = obs['den'][2 if j else int(f==3)]
            rank = 1+sum(Fraction(x,den)<=targets[j] for x in data)
            rejects = sum(x[j]<data[11] for x in draws[1][k])
            expected = [int(r[h+'_'+field]) for field in ('rank','reject','min','cut','median')]
            assert expected==[rank,rejects,data[0],data[11],data[2499]]
            count+=1
p.stdin.close()
assert p.wait()==0
print('confirmed',count,round(time.monotonic()-tic,3))
