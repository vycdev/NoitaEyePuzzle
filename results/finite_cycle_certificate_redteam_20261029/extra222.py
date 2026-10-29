import json,copy,itertools,pathlib,hashlib
import audit222 as a, check_exports222 as c
P=c.BASE; O=c.OUT
s=json.loads((P/'STRICT_WITNESS.json').read_text());m=c.maps_in(s['maps']); assert c.check(m,3,s['certificate'])['general_reject']
assert not any(a.physical(h,g)==m for h in itertools.permutations(range(3)) for g in itertools.permutations(range(3)))
su=json.loads((P/'SUPPLEMENT.json').read_text()); o=su['output_witness']; c.check(c.maps_in(o['maps']),5,o['full'])
row=json.loads((P/'generated/main.json').read_text())[0]; mm=c.maps_in(row['maps']); r=row['result']; c.check(mm,83,r)
mutations={}
def test(name,change):
    obj=copy.deepcopy(r); maps=copy.deepcopy(mm);change(obj,maps)
    try:c.check(maps,83,obj); mutations[name]=False
    except (AssertionError,KeyError,IndexError,TypeError,ValueError):mutations[name]=True
comp=next(i for i,x in enumerate(r['components']) if any(x['paths'].values()))
site=next(k for k,v in r['components'][comp]['paths'].items() if v)
def edge(r,m):r['edges'][0][5]+=1000
def reverse(r,m):r['edges'][0][0],r['edges'][0][1]=r['edges'][0][1],r['edges'][0][0]
def sign(r,m):r['components'][comp]['paths'][site][0][1]*=-1
def root(r,m):r['components'][comp]['root']=int(site)
def omit(r,m):r['components'][comp]['potentials'].pop(site)
def output(r,m):
    i=next(i for i,x in enumerate(m) if x);x=next(iter(m[i]));m[i][x]+=1000
def missing(r,m):
    z=next(x for x in r['components'] if x['eliminations']); z['eliminations'].pop(next(iter(z['eliminations'])))
def invalid(r,m):
    z=next(x for x in r['components'] if x['admissible']); d=z['admissible'].pop();z['eliminations'][str(d)]={'kind':'sites','x':z['root'],'y':z['root']}
def status(r,m):r['general_reject']=not r['general_reject']
for name,f in [('invented_edge',edge),('reversed_edge',reverse),('path_sign',sign),('root',root),('omitted_site',omit),('output_label',output),('missing_elimination',missing),('invalid_elimination',invalid),('false_status',status)]:test(name,f)
assert all(mutations.values())
print(json.dumps({'strict_fixture':'verified; 0/36 feasible','supplement_output_certificate':'verified','real_row_mutations':mutations},indent=2))
