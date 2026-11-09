"""Exact finite mixed entrance-chart relation under one free glyph naming.

The mixed envelope contains every affine permutation of F83 and every
independent rotation of two consecutive blocks (split1..41), plus the
27/28/28 public three-block powers. This is a deliberately larger set than
the public menu. INFEASIBLE therefore excludes that menu, including mixtures.
An interrupted finite search is UNKNOWN and is never called an exclusion.
"""
from ck1225_common import *
from ortools.sat.python import cp_model
def model(maps, alphabet=83, mixed=True, fixed_names=None, actual_union=False):
    assert alphabet==83
    m=cp_model.CpModel();x=[m.new_int_var(0,82,f'x_{g}')for g in range(83)];m.add_all_different(x)
    if fixed_names is not None:
        for g,z in enumerate(fixed_names):m.add(x[g]==z)
    params=[]
    for w,mp in enumerate(maps):
        mode=m.new_int_var(0,2 if mixed else 0,f'mode_{w}')
        flags=[]
        for k in range(3):
            f=m.new_bool_var(f'mode_{w}_{k}');m.add(mode==k).only_enforce_if(f);m.add(mode!=k).only_enforce_if(~f);flags.append(f)
        a=m.new_int_var(1,82,f'a_{w}');b=m.new_int_var(0,82,f'b_{w}')
        if actual_union:
            # The real public union is translations, scalar multipliers and
            # reflections, not arbitrary affine offsets on a multiplier.
            aa=m.new_bool_var(f'is_translation_{w}');bb=m.new_bool_var(f'is_multiplier_{w}');rr=m.new_bool_var(f'is_reflection_{w}')
            m.add(a==1).only_enforce_if(aa);m.add(b==0).only_enforce_if(bb);m.add(a==82).only_enforce_if(rr)
            m.add_bool_or([aa,bb,rr,~flags[0]])
            if any(h in mp and mp[h]!=g for g,h in mp.items()):m.add(rr==0)
        s=m.new_int_var(1,41,f'split_{w}');div=m.new_int_var(42,82,f'upper_size_{w}');m.add(div==83-s)
        r=m.new_int_var(0,40,f'lower_shift_{w}');t=m.new_int_var(0,81,f'upper_shift_{w}');m.add(r<s);m.add(t<div)
        u=m.new_int_var(0,26,f'r27_{w}');v=m.new_int_var(0,27,f'r28_{w}')
        params.append([mode,a,b,s,r,t,u,v])
        # Canonical inactive fields avoid counting the same permutation twice.
        m.add(s==1).only_enforce_if(~flags[1]);m.add(r==0).only_enforce_if(~flags[1]);m.add(t==0).only_enforce_if(~flags[1])
        m.add(a==1).only_enforce_if(~flags[0]);m.add(b==0).only_enforce_if(~flags[0])
        m.add(u==0).only_enforce_if(~flags[2]);m.add(v==0).only_enforce_if(~flags[2])
        for g,h in sorted(mp.items()):
            tag=f'{w}_{g}_{h}';z=x[g];y=x[h]
            product=m.new_int_var(0,82*82,'prod_'+tag);m.add_multiplication_equality(product,[a,z])
            aff=m.new_int_var(0,82,'aff_'+tag);m.add_modulo_equality(aff,product+b,83);m.add(y==aff).only_enforce_if(flags[0])
            low=m.new_bool_var('low_'+tag);m.add(z<s).only_enforce_if(low);m.add(z>=s).only_enforce_if(~low)
            lo=m.new_int_var(0,40,'lo_'+tag);hi=m.new_int_var(0,81,'hi_'+tag)
            m.add_modulo_equality(lo,z+r,s)
            m.add_modulo_equality(hi,z-s+t+83*div,div)
            m.add(y==lo).only_enforce_if([flags[1],low]);m.add(y==s+hi).only_enforce_if([flags[1],~low])
            l0=m.new_bool_var('tri0_'+tag);l1=m.new_bool_var('tri1_'+tag);l2=m.new_bool_var('tri2_'+tag)
            m.add(z<27).only_enforce_if(l0);m.add(z>=27).only_enforce_if(~l0)
            m.add(z>=27).only_enforce_if(l1);m.add(z<55).only_enforce_if(l1)
            m.add(z>=55).only_enforce_if(l2);m.add(z<55).only_enforce_if(~l2)
            m.add_exactly_one(l0,l1,l2)
            for k,(off,mod,shift,flag) in enumerate([(0,27,u,l0),(27,28,v,l1),(55,28,v,l2)]):
                val=m.new_int_var(0,mod-1,f'tri{k}_'+tag);m.add_modulo_equality(val,z-off+shift+83*mod,mod)
                m.add(y==off+val).only_enforce_if([flags[2],flag])
    return m,x,params
def solve(maps,cap=600,label='mixed',fixed_names=None,actual_union=False):
    clock('union:'+label);disk('union_launch',True);tick=time.monotonic()
    m,x,p=model(maps,fixed_names=fixed_names,actual_union=actual_union);error=m.validate();assert not error,error
    path=G/f'inputs/{label}.pbtxt';m.export_to_file(str(path))
    s=cp_model.CpSolver();s.parameters.num_search_workers=1;s.parameters.max_time_in_seconds=cap;s.parameters.random_seed=126251;s.parameters.log_search_progress=True;s.parameters.log_to_stdout=False
    last=[time.monotonic()]
    def log(line):
        if time.monotonic()-last[0]>30:
            clock('union_running:'+label);disk('union_running');last[0]=time.monotonic()
    s.log_callback=log
    status=s.solve(m);name=s.status_name(status)
    out=dict(status=name,seconds=time.monotonic()-tick,cap_seconds=cap,branches=s.num_branches,conflicts=s.num_conflicts,model=pin(path),windows=len(maps),exact_complete=status in (cp_model.INFEASIBLE,cp_model.OPTIMAL),solver='OR-Tools CP-SAT single thread')
    if status==cp_model.INFEASIBLE:out.update(admissible_count=0,assignment_bits='-inf',certificate='Pinned finite integer model is INFEASIBLE; all named window maps are constraints. No assumption of common source-position transport.')
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):out.update(names=[s.value(v)for v in x],parameters=[[s.value(v)for v in row]for row in p],admissible_count_lower_bound=1,assignment_count_complete=False)
    write(G/f'outputs/{label}.json',out);return out
def main():
    target=read(ROOT/'results/marathon109_1222_20261109/ISOTARGET_RESULT1222.json')
    maps=[{int(g):h for g,h in r['mapping'].items()} for r in target['maps']]
    actual=len(sys.argv)>2 and sys.argv[2]=='actual'
    o=solve(maps,int(sys.argv[1])if len(sys.argv)>1 else 600,'Eye_mixed_actual_union'if actual else'Eye_mixed_union',actual_union=actual)
    dump('MIXED_ACTUAL_UNION1225'if actual else'MIXED_UNION1225',o);print(o['status'],o['seconds'],flush=True)
if __name__=='__main__':main()
