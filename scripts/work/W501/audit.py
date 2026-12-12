"""Independent extraction, source/key replay, starting eligibility certificates."""
import json, re, unicodedata
from collections import Counter, defaultdict
from pathlib import Path
from source import ARMS, BOOK, MASK, OUT, eyes, verse
from check import load_cases, stats
from oracle import positions

def ceiling(packet):
    rows = []
    for c in range(83):
        counts,relaxed,packed,actual = [],0,0,0
        for row,m in zip(packet[:4],MASK[:4]):
            k = sum(row[i:j].count(c) for i,j in m)
            counts.append(k)
            relaxed += max(k-1,0)
            caps = []
            for i,j in m:
                actual += max(row[i:j].count(c)-1,0)
                usable = j-i-int(i>0 and row[i-1]==c)-int(j<len(row) and row[j]==c)
                caps.append((usable+1)//2)
            for capacity in sorted(caps,reverse=True):
                u = min(k,capacity)
                packed += max(0,u-1)
                k -= u
            assert k==0
        assert actual<=packed<=relaxed
        rows.append((counts,actual,packed,relaxed))
    return rows

def separate(lang):
    path = Path('data/reference_texts/kalevala_'+BOOK[lang]+'.txt')
    v = []
    drop = False
    for line in path.read_text('utf-8-sig').splitlines():
        a = line.strip()
        if re.fullmatch(r'RUNE [IVXL]+\.' if lang=='EN' else r'\w+ runo',a):
            drop = lang=='EN'
            v.append([])
        elif not a or not v:
            continue
        elif a=='THE END' or a.startswith('*** END OF'):
            break
        elif drop:
            drop = False
        else:
            buf = ''
            for c in unicodedata.normalize('NFC',a.upper())+' ':
                if c.isalpha():
                    buf+=c
                elif buf:
                    v[-1].append(buf)
                    buf = ''
    assert v==verse(lang)
    return sum(v[:16],[]),sum(v[16:],[])

def marked(w,lang):
    from plants import sites
    return list(sites(w,'AEIOU' if lang=='EN' else 'AEIOUYÄÖ'))

def reconstruct(w,arm,lang,words,pairs):
    if arm=='W' and w in words:
        return str(words.index(w))
    if arm!='D':
        return w
    marks = {j for j in marked(w,lang) if w[j] in pairs}
    return ''.join(str(pairs.index(c)) if i in marks else c for i,c in enumerate(w) if i-1 not in marks)

def audit():
    atlas = json.loads(Path('results/eye_passage_context_atlas_20261029/ATLAS.json').read_text())
    assert len(atlas['rows'])==18
    from source import NAMES,L,FREE
    for b,n,z in zip(NAMES,L,FREE):
        assert z==[i for i in range(24,n) if all(b!=name or i not in range(*span)
                   for row in atlas['rows'] for name,span in zip(row['bodies'],row['coordinates']))]
    chart,packet = eyes()
    assert packet==load_cases('eye')['E',0][0]
    bounds = ceiling(packet)
    res = dict(bounds=bounds)
    for i in [1,2,3]:
        print('gap histogram',i,Counter(x[i] for x in bounds))
    print('top',[(c,x) for c,x in enumerate(bounds) if x[2]==max(z[2] for z in bounds)])
    primary,late = [stats(x,False) for x in ('plants','late')]
    cases = load_cases('plants')
    for lang,d in json.loads((OUT/'cases.json').read_text()).items():
        dev,test = separate(lang)
        words,pairs = list(d['words']),list(d['pairs'])
        assert words==sorted(Counter(dev),key=lambda w:(-d['words'].get(w,0),w))[:6]
        for counts,top6 in [(Counter(dev),d['words']),(Counter(w[j] for w in dev for j in marked(w,lang)),d['pairs'])]:
            assert list(top6.items())==sorted(counts.items(),key=lambda x:(-x[1],x[0]))[:6]
        for arm in ARMS:
            name = lang+arm
            metrics = Counter()
            for i,key in enumerate(d['cases']):
                packet,mask,n = cases[name,i]
                assert mask==MASK and n==999
                r = key['order']
                assert sorted(r)==list(range(83))
                ordinary = {x:key['letters'][j%len(key['letters'])] for j,x in enumerate(r[7:])}
                assigned = defaultdict(list)
                for x in r[7:]:
                    assigned[ordinary[x]].append(x)
                cursor = Counter()
                for row,s in zip(packet,key['b' if arm=='D' else 'a']):
                    raw = ''.join(reconstruct(w,arm,lang,words,pairs) for w in test[s:s+136])[:len(row)]
                    assert len(raw)==len(row) and row[0]!=66
                    assert all(x!=y for x,y in zip(row,row[1:]))
                    actual = ''
                    for j,x in enumerate(row):
                        if x in ordinary:
                            c = ordinary[x]
                            assert x==assigned[c][cursor[c]%len(assigned[c])]
                            cursor[c]+=1
                        elif x==r[6]:
                            assert j and row[j-1] in r[:6]
                            c = str(r.index(row[j-1]))
                        else:
                            c = str(r.index(x))
                        actual+=c
                    if arm=='R':
                        src = ''.join(reconstruct(w,'W',lang,words,pairs) for w in test[s:s+136])[:len(row)]
                        assert Counter(filter(str.isdigit,src))==Counter(filter(str.isdigit,actual))
                        assert all(a.isdigit() or a==b for a,b in zip(actual,raw))
                    else:
                        assert actual==raw
                assert sum(map(len,positions(packet,r[:7])))==key['t']
                b = ceiling(packet)
                metrics['any_start']+=max(x[1] for x in b)>=6
                metrics['possible_start']+=max(x[2] for x in b)>=6
                metrics['dedicated_start']+=max(b[c][1] for c in r[:6])>=6
                for a,prefix in [(primary,'main'),(late,'late')]:
                    z = a[name][i]
                    p = z['picked']
                    count = len(set(p)&set(r[:6]))
                    metrics[prefix+'_overlap']+=count
                    metrics[prefix+'_full']+=count==6
                    metrics[prefix+'_call_overlap']+=count*z['call']
                    metrics[prefix+'_first']+=int(bool(p) and p[0] in r[:6])
            res[name]=dict(metrics)
            print(name,dict(metrics))
    (OUT/'audit.json').write_text(json.dumps(res)+'\n')

if __name__=='__main__':
    audit()
