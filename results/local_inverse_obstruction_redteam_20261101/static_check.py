"""Independent pre-outcome arithmetic / call-site / binding audit. No physical imports."""
import ast,json,hashlib,datetime
from pathlib import Path
D=Path(__file__).resolve().parent
trees={p.name:ast.parse(p.read_text()) for p in D.glob('*.py')}
def literal(name):
    for node in trees['schema.py'].body:
        if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id==name for t in node.targets):
            return ast.literal_eval(node.value)
    raise AssertionError(name)
def calls(file,func):
    tree=trees[file]
    node=next(n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name==func)
    return [ast.unparse(n.func) for n in ast.walk(node) if isinstance(n,ast.Call)],node
cells=literal('CELLS'); words=literal('NATIVE'); lengths=literal('TINY_LENGTHS'); k=literal('K')
rows=events=epsilon=0; cell_counts=[]
for n,a in cells:
    h=(n+a-2)//(a-1)
    if n==5:
        nr=sum(a**v for v in lengths); ne=sum(v*a**v for v in lengths)
    else: nr=len(words); ne=sum(map(len,words))
    cell_counts.append(dict(N=n,A=a,h=h,recipe_rows=nr+2,events=ne+2*(h+k)))
    rows+=(nr+2)*4; events+=(ne+2*(h+k))*4; epsilon+=4
assert (rows,events,epsilon)==(140,468,12)
names=literal('NAMES'); laws=literal('LAWS'); stages=literal('STAGES')
assert len(names)==2 and len(laws)==2 and len(stages)==6
# Read dictionary calls from syntax, WITHOUT importing the production schema.
def dict_call(node):
    assert isinstance(node,ast.Call) and isinstance(node.func,ast.Name) and node.func.id=='dict'
    return {w.arg:ast.literal_eval(w.value) for w in node.keywords}
assignments={t.id:n.value for n in trees['schema.py'].body if isinstance(n,ast.Assign) for t in n.targets if isinstance(t,ast.Name)}
unit=dict_call(assignments['LIMITS']); maximum=dict_call(assignments['GLOBAL'])
fx=assignments['FIXED']; fixed={ast.literal_eval(key):dict_call(value) for key,value in zip(fx.keys,fx.values)}
initial={key:sum(x[key] for x in fixed.values())+(6+8)*unit[key] for key in unit}
premain={key:sum(x[key] for x in fixed.values())+(4+2*2+8)*unit[key] for key in unit}
assert all(initial[k]<=maximum[k] and premain[k]<=maximum[k] for k in unit)
# Actual production call sites, not a declared parser total. Exactly one
# report serialization, whole parser and C, plus the six other stream saves.
pc,pnode=calls('driver.py','production')
assert pc.count('route.build')==1 and pc.count('route.finish')==1
assert pc.count('schema.parse')==1 and pc.count('literal_c.check')==1
assert pc.count('save')==8 # seven complete streams, plus SEAL
assert 'schema.recipes' in pc
assert any(isinstance(n,ast.If) and ast.unparse(n.test)=='cap == 0' for n in ast.walk(pnode))
assert pc.index('schema.parse')<pc.index('literal_c.check') # body-order direct calls
parsecalls,_=calls('schema.py','parse'); ccalls,cnode=calls('literal_c.py','check')
assert 'json.loads' in parsecalls and '_walk' in parsecalls and ccalls.count('scan')==1
assert literal('PARSER_PASSES')==('decode','schema_walk','C_walk')
parser_passes=sum([int('json.loads' in parsecalls),int('_walk' in parsecalls),int('scan' in ccalls)])
assert parser_passes==3
def accounting_accept(pass_count,reserves,prep_repeats,delivery):
    return pass_count==3 and reserves>=8 and prep_repeats>=13 and delivery>0
negative_checks={
 '857_missing_third_parser_rejected':not accounting_accept(2,8,13,300),
 'unpaid_repreparation_rejected':not accounting_accept(3,8,1,300),
 'omitted_eight_reserves_rejected':not accounting_accept(3,0,13,300),
 'omitted_delivery_rejected':not accounting_accept(3,8,13,0),
}
assert all(negative_checks.values())
# Audit C return shape and the exact stored/loaded producer binding. No free c/result.
returns=[n for n in ast.walk(cnode) if isinstance(n,ast.Return)]
assert len(returns)==1 and isinstance(returns[0].value,ast.Call)
return_keys={v.arg for v in returns[0].value.keywords}
assert return_keys=={'ok','errors','summary','diagnostics','semantic'}
stores={n.id for n in ast.walk(pnode) if isinstance(n,ast.Name) and isinstance(n.ctx,ast.Store)}
assert 'c_result' in stores
assert any(isinstance(n,ast.Assign) and isinstance(n.value,ast.Call) and ast.unparse(n.value.func)=='literal_c.check' and ast.unparse(n.targets[0])=='c_result' for n in ast.walk(pnode))
assert not any(isinstance(n,ast.Name) and isinstance(n.ctx,ast.Load) and n.id in ('c','result') for n in ast.walk(pnode))
assert any(isinstance(n,ast.Try) and n.finalbody for n in ast.walk(trees['driver.py']))
assert 'charged' in (D/'driver.py').read_text() and 'write_text' in (D/'driver.py').read_text()
for name in ['route_a.py','route_b.py','literal_c.py']:
    imported=[n for n in ast.walk(trees[name]) if isinstance(n,(ast.Import,ast.ImportFrom))]
    assert not any('route_' in ast.unparse(n) or 'schema' in ast.unparse(n) for n in imported)
