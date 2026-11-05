"""Conditional frozen1057 margin-zero construction, with only1063storage/seeds."""
from an1063_common import *
import urllib.request, unicodedata
definitions(ROOT/'scripts/rt1052_sources.py',{'normalize','fetch'},globals())
definitions(ROOT/'scripts/tp1057_plants.py',{'natural_builder'},globals())
ns=dict(globals(),R=OLD)
definitions(ROOT/'scripts/tp1057_plants.py',{'geometry_graph'},ns)
geometry_graph=ns['geometry_graph']
# Reproduce1057's exact AST-derived margin overlay, without importing its module.
node=next(n for n in ast.parse((ROOT/'scripts/mt1053_plants.py').read_text()).body if isinstance(n,ast.FunctionDef) and n.name=='choose')
code=ast.unparse(node).replace('def choose(books, seed):','def choose(books, seed, margin=0):').replace('geometry_graph()','geometry_graph(margin)')
code=code.replace('windows = []', '''windows = []
    for r, loc in classes.items():
        fixed = {base[b][t] for b,t in loc if t < OPEN[b]}
        if len(fixed)>1: raise ValueError('Margin geometry conflicts with unchanged opening forks')
        if fixed: values[r] = next(iter(fixed))''')
code=code.replace('constrained_positions=363, classes=111','constrained_positions=sum(map(len, classes.values())), classes=len(classes)')
exec(compile(code,'unchanged1057_margin0_overlay','exec'),globals())
definitions(ROOT/'scripts/tp1057_ties.py',{'Hit'},globals())
definitions(ROOT/'scripts/mt1053_ties.py',{'discover','ties'},globals())
measure_ns=dict(globals(),R=OLD)
definitions(ROOT/'scripts/tp1057_ties.py',{'measure'},measure_ns)
measure=measure_ns['measure']
definitions(ROOT/'scripts/tp1057_run.py',{'score_order'},globals())
def null_builder():
    context=dict(ROOT=ROOT,G=G,L=L,SHAPE=OPEN,C=C,collections=collections,itertools=itertools,lcp=lcp,subprocess=subprocess,pin=pin)
    definitions(ROOT/'scripts/rt1023_nulls.py',{'Hit','arr','pattern'},context);context['ctx']=dict(context)
    node=next(n for n in ast.parse((ROOT/'scripts/gr1029_helpers.py').read_text()).body if isinstance(n,ast.FunctionDef) and n.name=='make_null')
    src=ast.unparse(node).replace('null1029.dylib','null1063.dylib').replace('set(cf) == set(range(83))','set(cf) == set(flat)')
    exec(compile(src,'unchanged1057_structural_null1063','exec'),context)
    return context['make_null']
def prepare(role):
    clock('sources_'+role+'_before');res=read(R/'RESERVATIONS1063.json');hashes=set(read(G/'freshness_inventory.json')['hashes']);books=[];reject=[]
    for b in res['books']:
        if b['role']!=role:continue
        try:
            z=fetch(b['book'],27)
            assert not ({z['raw_sha256'],z['normalized_sha256'],z['collapsed_sha256']}&hashes),'reused source hash'
        except (OSError,UnicodeError,AssertionError) as e:reject.append(dict(book=b['book'],error=str(e)));continue
        books.append(z)
        if len(books)==4:break
    write(R/f'SOURCES_{role.upper()}1063.json',dict(books=books,rejects=reject,before_any_role_plant=True,selection='First4 language/length/hash-valid reserved books; no plant feedback.'))
    assert len(books)==4,('four source books required',role,reject)
    clock('sources_'+role+'_checkpoint',books=[b['book'] for b in books]);return books
def generate(role):
    clock('generation_'+role+'_before');freeze=read(R/('LADDER_FREEZE1063.json' if role=='development' else 'GATE_FREEZE1063.json'))
    for p in freeze['files']:assert sha(p['path'])==p['sha256']
    books=prepare(role);make_null=null_builder();cases=[]
    shutil.copyfile(OLD/'generated/tables/A4_A27.logs',G/'tables/A4_A27.logs')
    shutil.copyfile(OLD/'generated/detect.dylib',G/'detect.dylib')
    base=1063200000 if role=='development' else 1063500000
    for i in range(4):
        text,source=choose(books,base+i,0);rng=random.Random(base+10000+i);w=[rng.randrange(27),rng.randrange(27),0,0];q=list(range(83));rng.shuffle(q)
        ct=encrypt(w,q,text,27);framing(text);framing(ct);_,visibility=measure(ct,text)
        assert decode_legal(w,q,ct,[[] for _ in ct],27)==text
        ans=G/f'answers/{role}_{i}.json';write(ans,dict(w=w,q=q,text=text,source=source))
        for kind,cipher in [('plant',ct)]:
            name=f'{role}_{kind}{i}';ip=G/f'inputs/{name}.json';write(ip,dict(n=83,a=27,ct=cipher,cr=[r[:n] for r,n in zip(text,SHAPE)],seed=base+30000+i,cap=freeze['cap']))
            order,scores=score_order(cipher);rp=G/f'inputs/{name}_order.json';write(rp,dict(order=order,scores=scores))
            cases.append(dict(name=name,case=i,kind=kind,packet=pin(ip),order=pin(rp),answer=pin(ans),visibility=visibility,source_seed=base+i,key_seed=base+10000+i))
        if role=='gate' or i<2:
            child,certificate=make_null(ct,base+20000+i);name=f'{role}_null{i}';ip=G/f'inputs/{name}.json';write(ip,dict(n=83,a=27,ct=child,cr=[r[:n] for r,n in zip(text,SHAPE)],seed=base+30000+i,cap=freeze['cap']))
            order,scores=score_order(child);rp=G/f'inputs/{name}_order.json';write(rp,dict(order=order,scores=scores));cp=G/f'inputs/{name}_certificate.json';write(cp,certificate)
            cases.append(dict(name=name,case=i,kind='null',packet=pin(ip),order=pin(rp),certificate=pin(cp),arm=('A' if i==0 else 'B') if role=='development' else freeze['arm']))
        write(R/f'{role.upper()}_INPUT_SEAL1063.json',dict(cases=cases,before_any_role_search=True,all_draws_retained=True,separation='Sameexecutor procedural separation; nativeinputs exclude answers and source/key seeds.'))
        clock('generation_case_checkpoint',role=role,case=i,visibility=visibility)
    clock('generation_'+role+'_checkpoint',plants=4,nulls=2 if role=='development' else 4)
if __name__=='__main__':generate(sys.argv[1])
