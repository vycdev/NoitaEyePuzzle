"""Finite local support bound for step 20 and five-cell cycles."""
import itertools
import json
import time
from test import ABC,B,OUT,scatter,verse
from bounds import ALLOWED
from replay import inputs
from windows import training,counts

def blocks(row,step,k,offset,width):
    # k already starts at the first included sequential character.
    # Within either clipped orbit the first included wire can be any cell.
    size = len(row)//abs(step)
    normal = [c.upper() if c.isalpha() else ' ' if c in ALLOWED[54] else '#' for c in ABC]
    done = 0
    out = []
    while done<width:
        length = min(width-done,size-offset)
        strings = []
        for j in range(len(row)):
            strings.append(''.join(normal[(row[(j+i*step)%len(row)]-k[done+i])%83]
                                   for i in range(length)))
        out.append(strings)
        offset = 0
        done += length
    return out

def forward(options,grams):
    dp = {'':0}
    for words in options:
        nxt = {}
        for word in set(words):
            # Character transitions. All fragments except the last or
            # first are full orbits, so only final fragments may be short.
            if len(word)==1:
                if len(dp)==1 and '' in dp:
                    nxt[word] = 0
                    continue
                value = max(v+int(x+word in grams) for x,v in dp.items())
                nxt[''] = max(nxt.get('',0),value)
            else:
                extra = sum(word[j:j+3] in grams for j in range(len(word)-2))
                a,b = word[0],word[:2]
                value = max(v+(x+a in grams)+(x[-1:]+b in grams) for x,v in dp.items())
                nxt[word[-2:]] = max(nxt.get(word[-2:],0),value+extra)
        dp = nxt
    return max(dp.values())

def backward(options,grams):
    # Score each triple in the block where it starts. Only the last two
    # characters of that block can use the next block.
    internal = [[sum(s[i:i+3] in grams for i in range(len(s)-2)) for s in words]
                for words in options]
    suffix = [None]*len(options)
    suffix[-1] = internal[-1]
    edges = [None]*(len(options)-1)
    for t in reversed(range(len(options)-1)):
        right = [s[:2] for s in options[t+1]]
        edges[t] = []
        suffix[t] = []
        for word,score in zip(options[t],internal[t]):
            x = word[-2:]
            weights = [(x+y[:1] in grams)+(x[-1]+y in grams) for y in right]
            edges[t].append(weights)
            suffix[t].append(score+max(v+w for v,w in zip(suffix[t+1],weights)))
    return suffix,edges,internal

def legal(target,orbit_count,dp):
    suffix,edges,internal = dp
    def visit(t,prev,used,total):
        if t==len(suffix):
            return total>=target
        for j,cap in enumerate(suffix[t]):
            mask = 1<<(j%orbit_count)
            if used&mask:
                continue
            gain = edges[t-1][prev][j] if t else 0
            if total+gain+cap>=target and visit(t+1,j,used|mask,total+gain+internal[t][j]):
                return True
        return False
    return visit(0,0,0,0)

def tiny(grams):
    for text in ['THE OLD MAN','LAULAMINEN','NEVERMORE']:
        for offset in range(3):
            row = scatter(text[:9],3,'SA')
            k = [ABC.index(c) for c in ('SA'*6)[offset:offset+7]]
            options = blocks(row,3,k,offset,7)
            relax = real = 0
            for ids in itertools.product(range(9),repeat=len(options)):
                s = ''.join(v[j] for v,j in zip(options,ids))
                score = sum(s[i:i+3] in grams for i in range(len(s)-2))
                relax = max(relax,score)
                if len({j%3 for j in ids})==len(ids):
                    real = max(real,score)
            dp = backward(options,grams)
            assert max(dp[0][0])==relax==forward(options,grams)
            assert legal(real,3,dp) and not legal(real+1,3,dp)

def main():
    start = time.perf_counter()
    grams = training()
    tiny(grams)
    for lang in ('EN','FI'):
        s = verse(lang)[:100]
        for step in (20,-20):
            row = scatter(s,step,B)
            k = [ABC.index(c) for c in (B*2)[2:42]]
            options = blocks(row,step,k,2,40)
            score = counts(s[2:42],grams)[1][0]
            dp = backward(options,grams)
            assert forward(options,grams)==max(dp[0][0])>=score>=31
            assert legal(score,20,dp)
    row = inputs()[0][3]
    assert len(row)==100
    hist = {}
    possible = tested = 0
    for step,sgn,direction in itertools.product([20,-20],[1,-1],[1,-1]):
        for p in range(len(B)):
            k = [sgn*ABC.index(c) for c in (B[::direction]*3)[p:p+40]]
            for offset in range(5):
                options = blocks(row,step,k,offset,40)
                dp = backward(options,grams)
                v = max(dp[0][0])
                assert v==forward(options,grams)
                hist[v] = hist.get(v,0)+1
                if v>=31:
                    tested += 1
                    possible += int(legal(31,20,dp))
    data = dict(hist=hist,tested=tested,possible=possible,seconds=time.perf_counter()-start)
    print(data)
    (OUT/'five.json').write_text(json.dumps(data,indent=1)+'\n')

if __name__=='__main__':
    main()
