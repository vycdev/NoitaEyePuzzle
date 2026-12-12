"""Fresh re-encoding and exact oracle DP. No prior results or answers imported."""
from run import (plants,LANG,ARMS,rng,draw,OUT,observed,vowel_set,dump)
from transfer import cohort,corpus
from exchange import strata,tail,expectation,convolve
from collections import Counter
import audit
from time import perf_counter
import hashlib,json


def oracle(rows,k,key,lang):
    d = {0:1}
    v = 0
    for p,sites,rank,bits in strata(rows,k,key,vowel_set(key,lang)):
        r = sum(rows[p][i]==rank for i in sites)
        dp = [Counter() for _ in range(r+1)]
        dp[0][0] = 1
        for i,b in zip(sites,bits):
            v += (rows[p][i]==rank)*b
            for j in reversed(range(r)):
                for h,x in dp[j].items():
                    dp[j+1][h+b] += x
        d = convolve(d,dp[-1])
    return d,v


def checksum(b):
    return hashlib.sha256(b).hexdigest()


def rebuild(lang,info,entries):
    group = dict(stats=info,trials=[m for m,p in entries])
    for name,a,rows,k in audit.rebuild({lang:group},plants.L):
        i = int(name[2:])
        assert rows==entries[i][1][ARMS.index(a)]


if __name__=='__main__':
    start = perf_counter()
    info_all = {}
    packets = {}
    primary = json.loads((OUT/'primary.json').read_text())
    exchange = json.loads((OUT/'exchange.json').read_text())
    for lang in LANG:
        info,src = plants.source(lang)
        packets[lang] = []
        for part in ['train','blind']:
            entries = [draw(lang,part,i,src,info['top'],Counter()) for i in range(64)]
            rebuild(lang,info,entries)
            order = [(a,rows) for m,p in entries for a,rows in zip(ARMS,p)]
            rng(lang+'-'+part,'order').shuffle(order)
            if part=='train':
                packets[lang].append([(a,observed(rows)) for a,rows in order])
            else:
                packets[lang].append([(observed(rows),observed(rows,rng(lang+'-twin',j),[]))
                                     for j,(a,rows) in enumerate(order)])
                joint = {0:1}
                h = 0
                for item in exchange[lang]['cases']:
                    m,p = entries[item['i']]
                    d,v = oracle(p[0],m['reserved'],m['keys'][0],lang)
                    assert (v,expectation(d),tail(d,v))==(item['v'],item['expected'],item['p'])
                    joint = convolve(joint,d)
                    h += v
                assert [expectation(joint),tail(joint,h)]==exchange[lang]['summary']['oracle'][:2]
        top,sources = corpus(lang)
        counts = []
        for part,source,offset in zip(['train','blind'],sources,[0,len(sources[0])]):
            entries = []
            for i,m,p,_ in cohort(lang,part,source,top):
                assert min(m['offsets'])>=0 and max(m['offsets'])+max(plants.L)<=len(source)
                m['offsets'] = [x+offset for x in m['offsets']]
                entries.append((m,p))
            rebuild(lang,info,entries)
            counts.append(len(entries))
        info_all[lang] = dict(top=top,primary=128,transfer=counts,split=list(map(len,sources)))
    assert checksum(json.dumps(packets,separators=(',',':')).encode())==primary['input_sha256']
    assert checksum((OUT/'calls.json').read_bytes())==primary['calls_sha256']
    dump('carrier.json',info_all)
    print(info_all,perf_counter()-start)
