"""Copy exact1143puredefinitions into owned modules; never import1143sideeffects."""
from pb1147_common import *
def extract(path,names):
    text=Path(path).read_text();tree=ast.parse(text);out=[]
    for n in tree.body:
        if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names:
            start=min([n.lineno]+[d.lineno for d in n.decorator_list]);out.append('\n'.join(text.splitlines()[start-1:n.end_lineno]))
    assert len(out)==len(names);return '\n\n'.join(out)+'\n'
def main():
    models=extract(ROOT/'scripts/pd1143_models.py',{'bank','chart','offset_domains','key_draw'})
    drive=extract(ROOT/'scripts/pd1143_drive_models.py',{'raw','driven_phase','encode','literal','cp_model'})
    power=extract(ROOT/'scripts/pd1143_power_solver.py',{'solve_power'})
    # Replace opening import with a task-owned exact domain intersection helper.
    power=power.replace('    import pd1143_models as opening\n','').replace("if opening.solve(d,prefix,n,A)['status']=='UNSAT':","if opening_unsat(d,prefix,n,A):")
    header='"""Owned exact1143known-bank consumer. Pure definitions copied with AST pins."""\nfrom pb1147_common import *\n'
    helper='''\ndef opening_unsat(d,ct,n=83,A=27):
    domains=[set(range(n)) for _ in range(d['period'])];D=offset_domains(d['bank_recipe'],n,A)
    for row in ct:
        for t,g in enumerate(row):
            domains[t%d['period']]&=D[g]
            if not domains[t%d['period']]:return True
    return False
DESIGNS=[dict(id='P_ECHO',index=24,period=49,bank_recipe=20,source='P',mode=1),dict(id='P_PAIR',index=30,period=49,bank_recipe=26,source='P',mode=3)]
'''
    (ROOT/'scripts/pb1147_r0.py').write_text(header+models+'\n'+drive+'\n'+helper+'\n'+power)
    source=extract(ROOT/'scripts/pd1143_drive_source.py',{'source'})
    (ROOT/'scripts/pb1147_source.py').write_text('"""Owned verbatim-window source, parameterized by the paid bank."""\nfrom pb1147_model import *\n'+source.replace("B=bank(d['bank_recipe'])","B=tuple(key['bank'])").replace('key[p]','key[\'dials\'][p]'))
    write(R/'COPIED_DEFINITIONS1147.json',dict(source_pins=[pin(ROOT/'scripts'/p) for p in ['pd1143_models.py','pd1143_drive_models.py','pd1143_power_solver.py','pd1143_drive_source.py']],changes='Purefunctioncopies;1143importsremovedtoavoidanyhistoricalwrites. R0openingprecheckidenticaldomainintersections. Sourceusespaidkeybank/dials;clockandprosecontractunchanged.'))
if __name__=='__main__':main()
