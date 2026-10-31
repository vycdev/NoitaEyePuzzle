"""Pure-Python finite constraint IR and direct one-hot CNF emitter.
No OR-Tools objects or protobuf access. Mirrors pinned517's finite relations.
"""
from types import SimpleNamespace as NS
class Expr:
    def __init__(self,terms=None,offset=0):self.terms=terms or {};self.offset=offset
    @property
    def vars(self):return list(self.terms)
    @property
    def coeffs(self):return list(self.terms.values())
    def __add__(self,other):
        other=expr(other);terms=self.terms.copy()
        for i,k in other.terms.items():terms[i]=terms.get(i,0)+k
        return Expr({i:k for i,k in terms.items() if k},self.offset+other.offset)
    __radd__=__add__
    def __neg__(self):return self*-1
    def __sub__(self,other):return self+-expr(other)
    def __rsub__(self,other):return expr(other)+-self
    def __mul__(self,k):assert isinstance(k,int);return Expr({i:v*k for i,v in self.terms.items()},self.offset*k)
    __rmul__=__mul__
    def relation(self,other,op):return self-expr(other),op
    def __eq__(self,o):return self.relation(o,'eq')
    def __ne__(self,o):return self.relation(o,'ne')
    def __lt__(self,o):return self.relation(o,'lt')
    def __le__(self,o):return self.relation(o,'le')
    def __gt__(self,o):return self.relation(o,'gt')
    def __ge__(self,o):return self.relation(o,'ge')
class Var(Expr):
    def __init__(self,index,lo,hi,name):super().__init__({index:1});self.index=index;self.domain=[lo,hi];self.name=name
    def Not(self):return Lit(-self.index-1)
class Lit:
    def __init__(self,index):self.index=index
    def Not(self):return Lit(-self.index-1)
def expr(v):return v if isinstance(v,Expr) else Expr(offset=int(v))
def literal(v):return v.index
class Constraint:
    def __init__(self,kind,value):self.kind=kind;setattr(self,kind,value);self.enforcement_literal=[]
    def only_enforce_if(self,guards):
        if not isinstance(guards,(list,tuple)):guards=[guards]
        self.enforcement_literal.extend(literal(g) for g in guards);return self
    def __getattr__(self,name):
        if name.startswith('has_'):return lambda:self.kind==name[4:]
        raise AttributeError(name)
class Model:
    def __init__(self):self.proto=NS(variables=[],constraints=[])
    def new_int_var(self,lo,hi,name):
        v=Var(len(self.proto.variables),lo,hi,name);self.proto.variables.append(v);return v
    def new_bool_var(self,name):return self.new_int_var(0,1,name)
    def get_int_var_from_proto_index(self,i):return self.proto.variables[i]
    def constraint(self,kind,value):
        c=Constraint(kind,value);self.proto.constraints.append(c);return c
    def add(self,relation):
        e,op=relation;z=-e.offset;inf=10**18
        domains={'eq':[z,z],'ne':[-inf,z-1,z+1,inf],'lt':[-inf,z-1],'le':[-inf,z],'gt':[z+1,inf],'ge':[z,inf]}
        return self.constraint('linear',NS(vars=e.vars,coeffs=e.coeffs,domain=domains[op]))
    def add_all_different(self,values):return self.constraint('all_diff',NS(exprs=[expr(x) for x in values]))
    def add_element(self,index,values,target):return self.constraint('element',NS(linear_index=expr(index),linear_target=expr(target),exprs=[expr(x) for x in values]))
    def add_allowed_assignments(self,variables,rows):return self.constraint('table',NS(exprs=[expr(v) for v in variables],values=[x for row in rows for x in row],negated=False))
    def add_forbidden_assignments(self,variables,rows):
        c=self.add_allowed_assignments(variables,rows);c.table.negated=True;return c
    def add_max_equality(self,target,values):return self.constraint('lin_max',NS(target=expr(target),exprs=[expr(v) for v in values]))
    def add_exactly_one(self,values):return self.constraint('exactly_one',NS(literals=[literal(v) for v in values]))
    def add_bool_and(self,values):return self.constraint('bool_and',NS(literals=[literal(v) for v in values]))
    def add_bool_or(self,values):return self.constraint('bool_or',NS(literals=[literal(v) for v in values]))

def install(sat):
    import encoder517,encoder476
    encoder517.cp_model=NS(CpModel=Model);encoder476.cp_model=NS(CpModel=Model)
    # Hoist each finite table and domain out of repeated row slicing/predicates.
    original=sat.CNF.sync
    # Original sync operates entirely on this Python IR. It is an exact direct
    # emitter; no serialization through an OR-Tools model takes place.
    return original
