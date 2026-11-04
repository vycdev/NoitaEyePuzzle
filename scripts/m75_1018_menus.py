"""Read-only projection of the requested frozen public opening menus."""
from m75_1018_common import *
LANE3=Path('/Users/vycdev/code/NoitaEyePuzzle-lane3')
SHAPES={'O151':OPEN,'O133':[22,22,22,3,7,3,18,18,18]}
def project(e,A,shape):
    if shape not in SHAPES:return None
    ps=e['prefixes'];ns=SHAPES[shape]
    if any(p is None or len(p)<n for p,n in zip(ps,ns)):return None
    try:return[[ABC[A].index(c)for c in p[:n]]for p,n in zip(ps,ns)]
    except ValueError:return None
def compatible(k):
    for b,c,f in TREE:
        for t in range(min(f,len(k[b]),len(k[c]))):
            if k[b][t]!=k[c][t]:return False
        if f<len(k[b])and f<len(k[c])and k[b][f]==k[c][f]:return False
    return True
def build(A,shape):
    sources=[];real=[];d2=[];excluded=collections.Counter()
    def add(path,origin,expected=None,filter_fn=None,alphabet_key=False):
        path=Path(path);assert path.exists(),path
        if expected:assert sha(path)==expected,(path,'frozen menu mismatch')
        data=read(path);sources.append(dict(path=str(path),sha256=sha(path),origin=origin))
        raw=data['alphabets'][str(A)]if alphabet_key else data['real']
        for entry in raw:
            if filter_fn and not filter_fn(entry):continue
            k=project(entry,A,shape)
            if k is None:excluded[origin]+=1;continue
            if not compatible(k):excluded[origin+'_known_tree_incompatible']+=1;continue
            real.append(dict(known=k,labels=[dict(origin=origin,id=entry['id'],kind='real')]))
        if not alphabet_key:
            for entry in data.get('D2',[]):
                k=project(entry,A,shape)
                if k is not None:d2.append(dict(known=k,labels=[dict(origin=origin,id=entry['id'],kind='D2')]))
    p=ROOT/'results/form_templates_20261102/generated/MENU.json'
    add(p,'944',alphabet_key=True)
    info=read(ROOT/'results/marathon72_1002_20261104/MENU1002.json')
    h=next(x['menu_sha256']for x in info['arms']if x['A']==27)
    add(LANE3/'results/marathon72_1002_20261104/generated/menu_A27.json','1002_EN_R0',h,lambda e:e.get('representation')=='R0')
    for arm in read(ROOT/'results/finnish_natural_1004_20261104/MENU1004.json')['arms']:
        if arm['A']!=A or arm.get('model')!='M61_A4':continue
        add(LANE3/'results/finnish_natural_1004_20261104/generated'/f'menu_{arm["arm"]}.json','1004_'+arm['arm'],arm['menu_sha256'])
    for m in read(ROOT/'results/marathon74_1012_20261104/MENU_FREEZE1012.json')['menus']:
        if m['A']==A:add(ROOT/'results/marathon74_1012_20261104/generated'/f'menu_{m["family"]}_A{A}.json','1012_'+m['family'],m['sha256'])
    groups={}
    for e in real:
        key=canon(e['known'])
        if key in groups:groups[key]['labels']+=e['labels']
        else:groups[key]=e
    reals=list(groups.values());rng=random.Random(1018500000+A);seen=set(groups)
    decoys=[]
    for i,e in enumerate(reals):
        letters=list(range(A-1));rng.shuffle(letters);mapping=letters+[A-1]
        k=[[mapping[a]for a in row]for row in e['known']];key=canon(k)
        if key in seen:excluded['D1_alias']+=1;continue
        seen.add(key);decoys.append(dict(known=k,labels=[dict(origin='1018_D1',id=i,kind='D1')]))
    chosen=[]
    for e in d2:
        key=canon(e['known'])
        if key in seen:continue
        seen.add(key);chosen.append(e)
        if len(chosen)>=math.ceil(len(reals)/10):break
    assert len(chosen)>=math.ceil(len(reals)/10),('FROZEN_D2_MENU_SHORTAGE',A,shape,len(chosen),len(reals))
    es=[]
    for i,e in enumerate(reals+decoys+chosen):es.append(dict(rank=i,**e))
    path=G/f'MENU_{shape}_A{A}_1018.json';write(path,es)
    return dict(A=A,shape=shape,real=len(reals),D1=len(decoys),D2=len(chosen),total=len(es),path=str(path.relative_to(ROOT)),sha256=sha(path),sources=sources,excluded=dict(excluded),scope='Only full requested shapes; no invented continuation for shorter944 guesses; no hidden source/body guesses. Distinct literal arrays, all origin labels retained. SparseD133 has no opening-menu projection.')
if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser();ap.add_argument('shape',choices=['O133','O151']);ap.add_argument('A',type=int);a=ap.parse_args();write(R/f'MENU_{a.shape}_A{a.A}_1018.json',build(a.A,a.shape))
