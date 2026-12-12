"""Run from root. No truth files. Generate in memory and seal before evaluation."""
from pathlib import Path
import hashlib
import json
import random
import subprocess
import sys
from collections import Counter
from time import perf_counter
from solve import ARMS, features, fit

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'W459'))
import plants
from screen import FREE, MID
OUT = Path('results/work/W484')
LANG = ['EN','FI']


def rng(arm,case):
    return random.Random(int.from_bytes(hashlib.sha256(
        f'W484|{arm}|{case}'.encode()).digest(),'big'))


def dump(name,obj):
    data = json.dumps(obj,separators=(',',':'),sort_keys=True).encode()
    (OUT/name).write_bytes(data)
    return hashlib.sha256(data).hexdigest()


def draw(lang,split,i,src,top,reject,randomized=False):
    gen = rng(lang+'-'+split,i)
    for _ in range(128):
        r = plants.draw(gen,src,top,randomized)
        if isinstance(r,str):
            reject[r] += 1
        else:
            return r
    raise RuntimeError(('cap',lang,split,i))


def observed(rows,gen=None,tries=None,free=FREE,mid=MID):
    freq = [0]*83
    triples = []
    for row,indices,centers in zip(rows,free,mid):
        for i in indices:
            freq[row[i]] += 1
        y = [row[i] for i in centers]
        sides = []
        for step in [-1,1]:
            col = [row[i+step] for i in centers]
            if gen:
                for j in range(10000):
                    gen.shuffle(col)
                    if all(a!=b for a,b in zip(col,y)):
                        tries.append(j+1)
                        break
                else:
                    raise RuntimeError('twin cap')
            sides.append(col)
        triples.extend(zip(sides[0],y,sides[1]))
    return freq,triples


def vowel_set(key,lang):
    return {i for c in ('aeiouyäö' if lang=='FI' else 'aeiou') for i in key.get(c,[])}


def build():
    packets,truth,stats = {},{},{}
    for lang in LANG:
        info,src = plants.source(lang)
        packets[lang],truth[lang],stats[lang] = [],[],{}
        for split in ['train','blind']:
            reject = Counter()
            ids = []
            tries = []
            for i in range(64):
                meta,panels = draw(lang,split,i,src,info['top'],reject)
                for a,rows,key in zip(ARMS,panels,meta['keys']):
                    ids.append((i,a,rows,meta['reserved'],key))
            rng(lang+'-'+split,'order').shuffle(ids)
            truth[lang].append(ids)
            if split=='train':
                packets[lang].append([(a,observed(rows)) for _,a,rows,_,_ in ids])
            else:
                packets[lang].append([(observed(rows),observed(rows,rng(lang+'-twin',j),tries))
                                      for j,(_,_,rows,_,_) in enumerate(ids)])
            stats[lang][split] = [reject,max(tries,default=0),sum(tries)]
    return packets,truth,stats


def evaluate(lang,packets,truth,calls):
    import replay
    tr,te = packets
    train,test = truth
    matrices = {name:[[0]*3 for _ in ARMS] for name in
                ['full','support','twin','signs','vowels']}
    exposure = {a:Counter() for a in ARMS}
    oracles = [fit([(a,features(obs,k,vowel_set(key,lang) if v else None))
                   for (_,a,_,k,key),(_,obs) in zip(train,tr)]) for v in [False,True]]
    replay.check(lang,packets,truth,calls,oracles)
    rows_out = []
    for j,((i,a,rows,k,key),(obs,twin)) in enumerate(zip(test,te)):
        v = vowel_set(key,lang)
        predictions = calls[str(j)]+[f(features(obs,k,opt)) for f,opt in zip(oracles,[None,v])]
        for mat,b in zip(matrices.values(),predictions):
            mat[ARMS.index(a)][ARMS.index(b)] += 1
        n = Counter(y for x,y,z in obs[1] if y in k)
        counts = [n[r] for r in k]
        e = exposure[a]
        e['intact'] += sum(counts)
        e['any'] += int(bool(n))
        e['bothV'] += sum(x in v and z in v and y in k for x,y,z in obs[1])
        e['eligible'] += any(2<=m<=8 for m in counts)
        e['eligibleRanks'] += sum(2<=m<=8 for m in counts)
        e['eligibleSites'] += sum(m for m in counts if 2<=m<=8)
        e['noDirectHit'] += predictions[0]=='D' and not any(2<=m<=8 for m in counts)
        rows_out.append([i,a,''.join(predictions),counts])
    return dict(matrix=matrices,exposure=exposure,cases=rows_out)


if __name__=='__main__':
    start = perf_counter()
    packets,truth,stats = build()
    body = json.dumps(packets,separators=(',',':')).encode()
    output = subprocess.check_output([sys.executable,'-BI',str(HERE/'solve.py')],input=body)
    calls = json.loads(output)
    seal = dump('calls.json',calls)
    print('sealed',seal,flush=True)
    receipt = dict(input_sha256=hashlib.sha256(body).hexdigest(),calls_sha256=seal,
                   draws=stats,geometry=[list(map(len,x)) for x in [FREE,MID]])
    for lang in LANG:
        r = evaluate(lang,packets[lang],truth[lang],calls[lang])
        receipt[lang] = r
        print(lang,r['matrix'],r['exposure'],stats[lang])
    dump('primary.json',receipt)
    print(perf_counter()-start)
