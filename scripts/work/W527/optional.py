"""Any listed ending or intact word, chosen independently. Positive repeats before inequality."""
from main import *

def books(join):
    text=unicodedata.normalize("NFC",screen.K.read_text()).upper().splitlines()[94:23194]
    runs=[]
    for line in text:
        if line.strip().endswith(" RUNO"):
            runs.append([])
            continue
        if join:line=re.sub(r"(?<=[^\W\d_])['-](?=[^\W\d_])","",line)
        runs[-1].extend(re.findall(r"[^\W\d_]+",line))
    return runs

def options(word):
    return [(word,)]+[(word[:-len(e)],-j) for j,e in enumerate(ends,1)
                      if word.endswith(e) and len(word)-len(e)>=3]

def scan(join,sig):
    result=Counter()
    witnesses=[]
    for r,words in enumerate(books(join),1):
        ids={}
        opts=[[tuple(ids.setdefault(z,len(ids)+1) if isinstance(z,str) else z for z in tup)
               for tup in options(w)] for w in words]
        assert all(len(o)<=2 for o in opts)
        result['words']+=len(words)
        for start in range(len(words)):
            stack=[(start,())]
            while stack:
                i,t=stack.pop()
                if i==len(words):continue
                for ext in opts[i]:
                    u=t+ext
                    n=len(u)
                    if n>28:continue
                    if len(t)<=9<n and u[9]!=u[1]:continue
                    if len(t)<=15<n and u[15]!=u[2]:continue
                    if len(t)<=16<n and u[16]!=u[13]:continue
                    if len(t)<18<=n:
                        result['train']+=1
                        if pattern(u[:18])==sig[:18]:result['exact_train']+=1
                    if len(t)<=18<n and u[18]!=u[11]:continue
                    if len(t)<=19<n and u[19]!=u[2]:continue
                    if len(t)<=21<n and u[21]!=u[12]:continue
                    if len(t)<=22<n and u[22]!=u[5]:continue
                    if n==28:
                        result['full']+=1
                        if pattern(u)==sig:
                            result['exact']+=1
                            if forecasts(u):result['qualified']+=1
                        if len(witnesses)<10:witnesses.append([r,start,[j for j,v in enumerate(u) if v<0]])
                    else:stack.append((i+1,u))
    return dict(counts=result,examples=witnesses)

if __name__=='__main__':
    t=time.monotonic()
    sig=tuple(screen.inputs()[1][2]['core_signature'])
    data={name:scan(join,sig) for join,name in enumerate(('plain','join'))}
    data['seconds']=time.monotonic()-t
    print(data)
    (out/'optional.json').write_text(json.dumps(data,indent=2)+'\n')
