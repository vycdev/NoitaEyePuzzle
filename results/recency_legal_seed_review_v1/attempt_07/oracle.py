import math

def scalar_violations(bodies, mapping):
    out=[]
    for bi, body in enumerate(bodies):
        last={}
        for pos, label in enumerate(body):
            color=mapping[label]
            if color in last and last[color][0] == label:
                out.append((bi,last[color][1],pos,label))
            last[color]=(label,pos)
    return out

def scalar_legal(bodies, mapping):
    return not scalar_violations(bodies,mapping)

def logadd(a,b):
    if a == -math.inf: return b
    if b == -math.inf: return a
    m=max(a,b)
    return m+math.log1p(math.exp(min(a,b)-m))

def scalar_model(alphabet, records, words):
    A=len(alphabet); unigrams=[0]*A; followers={}
    for tokens,count in records:
        if len(tokens)==1: unigrams[tokens[0]]=count
        else: followers.setdefault(tuple(tokens[:-1]),[0]*A)[tokens[-1]] += count
    total=sum(unigrams); base=tuple((x+0.5)/(total+0.5*A) for x in unigrams)
    cache={}
    def dist(hist):
        hist=tuple(hist[-5:])
        if hist in cache: return cache[hist]
        if not hist: result=base
        else:
            low=dist(hist[1:]); row=followers.get(hist)
            if row is None: result=low
            else:
                n=sum(x for x in row if x>0); t=sum(x>0 for x in row)
                result=low if n==0 else tuple((row[c]+t*low[c])/(n+t) for c in range(A))
        cache[hist]=result
        return result
    word_probs={tuple(w):q for w,q in words}
    return dist,word_probs

def scalar_text_score(ids, dist, word_probs):
    n=len(ids); dp=[-math.inf]*(n+1); dp[0]=0.0; half=math.log(0.5)
    for i in range(n):
        if dp[i] == -math.inf: continue
        charp=dist(ids[max(0,i-5):i])[ids[i]]
        dp[i+1]=logadd(dp[i+1],dp[i]+half+math.log(charp))
        for word,q in word_probs.items():
            j=i+len(word)
            if j<=n and tuple(ids[i:j])==word:
                dp[j]=logadd(dp[j],dp[i]+half+math.log(q))
    return dp[n]

def scalar_channel(bodies,mapping):
    sizes={}
    for c in mapping: sizes[c]=sizes.get(c,0)+1
    score=0.0
    for body in bodies:
        last={}
        for q in body:
            c=mapping[q]
            if last.get(c)==q:return -math.inf
            den=sizes[c]-(1 if c in last else 0)
            score-=math.log(den);last[c]=q
    return score
