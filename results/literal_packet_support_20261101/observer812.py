"""Fresh literal forward tape observer, not used by constraint member/validator."""
from schema812 import validate,exact_tree,output_valid

def observe(p,h,accept=True):
    validate(p)
    q=[list(h['base'][:n]) for n in p['lengths']]
    for f,values in zip(p['forks'],h['forks']):
        for child,v in zip(f['children'],values):
            for i in child:q[i][f['at']]=v
    for (i,t),event in zip(p['noise_sites'],h['noise']):
        if event['on']:q[i][t]=event['value']
    motif=next(m for m in p['motifs'] if m['size']==h['motif_size'])
    copies=[]
    for g,s in zip(motif['groups'],h['starts']):
        copies.extend([(g['body'],s),(g['body'],s+g['offset'])])
    for c in p['copy_order']:
        i,s=copies[c]
        q[i][s:s+len(h['motif_word'])]=h['motif_word']
    preedit=[r[:] for r in q]
    for f,e in zip(p['forks'],h['edits']):
        for i in f['children'][e['child']]:
            s=f['at']+1;q[i][s:s+len(e['word'])]=e['word']
    accepted=output_valid(p,q) and exact_tree(q)==p['prefix']
    return {'output':q,'accepted':accepted,'preedit':preedit}
