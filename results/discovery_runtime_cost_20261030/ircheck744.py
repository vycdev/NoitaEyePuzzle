"""Compare finite constraint semantics before SAT, all12 saved tiny packets."""
from runtime744 import *
from worker744 import adapter,module

def expression(e):return dict(terms=sorted(zip(list(e.vars),list(e.coeffs))),offset=e.offset)
def signature(M):
    rows=[]
    for q in M.proto.constraints:
        guards=list(q.enforcement_literal)
        if q.has_linear():
            e=q.linear;v=dict(terms=sorted(zip(list(e.vars),list(e.coeffs))),domain=list(e.domain))
            # CP-SAT uses signed64 infinities; direct uses conservative infinities
            # far beyond any attainable value. Normalize these exact finite bounds.
            v['domain']=[max(-10**18,min(10**18,x)) for x in v['domain']];kind='linear'
        elif q.has_element():
            e=q.element;v=dict(index=expression(e.linear_index),target=expression(e.linear_target),exprs=[expression(x) for x in e.exprs]);kind='element'
        elif q.has_all_diff():v=[expression(e) for e in q.all_diff.exprs];kind='all_diff'
        elif q.has_table():
            e=q.table;v=dict(exprs=[expression(x) for x in e.exprs],values=list(e.values),negated=e.negated);kind='table'
        elif q.has_lin_max():
            e=q.lin_max;v=dict(target=expression(e.target),exprs=[expression(x) for x in e.exprs]);kind='lin_max'
        else:
            kind=next(k for k in ['bool_or','bool_and','exactly_one'] if getattr(q,'has_'+k)());v=list(getattr(q,kind).literals)
        rows.append(dict(kind=kind,guards=guards,value=v))
    return dict(variables=[dict(name=v.name,domain=list(v.domain)) for v in M.proto.variables],constraints=rows)
def build(sat,p):
    norm,labels,h=sat.normalized(p);E=sat.Encoding(norm)
    for b,row in enumerate(norm['ciphertext']):
        for t in range(min(2*p['params']['n']+1,len(row))):E.add_emission(b,t)
    M=E.model;a=p['params']['a'];M.add(E.R[0]==norm['ciphertext'][0][0]);last=next(i for i,v in enumerate(M.proto.variables) if v.name==f'max{len(E.flat)-1}');high=M.get_int_var_from_proto_index(last)
    for j in range(1,a-1):
        unused=M.new_bool_var(f'unused{j}');M.add(high<j).only_enforce_if(unused);M.add(high>=j).only_enforce_if(unused.Not());M.add(E.R[j]<E.R[j+1]).only_enforce_if(unused)
    return signature(M)
def main():
    c=adapter('555');sat=module('sat744_ircheck',ROOT/'generated/code555/sat555.py');rows=[]
    import encoder517,encoder476,direct744
    original517=encoder517.cp_model;original476=encoder476.cp_model
    for tag in range(463000000,463000012):
        packet=read(f'generated/solver/packet{tag}.input.json');encoder517.cp_model=original517;encoder476.cp_model=original476;old=build(sat,packet);direct744.install(sat);new=build(sat,packet)
        if old!=new:
            save('generated/tmp/ir_old.json',old);save('generated/tmp/ir_new.json',new);raise AssertionError(('finite relation mismatch',tag))
        rows.append(dict(tag=tag,variables=len(old['variables']),constraints=len(old['constraints']),semantics_identical=True))
    save('DIRECT_IR_IDENTITY.json',dict(status='PASS',rows=rows))
if __name__=='__main__':main()
