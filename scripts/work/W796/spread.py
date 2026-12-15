"""Follow-up 4, limit repeat contributions per glyph and vary disruptions."""
from collections import Counter
import json
import subprocess
import sys
import time
import core as c

COLS = [(q,k,f) for q in (50,100) for k in (1,2,4,8) for f in (1,3)]


def input_row(check,lang,i):
    rand = c.rng('spread',check,lang,i)
    tx,_,_ = c.W.plaintext(rand,lang,'N')
    A = len(c.W.TEXT[lang][1])
    retries = 0
    while True:
        S = rand.sample(c.I,83)
        bank = c.m.Banks(S,A)
        if bank.total:
            break
        retries+=1
    R = bank.draw(rand)
    tab = set(R)
    inv = c.m.H.inv(S)
    fields = [bytes([A,check]),b''.join(map(bytes,tx)),bytes(S),bytes(R+[83]*(83-A))]
    declined = 0
    for q in (50,100):
        on = [rand.randrange(100)<q for _ in R]
        for k in (1,2,4,8):
            for r,active in zip(R,on):
                match = c.I
                if active:
                    while True:
                        match = c.I.copy()
                        chosen = rand.sample(c.I,2*k)
                        for x,y in zip(chosen[::2],chosen[1::2]):
                            match[x],match[y] = y,x
                        if match[inv[r]] not in tab and match[S[r]] not in tab:
                            break
                        declined+=1
                    assert sum(match[x]!=x for x in c.I)==2*k
                fields.append(bytes(match))
    return b''.join(fields),retries,declined


def generate():
    tic = time.monotonic()
    p = subprocess.Popen([str(c.TMP/'spread')],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    retry = declined = 0
    summaries = []
    for lang in ['EN','FI']:
        refs,own,fixed = [[Counter() for _ in COLS] for _ in range(3)]
        for check,n in [(False,9999),(True,1000)]:
            for i in range(n):
                b,r,d = input_row(check,lang,i)
                retry += r
                declined += d
                p.stdin.write(b)
                p.stdin.flush()
                vals = list(map(int,p.stdout.readline().split()))
                assert len(vals)==len(COLS)*(1+check)
                if check:
                    for cn,x in zip(fixed,vals[1::2]):
                        cn[x]+=1
                    vals = vals[::2]
                for cn,x in zip(own if check else refs,vals):
                    cn[x]+=1
                if (i+1)%1000==0:
                    print(lang,check,i+1,round(time.monotonic()-tic,2),flush=True)
        for col,ref,val,alt in zip(COLS,refs,own,fixed):
            summaries.append([lang,*col,sorted(ref.items()),sorted(val.items()),sorted(alt.items())])
    p.stdin.close()
    assert p.wait()==0
    c.m.dump('spread.json',dict(laws=summaries,retries=retry,declined=declined))
    print(len(summaries),retry,declined,time.monotonic()-tic)


def measure(rows):
    by = Counter()
    for row in rows:
        for i in range(25,len(row)-13):
            for k in range(2,14):
                if row[i]==row[i+k]:
                    by[row[i]]+=(-1)**k
    answer = sum(max(-2,min(2,n)) for n in by.values())
    # Independent magnitude threshold representation of the clipping function.
    v = [sum((-1)**(j-i) for r in rows for i in range(25,len(r)-13) if r[i]==x
             for j in range(i+2,i+14) if r[j]==x) for x in c.I]
    assert answer==sum((n>=u)-(n<=-u) for n in v for u in (1,2))
    return answer


def evaluate():
    x = json.loads((c.OUT/'spread.json').read_text())
    inputs = [measure(rows) for _,rows,_ in c.batch()]
    stat = measure(c.m.scalar.load_trigrams())
    assert inputs==[stat]*16
    print('spread',stat)
    out = []
    for k in (1,2,4,8):
        laws = [r for r in x['laws'] if r[2]==k]
        assert len(laws)==8
        worst = 0
        cut = []
        own = fixed = 0
        for *_,ref,a,b in laws:
            assert sum(n for v,n in ref)==9999 and sum(n for v,n in a)==sum(n for v,n in b)==1000
            worst = max(worst,1+sum(n for v,n in ref if v<=stat))
            cut.append(sorted(Counter(dict(ref)).elements())[24])
            own+=sum(n for v,n in a if v<cut[-1])
            fixed+=sum(n for v,n in b if v<cut[-1])
        all_own = sum(n for r in laws for v,n in r[-2] if v<min(cut))
        all_fixed = sum(n for r in laws for v,n in r[-1] if v<min(cut))
        out.append([k,worst,min(cut),max(cut),own,fixed,all_own,all_fixed])
        print(out[-1])
    c.m.dump('spread_summary.json',dict(stat=stat,rows=out))


if __name__=='__main__':
    {'generate':generate,'evaluate':evaluate}[sys.argv[1]]()
