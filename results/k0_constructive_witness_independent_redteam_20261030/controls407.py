#!/Users/vycdev/eyeloop/venv/bin/python
"""Development controls, not population tests."""
import copy, hashlib, importlib.util, json, pathlib
R=pathlib.Path('results/k0_constructive_witness_independent_redteam_20261030')
s=importlib.util.spec_from_file_location('census',R/'census407.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
def compare(a,b):
    if a is None or b is None:return 'INCOMPLETE'
    return 'MATCH' if a==b else 'DISCREPANCY'
def tri(n):
    S=[list(range(n)) for _ in range(3)]
    H=[]
    for i,j in ((0,1),(0,2),(1,2)):
        H.append(dict(i=i,j=j,start=0,end=n,other_start=0,other_end=n,offset=0,length=n,arrows=[[x,x] for x in range(n)]))
    a=m.triangles(S,H);b=m.c.structure_count(S,H,node_cap=100000)
    assert a['best']==b['triangle_agreements']==n and a['zero_conflicts'] and b['triangle_failures']==0
    return {'support':n,'flag':b['hits']['triangle_agreements']}
fixture={'actions':[[1,0]],'outputs':[[0,1]],'support':25,'E8':0.0,'endpoint':32,'identity':1,'strength':3}
results={'match':compare(fixture,copy.deepcopy(fixture)),'missing':compare(fixture,None)}
for key,v in [('actions',[[0,1]]),('outputs',[[1,0]]),('support',24),('E8',None),('endpoint',31),('identity',2),('strength',4)]:
    q=copy.deepcopy(fixture);q[key]=v;encoded=json.dumps(q,sort_keys=True).encode();hashlib.sha256(encoded).hexdigest();results[key]=compare(fixture,q)
assert results['match']=='MATCH' and results['missing']=='INCOMPLETE' and all(results[k]=='DISCREPANCY' for k in results if k not in ('match','missing'))
a=[0,1]+[2+i for i in range(40)];b=[0,8]+[2+i if i<8 else 70 for i in range(40)];d=m.c.lag_count([a,b]);assert d['E8']==1
b=[0,8]+[70 if i<8 else 2+i for i in range(40)];d2=m.c.lag_count([a,b]);assert d2['E8']==0
T=[tri(n) for n in (24,25,26)];assert [x['flag'] for x in T]==[False,True,True]
# Composition of (01) and (12) disagrees on 0; arithmetic check.
f={0:1,1:0,2:2};g={0:0,1:2,2:1};assert f[g[0]]!=g[f[0]]
# Face renaming preserves lag, structure and bijection equality statistics.
S=[[0,1,2,3],[0,2,1,3]];P=lambda a:(a*7+5)%83
assert m.c.lag_count(S)==m.c.lag_count([[P(x) for x in row] for row in S])
def detected(n,repeat,ident):
    x=list(range(n-repeat))+list(range(repeat));fixed=set(range(3,3+ident))
    free=[i for i in range(83) if i not in fixed];P={i:i for i in fixed};P.update({v:free[(j+1)%len(free)] for j,v in enumerate(free)})
    y=[P[v] for v in x]; assert x[0]!=y[0]
    h=m.w.detector([x,y])['canonical']
    found=any(z['start']==0 and z['end']==n and z['offset']==0 for z in h)
    oracle=n>=24 and sum(a==b for a,b in zip(x,y))*4<=n and n-len(set(x))>=3
    assert found==oracle
    return {'length':n,'repeat_excess':repeat,'identities':ident,'detected':found}
boundaries=[detected(23,3,0),detected(24,3,0),detected(25,3,0),detected(24,3,6),detected(24,3,7),detected(24,2,0),detected(24,3,0)]
assert [x['detected'] for x in boundaries]==[False,True,True,True,False,False,True]
receipt={'detector_boundaries':boundaries,'comparison_mutations' :results,'triangle_24_25_26':T,'early_late_E8':[d['E8'],d2['E8']],'noncommuting_control':True,'label_permutation_lag':True,'limitations':'Abstract controls; not a detector boundary or population power test.'}
(R/'CONTROLS.json').write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n');print(json.dumps(receipt))
