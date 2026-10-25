"""Independent source, alignment, and inference-feature audit on exact allowlists."""
from collections import Counter
import itertools
import math
import random
import sys

import related_text_models_20261025 as R
from related_text_models_20261025 import np,ROOT,OUT,GEN,get,put,guard,stamp,sha,A

def sources():
    guard('independently reconstruct both pinned public corpora and natural trees')
    rows=[]
    for lang in ['en','fi']:
        alpha,text,meta=A.corpus(lang);actual=R.json.loads((ROOT/f'results/anomaly_scan_20261025/generated/CORPUS_{lang}.json').read_bytes());tree,counts=A.natural_tree(text)
        assert actual['alphabet']==alpha and actual['text']==text
        assert actual['tree']==tree
        assert sha(text.encode())==meta['normalized_sha256']==actual['metadata']['normalized_sha256']
        rows.append(dict(language=lang,raw_source=meta,tree_counts=counts,normalized_text_and_full_tree_equal=True,derived_source_sha256=sha((ROOT/f'results/anomaly_scan_20261025/generated/CORPUS_{lang}.json').read_bytes())))
    put('SOURCE_VERIFICATION.json',dict(status='PASS',created_utc=stamp(),rows=rows))
    print(R.json.dumps(get('SOURCE_VERIFICATION.json')))

def admissibility():
    guard('apply existing endpoint-rank capacity exclusion; zero new target trials')
    p='results/tier1_keyword_deck_20261010/INTERPRETATION.md';b=(ROOT/p).read_bytes()
    put('HARD_CONSTRAINTS.json',dict(created_utc=stamp(),source=dict(path=p,bytes=len(b),sha256=sha(b)),known_lower_bound_body16=56,known_lower_bound_full_original=59,scope='A repeated emitted card under endpoint insertion has rank equal to the number of distinct intervening cards (or its reflection). The known body16 subset forces56 distinct ranks independent of initial deck/header. Our c1 framing includes that subset. Thus one static rank per EN27/FI30 letter is impossible.',inadmissible_sampled_laws=['recency_broad','recency_far'],rank1_disposition='Statistically close diagnostic proxy only; cannot be an Eye encoder under these plaintext alphabets. Do not average its edit predictions into admissible content inference.',admissible_selected_ranks=[2,3,4],other_recency_scope='Disjoint-pool depth-one selectors are a different model, not excluded by this endpoint-rank theorem; their actual predictive result is retained.',historical_exclusion_reused=True,new_exclusion_trials=0,no_key_fit=True,original_key_gate_credit_or_change=0,correction='The earlier anomaly scan and initial numeric ranking did not enforce this known hard constraint. Their numerical distances are preserved; they supply no support for an admissible fixed-rank MTF cipher.'))
    print(R.json.dumps(get('HARD_CONSTRAINTS.json')))

def align(x,y):
    n=len(x);m=len(y);d=[[0]*(m+1) for _ in range(n+1)]
    for i in range(n+1):d[i][0]=i
    for j in range(m+1):d[0][j]=j
    for i in range(1,n+1):
        for j in range(1,m+1):d[i][j]=min(d[i-1][j-1]+(x[i-1]!=y[j-1]),d[i-1][j]+1,d[i][j-1]+1)
    endpoints=[(d[a][b],-(a+b),-a,a,b) for a,b in [(n,b) for b in range(m+1)]+[(a,m) for a in range(n+1)]]
    best=min(endpoints);cost,i,j=best[0],best[3],best[4]
    mapping=[-1]*n;kind=[5]*n;gap=[0]*(n+1);endi=i;endj=j
    while i or j:
        if i and j and d[i][j]==d[i-1][j-1]+(x[i-1]!=y[j-1]):i-=1;j-=1;mapping[i]=j;kind[i]=int(x[i]!=y[j])
        elif i and d[i][j]==d[i-1][j]+1:i-=1;kind[i]=2
        else:j-=1;gap[i]+=1
    size=[0]*n
    for k,group in itertools.groupby(range(n),lambda a:kind[a]):
        inds=list(group)
        if k in (1,2):
            for a in inds:size[a]=min(17,len(inds))
    offset=[];last=0
    for t in range(n):
        if mapping[t]>=0:last=mapping[t]-t
        offset.append(last)
        if gap[t]:kind[t]=3 if kind[t]==0 else 5 if kind[t]==5 else 4;size[t]=min(17,max(size[t],gap[t]))
    return dict(kind=kind,mapping=mapping,gap=gap,size=size,offset=offset,cost=cost,endi=endi,endj=endj)

