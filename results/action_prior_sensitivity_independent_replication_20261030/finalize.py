#!/usr/bin/env python3
"""Serialized, deterministic pair counters and stratified whole-replicate intervals."""
import argparse, collections, hashlib, json
import numpy as np
from scipy.stats import beta

def count(bits):
    if len(bits)!=49 or set(bits)-{'0','1'}: raise ValueError('invalid mask')
    if bits[:24]!='1'*24: raise ValueError('opening mismatch')
    suffix=bits[24:]; first=suffix.find('0')
    any13='1'*13 in suffix
    ret=first>=0 and '1'*13 in suffix[first+1:]
    exact=bits=='1'*24+'0'*4+'1'*4+'0'*4+'1'*13
    runs=[0]*25; censored=0; opportunities=0
    i=24
    while i<49:
        if bits[i]=='1': i+=1; continue
        j=i
        while j<49 and bits[j]=='0': j+=1
        if i>0 and bits[i-1]=='1':
            opportunities+=1
            if j==49: censored+=1
            else: runs[min(j-i,25)-1]+=1
        i=j
    return [int(any13),int(ret),int(exact)],runs,censored,opportunities

def cp(k,n,alpha):
    return [float(beta.ppf(alpha/2,k,n-k+1)) if k else 0.,float(beta.ppf(1-alpha/2,k+1,n-k)) if k<n else 1.]

def load(path,n,calibration=False):
    data=np.zeros((n,7,3,2,3),dtype=np.int8); spectra=np.zeros((2,7,3,2,25),dtype=np.int64); censor=np.zeros((2,7,3,2,2),dtype=np.int64); guards=np.zeros((2,7,3,2),dtype=np.int64); seen=set(); cells=['k0','k1','k2','k3','k4','fixed2','free_text']; readers=['K0','LF3','LF4']
    with open(path) as f:
        for line in f:
            z=json.loads(line); o=z['o']; raw=json.dumps(o,ensure_ascii=False,separators=(',',':'))
            if hashlib.sha256(raw.encode()).hexdigest()!=z['hash']: raise ValueError('hash')
            t=o['rep']; l=o['lang']; ci=cells.index(o['cell']); ri=readers.index(o['reader']); key=(t,ci,ri)
            if key in seen or not 0<=t<n or l!=t%2: raise ValueError('group identity')
            seen.add(key)
            for prior,(x,y) in enumerate(o['outputs']):
                if len(x)!=49 or len(y)!=49: raise ValueError('body length')
                vals,r,c,opp=count(''.join('1' if a==b else '0' for a,b in zip(x,y)))
                data[t,ci,ri,prior]=vals; spectra[l,ci,ri,prior]+=r; censor[l,ci,ri,prior]+=[c,opp];guards[l,ci,ri,prior]+=sum(o['guards'][prior])
    if len(seen)!=n*(1 if calibration else 21): raise ValueError('missing group')
    if calibration and any(ci!=2 or ri!=2 for _,ci,ri in seen): raise ValueError('calibration group')
    return data,spectra,censor,guards

def tables(data,spectra,censor,guards,seed,draws):
    n=data.shape[0]; rng=np.random.default_rng(seed); ix=[np.arange(0,n,2),np.arange(1,n,2)]; delta=data[:,:,:,1,:].astype(int)-data[:,:,:,0,:].astype(int)
    boots=[]; indexes=[]
    for _ in range(draws):
        aa=[rng.choice(i,size=len(i),replace=True) for i in ix];indexes.append([x.tolist() for x in aa]);boots.append((delta[aa[0]].mean(axis=0)+delta[aa[1]].mean(axis=0))/2)
    boots=np.array(boots); out={}
    for c,cell in enumerate(['k0','k1','k2','k3','k4','fixed2','free_text']):
      for r,reader in enumerate(['K0','LF3','LF4']):
       for e,event in enumerate(['any13','return13','mask']):
        item={}; x=data[:,c,r,:,e]
        for l,name in enumerate(['EN','FI']):
            q=x[ix[l]]; item[name]={'counts':q.sum(axis=0).tolist(),'n':len(q),'cp95':[cp(int(q[:,j].sum()),len(q),.05) for j in range(2)],'cp975':[cp(int(q[:,j].sum()),len(q),.025) for j in range(2)],'paired':[[int(((q[:,0]==i)&(q[:,1]==j)).sum()) for j in (0,1)] for i in (0,1)]}
        item['balanced_cp95']=[[sum(item[z]['cp975'][p][v] for z in ('EN','FI'))/2 for v in (0,1)] for p in (0,1)]
        item['change']=float(delta[:,c,r,e].mean()); item['bootstrap95']=np.quantile(boots[:,c,r,e],[.025,.975]).tolist();out[f'{cell}/{reader}/{event}']=item
    return {'events':out,'spectra':spectra.tolist(),'censor_opportunities':censor.tolist(),'guards':guards.tolist(),'dimensions':['language EN FI','cell k0 k1 k2 k3 k4 fixed2 free_text','reader K0 LF3 LF4','prior wrong core','length 1..24 >=25']},indexes

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('input');p.add_argument('output');p.add_argument('n',type=int);p.add_argument('--seed',type=int,default=378200000);p.add_argument('--draws',type=int,default=1000);args=p.parse_args(); d,s,c,g=load(args.input,args.n); result,indices=tables(d,s,c,g,args.seed,args.draws)
    with open(args.output,'w') as f: json.dump(result,f,sort_keys=True,indent=2)
    with open(args.output+'.draws','w') as f: json.dump(indices,f,separators=(',',':'))
