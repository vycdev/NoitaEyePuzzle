"""Recompute sampled menus from independent transition offsets and evaluate sealed scores."""
from array import array
from collections import defaultdict
import json
import math
from pathlib import Path
import random
import re
import sys
import time

# Avoid shadowing the local replay module with W363's replay.
from replay import rebuild,Replay,pct
from dependence import G,R,BASE,LAWS,NC,NE,pin,rng,save,HERE


class Independent:
    def __init__(self,rows,k):
        self.depth = k-1
        self.positions = []
        self.after = defaultdict(list)
        self.starts = defaultdict(list)
        for row in rows:
            words = row.split()
            for h,w in enumerate(words):
                self.positions.append((words,h))
                self.starts[w].append((words,h))
                if h>=self.depth:
                    self.after[' '.join(words[h-self.depth:h])].append(w)

    def complete(self,r,stop,prefix=None):
        text = ''
        history = []
        if prefix:
            text,last = prefix
            history = last.split()
            if len(history)<self.depth:
                choices = self.starts[last]
                words,h = choices[r.randrange(len(choices))]
                if h+1<len(words):
                    history.append(words[h+1])
                    text += ' '+words[h+1]
                else:
                    history.clear()
        while len(text)<stop:
            choices = self.after.get(' '.join(history))
            if choices:
                x = choices[r.randrange(len(choices))]
                history = (history+[x])[-self.depth:]
                text += ' '+x
            else:
                words,h = self.positions[r.randrange(len(self.positions))]
                history = [words[h]]
                text += (' ' if text else '')+words[h]
                if len(text)<stop and self.depth==2 and h+1<len(words):
                    text += ' '+words[h+1]
                    history.append(words[h+1])
        return text,' '.join(history)

    def make(self,r,branch):
        prefix = self.complete(r,770) if branch else None
        return [self.complete(r,1027,prefix)[0][:1027] for _ in range(100)]


def perm_results(counts,seed):
    # Uniformly permuting a binary column is sampling its positive rows.
    expectation = 1-math.prod((NE-c)/NE for c in counts)
    r = rng(BASE,'regroup',seed)
    data = []
    for _ in range(1000):
        called = set()
        for c in counts:
            if c==NE:
                called = set(range(NE))
                break
            if c>NE//2:
                called.update(set(range(NE))-set(r.sample(range(NE),NE-c)))
            elif c:
                called.update(r.sample(range(NE),c))
            if len(called)==NE:
                break
        data.append(len(called)/NE)
    # Bounded MC cross-check, not an extra significance test.
    sd = (sum((x-expectation)**2 for x in data)/len(data))**.5
    assert abs(sum(data)/1000-expectation)<=max(1e-10,7*sd/math.sqrt(1000))
    return dict(exact=expectation,mc=sum(data)/1000,
                band=[pct(data,.025),pct(data,.975)])


def pvalue(x):
    # One-sided exact tail evaluated as an integer / 32**NE.
    return sum(math.comb(NE,h)*31**(NE-h) for h in range(x,NE+1))/32**NE


def summarize(cell,law,scores,cut,key):
    true = wrong = null = ind = solo = text = 0
    cols = [0]*100
    for v,eq,priority in scores:
        mx = max(v[:100])
        null += mx>cut
        solo += v[100]>cut
        for j,s in enumerate(v[:100]):
            cols[j] += s>cut
        mix = v[1:]
        winner = max(range(1,101),key=lambda j:(v[j],priority[j]))
        call = v[winner]>cut
        true += int(call and winner==100)
        wrong += int(call and winner!=100)
        text += int(call and eq[winner]==eq[100])
        # Second route from all pairwise defeats and independent indicators.
        peak = max(mix)
        winners = [j for j in range(1,101) if v[j]==peak]
        assert winner==max(winners,key=priority.__getitem__)
        assert call==any(z>cut for z in mix)
        assert (mx>cut)==(sum(z>cut for z in v[:100])>0)
        ind += sum(z>cut for z in v[:100])
    assert sum(cols)==ind
    shuffle = perm_results(cols,(cell,law,key))
    result = dict(threshold=cut,individual=ind/(NE*100),passP=solo,calls=null,
                  mixedCorrect=true,mixedWrong=wrong,abstain=NE-true-wrong,
                  matches=text,regroup=shuffle,difference=null/NE-shuffle['exact'])
    if key=='independent':
        result['bonferroni'] = min(1.,12*pvalue(null))
    return result


