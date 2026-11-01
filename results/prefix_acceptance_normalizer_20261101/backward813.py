"""Independent flattened enumerator/backward cells. No project/observer/study imports."""
from itertools import product,permutations,combinations
from fractions import Fraction
from math import prod

def formula(p,endpoint_fault=False):
    good=[];obs=[]
    for fi in range(len(p['forks'])):
        f=p['forks'][fi];gg=[];bb=[]
        for choice in p['edits'][fi]['children']:
            hits=[]
            for j in range(len(p['forks'])):
                g=p['forks'][j]
                if f['at']<g['at'] and (g['at']<f['at']+p['block_length'] if endpoint_fault else g['at']<=f['at']+p['block_length']):
                    if all(body in f['children'][choice] for body in g['group']):
                        hits.append({'descendant':j,'coordinate':g['at'],'pair':sorted([g['children'][0][0],g['children'][1][0]])})
            if hits:bb.append({'child':choice,'hits':hits})
            else:gg.append(choice)
        good.append(gg);obs.append(bb)
    return {'safe':good,'obstructions':obs,'Z':str(prod((Fraction(len(v),len(e['children'])) for v,e in zip(good,p['edits'])),start=Fraction(1)))}

def tape(p,cs=None):
    h={'base':[0 for _ in range(max(p['lengths']))],'forks':[], 'noise':[],
       'motif_size':p['motifs'][0]['size'],'motif_word':list(p['motifs'][0]['words'][0]),
       'starts':[p['motifs'][0]['groups'][0]['starts'][0],p['motifs'][0]['groups'][1]['starts'][0]],'edits':[]}
    for f in p['forks']:h['forks'].append(list(range(len(f['children']))))
    for site in p['noise_sites']:h['noise'].append({'on':False,'value':None})
    for k,e in enumerate(p['edits']):h['edits'].append({'child':cs[k] if cs is not None else e['children'][0],'word':list(e['words'][0])})
    return h

def enumerate_tapes(p,d):
    # One flat Cartesian product, rather than the main nested generation loops.
    domains=[list(product(range(p['alphabet']),repeat=len(d['base'])))]
    domains += [list(permutations(range(p['alphabet']),len(f['children']))) for f in p['forks']]
    domains += [[(c,list(w)) for c in e['children'] for w in e['words']] for e in p['edits']]
    for v in product(*domains):
        h=tape(p);h['base']=[dict(zip(d['base'],v[0])).get(t,0) for t in range(max(p['lengths']))]
        nf=len(p['forks']);h['forks']=[list(z) for z in v[1:1+nf]]
        h['edits']=[{'child':x[0],'word':x[1]} for x in v[1+nf:]]
        yield h,Fraction(1,d['assignments'])

def cell(p,h,i,k):
    for fi in range(len(p['forks'])-1,-1,-1):
        f=p['forks'][fi];e=h['edits'][fi];off=k-f['at']-1
        if 0<=off<p['block_length'] and i in f['children'][e['child']]:return e['word'][off],['edit',fi,off]
    m=next(m for m in p['motifs'] if m['size']==h['motif_size']);copies=[]
    for g,s in zip(m['groups'],h['starts']):copies += [(g['body'],s),(g['body'],s+g['offset'])]
    for idx in reversed(p['copy_order']):
        body,at=copies[idx]
        if i==body and 0<=k-at<m['size']:return h['motif_word'][k-at],['motif',k-at]
    for site,e in zip(p['noise_sites'],h['noise']):
        if site==[i,k] and e['on']:return e['value'],['noise',i,k]
    for fi in range(len(p['forks'])-1,-1,-1):
        f=p['forks'][fi]
        if k==f['at']:
            for ci,ch in enumerate(f['children']):
                if i in ch:return h['forks'][fi][ci],['fork',fi,ci]
    return h['base'][k],['base',k]

def observe(p,h):
    rows=[[cell(p,h,i,k)[0] for k in range(n)] for i,n in enumerate(p['lengths'])]
    cp=[]
    for i,j in combinations(range(9),2):
        k=0
        while k<min(len(rows[i]),len(rows[j])) and rows[i][k]==rows[j][k]:k+=1
        cp.append(k)
    return {'output':rows,'accepted':cp==p['prefix']}

def factors(p,h):
    cells=set();ok=True
    for (i,j),t in zip(combinations(range(9),2),p['prefix']):
        for k in range(t):
            cells.update(((i,k),(j,k)));ok &= cell(p,h,i,k)[0]==cell(p,h,j,k)[0]
        if t<min(p['lengths'][i],p['lengths'][j]):
            cells.update(((i,t),(j,t)));ok &= cell(p,h,i,t)[0]!=cell(p,h,j,t)[0]
    return bool(ok),[[i,k,cell(p,h,i,k)[1]] for i,k in sorted(cells)]