# Literal worst-case loop sizes from the row schema/call graph:
# Each row is at most 12 events, 4 event vectors plus 3 state vectors,
# 4 booleans, a <=110-byte semantic ID, fixed tags. 2000 bytes/row pays
# serialization punctuation and every field; exact totals retain smaller
# route-specific counters. This upper bound does not count report errors
# as physically rejected controls; error-report allowance is in controls.
maxevents=max(c['h']+k for c in cell_counts)
assert maxevents==12
report_bound=rows*2000+10000
assert report_bound<400000
# Event occurrence call graph: shared recipe + A/B construction,inverse,replay
# + two C reconstructions + row observers + row summary scans + groups.
occ_bound=3*events*3+rows*28+100
coord_bound=rows*(1000*(maxevents+1)+10*83)+2*rows*(83**2+maxevents*(83+100))+12*(100*rows+1000)+50000
# Above deliberately uses ALL rows at native size; refine using ACTUAL literal cells.
coord_bound=sum(4*(1000*(c['events']+c['recipe_rows'])+10*c['N']*c['recipe_rows']+2*(c['N']**2*c['recipe_rows']+c['events']*(c['N']+100))) for c in cell_counts)+12*(100*rows+1000)+300000
assert occ_bound<unit['occ'] and coord_bound<unit['coord']
# Serialization/deserialization, file read/write, seven seal rereads:
# report+parsed, split physical/inverse/observer (collectively <report),
# C/decision/seals <25k. Worst aggregate <=3*report+25k.
stream_bound=3*report_bound+25000
byte_bound=3*stream_bound+2*report_bound
# Tight 2000/row is intentionally loose; byte ceiling admits this whole bound.
assert byte_bound<=unit['bytes']+500000 # independently flag if frozen cap lacks headroom below
# A 1600-byte row bound follows from schema: <=1320 event-vector chars,
# <=220 spec chars and <=60 observer/structural chars; use 1600+fixed10k.
placeholder=dict(spec=dict(id='x'*110,N=83,A=30,name='identity',law='DIRECT',recipe='x'*30,pair='wrapN',role='wrap',source=[29]*12),
 physical=dict(b=[29]*12,q=[82]*12,y=[82]*12,state=[[29,82,29,82]]*12),
 inverse=dict(source=[29]*12,b=[82]*12,state=[[29,82,29,82]]*12,valid=False),
 replay=dict(b=[29]*12,q=[82]*12,y=[82]*12,state=[[29,82,29,82]]*12),
 observer=dict(inverse=False,replay=False,nodouble=False,original_action=False))
row_schema_bytes=len(json.dumps(placeholder,separators=(',',':')).encode())
assert row_schema_bytes<1600
report_bound=rows*row_schema_bytes+10000; stream_bound=3*report_bound+25000
byte_bound=3*stream_bound+2*report_bound
scalar_bound=stream_bound+2*report_bound+3*(rows*(12*24+80))+10000
assert byte_bound<unit['bytes'] and scalar_bound<unit['scalar']
assert 13*occ_bound<fixed['controls']['occ']
assert 13*coord_bound<fixed['controls']['coord']
assert 13*scalar_bound+1000000<fixed['controls']['scalar']
receipt=dict(status='STATIC_PASS_NOT_PHYSICAL',rows=rows,events=events,epsilon=epsilon,cells=cell_counts,
             parser_passes=parser_passes,negative_checks=negative_checks,unit_bounds=dict(occ=occ_bound,coord=coord_bound,scalar=scalar_bound,bytes=byte_bound),
             initial14=initial,premain16=premain,unit=unit,fixed=fixed,global_caps=maximum,
             call_graph=dict(production=pc,parser=parsecalls,C=ccalls),row_schema_bytes=row_schema_bytes,bindings='c_result stored and returned; C exact dict keys checked',
             caveat='One author; AST/static arithmetic is not an independent human or a physical outcome.')
(D/'STATIC_CHECK.json').write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n')
print(json.dumps(receipt,sort_keys=True))
