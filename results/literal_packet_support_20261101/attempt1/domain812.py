"""Canonical tape enumeration following the contract's proved local reduction."""
from itertools import product,permutations
from recipes812 import history

def enumerate_histories(p):
    domains=[list(permutations(range(p['alphabet']),len(f['children']))) for f in p['forks']]
    base_values=range(p['alphabet']) if p['id'].startswith('B') else [0]
    for forks in product(*domains):
        for background in base_values:
            for m in p['motifs']:
                for word in m['words']:
                    for starts in product(*(g['starts'] for g in m['groups'])):
                        for cs in product(*(e['children'] for e in p['edits'])):
                            for ws in product(*(e['words'] for e in p['edits'])):
                                h=history(p);h['forks']=[list(f) for f in forks]
                                if p['id'].startswith('B'):h['base'][2]=background
                                h['motif_size']=m['size'];h['motif_word']=word[:];h['starts']=list(starts)
                                h['edits']=[{'child':c,'word':w[:]} for c,w in zip(cs,ws)]
                                yield h

def mutate(x,mutation):
    y=[r[:] for r in x]
    if mutation:y[mutation['body']][mutation['site']]=mutation['value']
    return y
