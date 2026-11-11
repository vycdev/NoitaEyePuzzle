"""Blind trimming of detected copy ties; no hidden letters enter a rule."""
from tt1311_pipeline import *

def trim(row,rule):
    base=geometry()['S3']['fixed_background']
    if row.get('historical_unresolved') or row.get('unresolved'):
        return partition(L,base)
    ws=row['windows'];core=row['core_labels'];holes=set(map(tuple,row['selected_edits']))
    edges=[]
    for w in ws:
        if w['n']<rule.get('min_length',0):continue
        if rule.get('drop_punctured_window') and any(
            (b==w['i'] and w['s']<=t<w['s']+w['n']) or
            (b==w['j'] and w['t']<=t<w['t']+w['n']) for b,t in holes):continue
        margin=rule['trim']
        for k in range(margin,w['n']-margin):
            a=(w['i'],w['s']+k);b=(w['j'],w['t']+k)
            if core[OFF[a[0]]+a[1]]!=core[OFF[b[0]]+b[1]]:continue
            # One independent support group per body-pair/alignment, so
            # nested or overlapping detector hits do not double the support.
            group=(w['i'],w['j'],w['t']-w['s'])
            edges.append((a,b,group))
    groups=partition(L,base+[[a,b] for a,b,g in edges])
    if rule.get('redundant_alignment'):
        v=labels(groups)
        for excluded in sorted({g for a,b,g in edges}):
            other=partition(L,base+[[a,b] for a,b,g in edges if g!=excluded])
            v=meet(v,labels(other))
        groups=from_labels(v)
    if rule.get('max_copy_class'):
        # Keep mandatory background. Cap only additional merged components.
        small=[g for g in groups if len(g)<=rule['max_copy_class']]
        groups=partition(L,base+edges_of(small))
    return groups

def eye_row():
    br=geometry()['S3']
    return dict(windows=br['windows'],selected_edits=br['edit_cells'],
        core_labels=labels(read(ROOT/'results/tiecore_1310_20261111/TIE_CORE.json')['classes']))
