#!/usr/bin/env python3
import collections, datetime, hashlib, json, random, re, sys, time
from pathlib import Path
ROOT=Path('/Users/vycdev/code/NoitaEyePuzzle')
OUT=Path(__file__).resolve().parent
L=[98,102,117,101,136,123,118,119,113]
K=[8,16,32]
def canon(x): return json.dumps(json.loads(json.dumps(x,ensure_ascii=False)),sort_keys=True,ensure_ascii=False)
def checkpoint(stage):
    with (OUT/'CHECKPOINTS.jsonl').open('a') as f: f.write(json.dumps({'stage':stage,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()})+'\n')
def measure(bodies, minimum=8):
    index=collections.defaultdict(list); runs=[]
    for b,s in enumerate(bodies):
        for i in range(len(s)-minimum+1):
            key=s[i:i+minimum]
            for a,j in index[key]:
                if a==b or (i and j and s[i-1]==bodies[a][j-1]): continue
                n=minimum
                while i+n<len(s) and j+n<len(bodies[a]) and s[i+n]==bodies[a][j+n]: n+=1
                runs.append((a,j,b,i,n))
            index[key].append((b,i))
    coverage={}
    for k in K:
        masks=[set() for s in bodies]
        for a,i,b,j,n in runs:
            if n>=k:
                masks[a].update(range(i,i+n)); masks[b].update(range(j,j+n))
        coverage[str(k)]=sum(map(len,masks))/sum(map(len,bodies))
    if runs: longest=max(x[4] for x in runs)
    else:
        longest=0
        for k in range(minimum-1,0,-1):
            seen={}; found=False
            for b,s in enumerate(bodies):
                for i in range(len(s)-k+1):
                    key=s[i:i+k]
                    if key in seen and seen[key]!=b: found=True; break
                    seen[key]=b
                if found: break
            if found: longest=k; break
    return {'coverage':coverage,'maximal_matches':len(runs),'longest':longest,'runs':runs}
def controls():
    cases=[('three',['ABCDX','ABCDY','ZBCDZ'],3,{'runs':3,'coverage':[4,4,3]}),('none',['ABCDEFGHIJKLMNOPQRSTUVWXYZ'],2,{'runs':0,'coverage':[0]}),('full',['ABCDEF','ABCDEF'],4,{'runs':1,'coverage':[6,6]}),('plant8',['xABCDEFGHIJKLMNOPQRSTy','zABCDEFGHIJKLMNOPQRSTw'],8,{'runs':1,'coverage':[20,20]}),('plant16',['xABCDEFGHIJKLMNOPQRSTy','zABCDEFGHIJKLMNOPQRSTw'],16,{'runs':1,'coverage':[20,20]})]
    results=[]
    for name,bodies,k,expected in cases:
        r=measure(bodies,k); masks=[set() for x in bodies]
        for a,i,b,j,n in r['runs']:
            masks[a].update(range(i,i+n)); masks[b].update(range(j,j+n))
        actual={'runs':len(r['runs']),'coverage':list(map(len,masks))}
        results.append({'name':name,'expected':expected,'actual':actual,'pass':canon(expected)==canon(actual)})
    (OUT/'CONTROLS.json').write_text(json.dumps(results,indent=2)+'\n')
    if not all(x['pass'] for x in results): sys.exit('FAILED_CONTROL')
