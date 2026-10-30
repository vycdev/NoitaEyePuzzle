"""Source-law replay across the three saved receipt roots; no generation."""
from common import *
import ast

def function(path,name):
    return ast.dump(next(x for x in ast.parse(path.read_text()).body if isinstance(x,ast.FunctionDef) and x.name==name),include_attributes=False)
def run():
    rows=[]
    for left,right,name in [(N7/'sampling531.py',FAST/'sampling547.py','make_synthetic'),(OLD/'sampling547.py',FAST/'sampling547.py','make_synthetic'),(N7/'base531.py',FAST/'base547.py','coefficient')]:
        same=function(left,name)==function(right,name);assert same
        rows.append(dict(function=name,left=str(left.relative_to(REPO)),right=str(right.relative_to(REPO)),AST_equal=same,left_sha256=digest(left),right_sha256=digest(right)))
    for name in ('source448.py','source_probability.py','language436.py','model518.py'):
        pins=[digest(r/name) for r in (FAST,OLD,N7)];assert len(set(pins))==1
        rows.append(dict(file=name,three_roots_byte_identical=True,sha256=pins[0]))
    geometries=[]
    for rec in read('AUTHENTICATION.json')['records']:
        p=json.loads((REPO/rec['root']/f'generated/solver/{rec["stem"]}.input.json').read_text())['params'];geometries.append({k:v for k,v in p.items() if k!='n'})
    assert all(p==geometries[0] for p in geometries)
    save('SOURCE_LAW_REPLAY.json',dict(status='PASS',rows=rows,geometry='All100 input parameter packets have identical source/key parameters exceptn (7 or9), hence complement size.',source_geometry=geometries[0],checkpoint=clock('source_law_AST_replay_checkpoint')))
    print('All source/key implementations and all100 input geometries agree.',flush=True)
if __name__=='__main__':run()
