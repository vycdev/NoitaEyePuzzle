"""Independent equality-matrix geometry audit, never reads raw Eye inputs."""
from lb1097_common import *
FORM=read(ROOT/'results/crib_rung_20261102/FORM.json')

def check(cipher):
    assert list(map(len,cipher))==L, 'body lengths'
    # A repeated block is an isomorph precisely when its full binary equality
    # matrix agrees. No encoder, canonical renamer or production grader used.
    relations=[]
    for h in FORM['passages']:
        x=cipher[h['i']][h['start']:h['end']]
        y=cipher[h['j']][h['other_start']:h['other_end']]
        relations.append(all((x[u]==x[v])==(y[u]==y[v])
                             for u in range(len(x)) for v in range(u)))
    tree=[]
    for i,j,f in FORM['tree']:
        n=0
        while n<min(len(cipher[i]),len(cipher[j])) and cipher[i][n]==cipher[j][n]: n+=1
        tree.append(n==f)
    return dict(passed=all(relations) and all(tree), relations=relations,
                relations_passed=sum(relations), tree_passed=sum(tree), tree_total=len(tree))

def equality_plan(lengths, tree, passages):
    offsets=[sum(lengths[:i]) for i in range(len(lengths))]
    par=list(range(sum(lengths)))
    def find(q):
        while par[q]!=q: par[q]=par[par[q]]; q=par[q]
        return q
    def join(x,y):
        x,y=find(x),find(y); par[max(x,y)]=min(x,y)
    for i,j,f in tree:
        for t in range(f): join(offsets[i]+t,offsets[j]+t)
    for h in passages:
        for t in range(h['length']): join(offsets[h['i']]+h['start']+t,offsets[h['j']]+h['other_start']+t)
    groups={}
    for q in range(len(par)): groups.setdefault(find(q),[]).append(q)
    return list(groups.values())

def input_plan(p):
    return equality_plan(list(map(len,p['cipher'])),p.get('tree',[]),p.get('passages',[]))

def validate_input(p, expected=None):
    assert len(p['crib'])==len(p['cipher'])
    assert list(map(len,p['crib']))==list(map(len,p['cipher']))
    groups=input_plan(p)
    assert p['class_digest']==digest(groups), 'executed equality classes differ from input commitment'
    if expected is not None:
        assert p['class_digest']==expected, 'dropped equality class'
    if p.get('full_size',False):
        assert check(p['cipher'])['passed'], 'ciphertext framing failed'
        assert len(p['passages'])==18, 'dropped passage'
    return groups

def final_label(rows, controls_passed=True):
    if not controls_passed or any(r['kind']=='true' and r['status']=='UNSAT' for r in rows): return 'FAILED_CONTROL'
    o=[r for r in rows if r['arm']=='O6+E']
    if sum(r['kind']=='wrong' and r['status']=='UNSAT' for r in o)>=3 and sum(r['kind']=='null' and r['status']=='UNSAT' for r in o)>=3: return 'FRONTEND_REFUTES'
    for arm in ('O6+E','H+E','E'):
        if sum(r['kind']=='true' and r['shrink_bits']>=30 for r in rows if r['arm']==arm)>=3: return 'FRONTEND_PRUNES'
    return 'FRONTEND_WALL'