def process(cell):
    tic = time.monotonic()
    lang,k = cell[:2],int(cell[2])
    rows = rebuild(lang)
    model = Replay(rows[:20],27 if lang=='EN' else 30)
    test = rows[30:]
    pool = Independent(test,k)
    starts = [(i,m.start()) for i,s in enumerate(test)
              for m in re.finditer(r'(?<!\S)\S',s) if m.start()+1027<=len(s)]
    bank = array('d',(G/(cell+'.bin')).read_bytes())
    assert pin(G/(cell+'.bin'))==json.loads((R/(cell+'.json')).read_text())['pin']
    backup = {}
    err = 0.
    replayed = 0
    results = {}
    for stage,n in [('cal',NC),('eval',NE)]:
        path = G/(cell+'_'+stage+'.bin')
        seal = json.loads((R/(cell+'_'+stage+'.json')).read_text())
        assert pin(path)==seal['pin'] and pin(HERE/'dependence.py')==seal['code']
        with path.open('rb') as f:
            for law in LAWS:
                data = []
                cal = []
                hits = 0
                for i in range(n):
                    size = 100+int(stage=='eval')
                    v = array('d',f.read(size*8))
                    assert len(v)==size
                    if stage=='eval':
                        eq = f.read(size)
                        assert len(eq)==size
                        hits += size-1-len(set(eq)) # corrected for P below
                    a = list(range(size))
                    random.Random(':'.join(map(str,('W490',BASE,cell,law,stage,i,'perm')))).shuffle(a)
                    inverse = sorted(range(size),key=a.__getitem__)
                    scores = [v[j] for j in inverse]
                    if stage=='eval':
                        classes = [eq[j] for j in inverse]
                        hits += int(classes[-1] not in classes[:-1])
                        priority = list(range(101))
                        rng(BASE,cell,law,i,'ties').shuffle(priority)
                        data.append((scores,classes,priority))
                    else:
                        cal.append(max(scores))
                    if i%128==0 or i==n-1:
                        h,b = rng(BASE,cell,stage,i,'root').choice(starts)
                        walk = Independent([test[h]],k) if law=='Rune' else pool
                        xs = walk.make(rng(BASE,cell,law,stage,i,'chains'),law=='Branch')
                        if stage=='eval':
                            xs.append(test[h][b:b+1027])
                            assert all(xs[a[eq[t]]]==xs[a[t]] for t in range(size))
                            assert len(set(eq))==len(set(xs))
                        err = max(err,max(abs(model.score(x)-s) for x,s in zip(xs,scores)))
                        assert err<1e-12
                        replayed += len(xs)
                if stage=='cal':
                    limits = seal[law]['cuts']
                    original = json.loads((R/'freeze.json').read_text())[lang]['floor']
                    assert limits['original']==original
                    assert limits['matched']==sorted(cal,reverse=True)[15]
                    assert limits['single']==bank[-6250]
                    j = math.floor(-math.expm1(math.log1p(-1/32)/100)*200001)
                    assert limits['independent']==bank[-j]
                    backup[law] = limits
                else:
                    assert hits==seal[law]['duplicates']
                    results[law] = {key:summarize(cell,law,data,x,key)
                                    for key,x in backup[law].items()}
                    print(cell,law,round(time.monotonic()-tic,2),flush=True)
            assert not f.read(1)
    results['maxError'] = err
    results['replayed'] = replayed
    save(R/(cell+'_risk.json'),results)


if __name__=='__main__':
    for c in sys.argv[1:]:
        process(c)