def features(x,y,t):
    n=len(x);m=len(y);cp=A.lcp(x,y);E=np.zeros((33,n),bool);glob=[];vals=[];local=[]
    def rounded(v):return int(math.floor(v+.5))
    for z,off in enumerate(range(-16,17)):
        for a in range(n):E[z,a]=0<=a+off<m and x[a]==y[a+off]
        for radius in [0,2,6,12]:
            inds=[a for a in range(max(0,t-radius),min(n,t+radius+1)) if 0<=a+off<m];v=rounded(100*sum(E[z,a] for a in inds)/len(inds)) if inds else 0;vals.append(v)
            if radius==6:local.append(v)
        inds=[a for a in range(cp,n) if cp<=a+off<m];glob.append(rounded(100*sum(E[z,a] for a in inds)/len(inds)) if inds else 0)
    vals+=glob;left=0;right=0
    for a in range(t,-1,-1):
        if a>=m or x[a]!=y[a]:break
        left+=1
    for a in range(t,min(n,m)):
        if x[a]!=y[a]:break
        right+=1
    prev=next((t-a for a in range(t-1,cp-1,-1) if a<m and x[a]==y[a]),0);nex=next((a-t for a in range(t+1,min(n,m)) if x[a]==y[a]),0)
    vals += [t,min(255,t-cp),n,m,max(0,min(255,m-n+128)),cp,rounded(100*t/n),left,right,prev,nex,local.index(max(local)),max(local),sorted(local,reverse=True)[1],glob.index(max(glob)),max(glob)]
    for lag in range(1,9):vals.extend([int(t>=lag and x[t]==x[t-lag])*100,int(t>=lag and t<m and y[t]==y[t-lag])*100])
    for off in range(-8,9,2):
        inds=[a for a in range(max(0,t-12),min(n,t+13)) if 0<=a+off<m];mp={};rev={};conf=0;seen=set()
        for a in inds:
            u=x[a];v=y[a+off];conf+=int((u in mp and mp[u]!=v) or (v in rev and rev[v]!=u));mp[u]=v;rev[v]=u;seen.add(u)
        vals.extend([conf,max(0,len(inds)-len(seen))])
    return [max(0,min(255,int(v))) for v in vals]

def validation():
    guard('independent known-edit labels and key-free feature replay before estimator application')
    cells=0;enc=0;posrows=0;maxerr=0.;Dp=len(get('INFERENCE_PROTOCOL.json')['features'])
    for rank in range(1,5):
        examples=get(f'generated/VALIDATION_{rank}_CHECKS.json');Y=np.fromfile(GEN/f'EDIT_{rank}_training_Y.u8',np.uint8).reshape(-1,4);X=np.fromfile(GEN/f'EDIT_{rank}_training_X.u8',np.uint8).reshape(len(Y),Dp);M=np.fromfile(GEN/f'EDIT_{rank}_training_META.u16',dtype='<u2').reshape(len(Y),4)
        for rep,row in enumerate(examples):
            pt=row['source']['plaintext'];ct=[R.encode(row['key'],p) for p in pt];assert ct==row['ciphertext'];enc+=sum(map(len,ct));v=A.oracle_features(ct)+R.extra_features(ct);err=float(np.max(np.abs(np.array(v)-row['features'])));assert err<1e-8;maxerr=max(maxerr,err);cells+=len(v)
            pairs=list(itertools.combinations(range(9),2));subset=np.flatnonzero(M[:,0]==rep);cached={}
            for ix in subset:
                _,pair,t,flip=map(int,M[ix]);i,j=pairs[pair]
                if flip:i,j=j,i
                if (i,j) not in cached:cached[i,j]=align(pt[i],pt[j])
                truth=cached[i,j];expected=[truth['kind'][t],max(0,min(34,truth['offset'][t]+17)),truth['size'][t],int(t<len(pt[j]) and pt[i][t]!=pt[j][t])]
                assert expected==Y[ix].tolist(),(rank,rep,pair,t,expected,Y[ix])
                # Every eighth sampled row independently reconstructs all215 features.
                if ix%8==0:assert features(ct[i],ct[j],t)==X[ix].tolist(),(rank,rep,pair,t)
                posrows+=1
    for p,pin in get('SCOPE.json')['historical_pins'].items():assert sha((ROOT/p).read_bytes())==pin['sha256']
    put('VALIDATION_ORACLE_AUDIT.json',dict(status='PASS',feature_cells=cells,max_absolute_error=maxerr,encoder_events=enc,edit_truth_position_rows=posrows,independent_edit_feature_rows=posrows//8,history_pins_unchanged=True,created_utc=stamp()))
    print(R.json.dumps(get('VALIDATION_ORACLE_AUDIT.json')))

if __name__=='__main__':globals()[sys.argv[1]]()
