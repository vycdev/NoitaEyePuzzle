"""Acceptance projection, retaining whole injection and edit-word variables."""
from itertools import product,permutations
from fractions import Fraction
from math import factorial,prod
from schema812 import validate,PAIRS

def classify(p,strict_fault=False):
    validate(p);safe=[];bad=[]
    for f,e in zip(p['forks'],p['edits']):
        good=[];obstructions=[]
        for c in e['children']:
            hits=[]
            for gi,g in enumerate(p['forks']):
                delta=g['at']-f['at']
                reaches=(0<delta<p['block_length']) if strict_fault else (0<delta<=p['block_length'])
                if reaches and set(g['group']).issubset(f['children'][c]):
                    hits.append({'descendant':gi,'coordinate':g['at'],'pair':sorted([g['children'][0][0],g['children'][1][0]])})
            if hits:obstructions.append({'child':c,'hits':hits})
            else:good.append(c)
        safe.append(good);bad.append(obstructions)
    z=prod((Fraction(len(s),len(e['children'])) for s,e in zip(safe,p['edits'])),start=Fraction(1))
    return {'safe':safe,'obstructions':bad,'Z':str(z)}

def complete(p,children=None):
    return {'base':[0]*max(p['lengths']),
      'forks':[list(range(len(f['children']))) for f in p['forks']],
      'noise':[{'on':False,'value':None} for _ in p['noise_sites']],
      'motif_size':p['motifs'][0]['size'],'motif_word':p['motifs'][0]['words'][0],
      'starts':[g['starts'][0] for g in p['motifs'][0]['groups']],
      'edits':[{'child':(children[k] if children is not None else e['children'][0]),'word':e['words'][0]} for k,e in enumerate(p['edits'])]}

def assignments(p,d):
    a=p['alphabet'];ins=[list(permutations(range(a),len(f['children']))) for f in p['forks']]
    es=[[(c,w) for c in e['children'] for w in e['words']] for e in p['edits']]
    for bs in product(range(a),repeat=len(d['base'])):
        for ii in product(*ins):
            for ee in product(*es):
                h=complete(p)
                for t,v in zip(d['base'],bs):h['base'][t]=v
                h['forks']=[list(v) for v in ii]
                h['edits']=[{'child':c,'word':w} for c,w in ee]
                yield h,Fraction(1,d['assignments'])

def prefix_cells(p,h):
    """Symbolic last writers at ALL tested cells; forward write replacement."""
    tested=set()
    for (i,j),t in zip(PAIRS,p['prefix']):
        for k in range(t+(t<min(p['lengths'][i],p['lengths'][j]))):tested.update(((i,k),(j,k)))
    cells={(i,k):['base',k] for i,k in tested}
    for fi,f in enumerate(p['forks']):
        for ci,ch in enumerate(f['children']):
            for i in ch:
                if (i,f['at']) in cells:cells[i,f['at']]=['fork',fi,ci]
    for fi,(f,e) in enumerate(zip(p['forks'],h['edits'])):
        for off in range(p['block_length']):
            k=f['at']+1+off
            for i in f['children'][e['child']]:
                if (i,k) in cells:cells[i,k]=['edit',fi,off]
    def value(v):
        if v[0]=='base':return h['base'][v[1]]
        if v[0]=='fork':return h['forks'][v[1]][v[2]]
        return h['edits'][v[1]]['word'][v[2]]
    good=True
    for (i,j),t in zip(PAIRS,p['prefix']):
        good &= all(value(cells[i,k])==value(cells[j,k]) for k in range(t))
        if t<min(p['lengths'][i],p['lengths'][j]):good &= value(cells[i,t])!=value(cells[j,t])
    return bool(good),[[i,k,cells[i,k]] for i,k in sorted(cells)]

def preedit_base_coordinates(p):
    out=set()
    for (i,j),t in zip(PAIRS,p['prefix']):
        for k in range(t+(t<min(p['lengths'][i],p['lengths'][j]))):
            for body in (i,j):
                if not any(f['at']==k and body in f['group'] for f in p['forks']):out.add(k)
    return sorted(out)