def books():
    spec=json.loads((ROOT/'results/fingerprint_catalogue_20261029/PROTOCOL.json').read_text())['source']['books']; out=[]; pins=[]
    for x in spec:
        raw=(ROOT/x['path']).read_bytes(); h=hashlib.sha256(raw).hexdigest()
        if h!=x['sha256'] or len(raw)!=x['bytes']: raise ValueError('book pin mismatch')
        s=raw.decode('utf-8-sig'); s=re.sub(r'^.*?\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG[^\n]*\n','',s,flags=re.I|re.S); s=re.split(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG',s,flags=re.I)[0].upper()
        s=re.sub('[^A-Z]+' if x['language']=='en' else '[^A-ZÄÖÅ]+',' ',s).strip()
        out.append((x,s)); pins.append({**x,'normalized_length':len(s),'normalized_sha256':hashlib.sha256(s.encode()).hexdigest()})
    (OUT/'SOURCES.json').write_text(json.dumps(pins,indent=2)+'\n'); return out
def make(book,source,trial,seedbase):
    x,s=book; r=random.Random(seedbase+trial*100+{'U1':1,'U2':2,'U3':3}[source]+(0 if x['language']=='en' else 10))
    if source=='U2':
        p=r.randrange(len(s)-sum(L)+1); starts=[]
        for n in L: starts.append(p); p+=n
    else: starts=[r.randrange(len(s)-n+1) for n in L]
    bodies=[s[p:p+n] for p,n in zip(starts,L)]
    if source=='U3':
        for group,n in [(list(range(9)),2),([3,4,5,6,7,8],5),([4,6,7,8],9),([6,7,8],20),([0,1,2],24)]:
            prefix=bodies[group[0]][:n]
            for i in group[1:]: bodies[i]=prefix+bodies[i][n:]
    return bodies,starts,r
def word_shuffle(s,r):
    parts=re.split(r'([^ ]+)',s); words=parts[1::2]; r.shuffle(words); parts[1::2]=words; return ''.join(parts)
def row(book,source,trial,seedbase,nulls):
    bodies,starts,r=make(book,source,trial,seedbase)
    def m(b):
        d=measure(b); del d['runs']; return d
    result={'book':book[0]['book'],'language':book[0]['language'],'source':source,'trial':trial,'starts':starts,'natural':m(bodies)}
    if nulls:
        letter=[]; word=[]
        for s in bodies:
            a=list(s); r.shuffle(a); letter.append(''.join(a)); word.append(word_shuffle(s,r))
        assert all(sorted(a)==sorted(b) for a,b in zip(bodies,letter))
        assert all(sorted(re.findall(r'[^ ]+',a))==sorted(re.findall(r'[^ ]+',b)) for a,b in zip(bodies,word))
        result.update(letter=m(letter),word=m(word))
    return result
def batch(bs,count,base,nulls):
    rows=[]
    for lang in ('en','fi'):
        pool=[x for x in bs if x[0]['language']==lang]
        for source in ('U1','U2','U3'):
            for t in range(count): rows.append(row(pool[t%len(pool)],source,t,base,nulls))
    return rows
def pct(v,p):
    v=sorted(v); z=(len(v)-1)*p; i=int(z); return v[i]+(v[min(i+1,len(v)-1)]-v[i])*(z-i)
def summary(rows):
    out={}
    for lang in ('en','fi'):
        for source in ('U1','U2','U3'):
            subset=[r for r in rows if r['language']==lang and r['source']==source]
            for book in ['all']+sorted({r['book'] for r in subset}):
                group=[r for r in subset if book=='all' or r['book']==book]; d={}
                for arm in ('natural','letter','word'):
                    d[arm]={}
                    for key in ('8','16','32','maximal_matches','longest'):
                        vals=[r[arm]['coverage'][key] if key in ('8','16','32') else r[arm][key] for r in group]
                        d[arm][key]={'median':pct(vals,.5),'p95':pct(vals,.95),'p99':pct(vals,.99),'nonzero_fraction':sum(v>0 for v in vals)/len(vals)}
                out[f'{lang}/{source}/{book}']={'n':len(group),'arms':d}
    return out
def write(path,obj): path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__':
    checkpoint('before controls'); controls(); checkpoint('controls passed'); bs=books()
    checkpoint('before pilot'); pilot=batch(bs,32,558010000,False); write(OUT/'PILOT.json',pilot)
    power={lang:{src:sum(r['natural']['coverage']['16'] for r in pilot if r['language']==lang and r['source']==src)/32 for src in ('U1','U3')} for lang in ('en','fi')}; write(OUT/'POWER.json',power); checkpoint('pilot complete')
    if not all(v['U3']>v['U1'] for v in power.values()): sys.exit('COUNTER_INSENSITIVE')
    checkpoint('before main'); main=batch(bs,512,558100000,True); write(OUT/'generated'/'main.json',main); write(OUT/'SUMMARY.json',summary(main)); checkpoint('main complete')
    checkpoint('before rebuild'); replaydir=OUT/'generated'/'rebuild'; replaydir.mkdir(exist_ok=False); rebuilt=[]
    selected=[main[i*len(main)//32] for i in range(32)]
    for original in selected:
        book=next(b for b in bs if b[0]['book']==original['book']); rebuilt.append(row(book,original['source'],original['trial'],558100000,True))
    write(replaydir/'rows.json',rebuilt); passed=canon(selected)==canon(rebuilt); write(OUT/'REPLAY.json',{'n':32,'selection':'32 evenly spaced main rows across all language/source arms','canonical_equal':passed}); checkpoint('rebuild complete')
    if not passed: sys.exit('rebuild mismatch')
