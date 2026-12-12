from common import *
import time

def controls(fn):
    root='ABCDEFGHI'
    middle='JKLMNABCDEFGHIJKLMN'
    g=bytes(ord(c)-64 for c in root+middle+root)
    results={}
    for name,w in [('clean',root),('tied','ABCDXFGHI'),('free','ABCXEFGHI')]:
        obs=tally(fn,[encode([root,middle,w])],g,True)
        for c,h in obs:
            assert c[0]==c[1]==1 and c[2]==(name!='tied')
            assert c[10]==c[14]==(name=='clean')
            if name=='free': assert c[3]==0 and c[7]==1 and c[8]==0
        results[name]=[x for x,_ in obs]
    return results

if __name__=='__main__':
    start=time.monotonic()
    fn=native()
    ctl=controls(fn)
    g=eye()
    books={k:[encode(row) for row in parse(k)] for k in BOOKS}
    paths=list(BOOKS.values())+[Path('data/derived')/name for name in ('messages.json','trigrams.csv')]
    obs={k:tally(fn,v,g,True) for k,v in books.items()}
    save('observed.json',dict(fields=FIELDS,inf=INF,glyphs=list(g),controls=ctl,observed=obs,
         inputs={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}))
    print({k:[x for x,_ in v] for k,v in obs.items()},flush=True)
    null=[]
    for case in range(999):
        allrows=[]
        for lang,book in books.items():
            rand=rng('words-'+lang,case)
            shuffled=[w.copy() for w in book]
            for w in shuffled: rand.shuffle(w)
            allrows.extend(a for a,h in tally(fn,shuffled,g))
        null.append(allrows)
    score=min(x[12] for res in obs.values() for x,_ in res)
    save('words.json',dict(order=['EN letters','EN runs','FI letters','FI runs'],rows=null,
         score=score,p=(1+sum(min(x[12] for x in z)<=score for z in null))/1000,
         seconds=time.monotonic()-start))
