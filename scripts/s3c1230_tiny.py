"""Independent restricted-naming host-prefix release enumeration, not Eye data."""
from s3c1230_release import *
def run_tiny():
 rows=[]
 for j in range(30):
  rng=random.Random(1230000990000+j);d=next(x for x in hosts()if x['index']==[13,2,6,15][j%4]and x['transport_round']==1);key=j%16;pt=[[rng.randrange(27)for _ in range(3)]for b in range(2)];sigma=rng.sample(range(83),83);ct=encode(d,key,sigma,pt);gs=sorted(set(sum(ct,[])));phis=sorted({sigma.index(g)for g in gs});EE=[((0,0),(1,0)),((0,1),(1,1)),((0,2),(1,2)),((0,1),(1,2))];targets=sorted({b for a,b in EE});best=999;perms=0
  inverses=[]
  for b in range(2):
   inv=[]
   for t in range(3):inv.append({v:k for k,v in enumerate(atlas_for(d,key,b,t))})
   inverses.append(inv)
  for vals in itertools.permutations(phis):
   perms+=1;x=dict(zip(gs,vals));pp=[];legal=True
   for b,row in enumerate(ct):
    state=0;aa=[]
    for t,g in enumerate(row):
     z=inverses[b][t][x[g]];a=z//3 if d['index']%2==0 else z%27;q=z%3 if d['index']%2==0 else z//27
     if a>=27 or q!=context(d['index'],state):legal=False;break
     aa.append(a);state=advance(d['index'],state,a)
    if not legal:break
    pp.append(aa)
   if legal:best=min(best,len({v for c,v in EE if pp[c[0]][c[1]]!=pp[v[0]][v[1]]}))
  m=cp_model.CpModel();xx={g:m.new_int_var_from_domain(cp_model.Domain.from_values(phis),f'x{g}')for g in gs};m.add_all_different(list(xx.values()));aa=[];i=d['index']
  for b,row in enumerate(ct):
   state=m.new_int_var(0,d['states']-1,f's{b}');m.add(state==0);a_row=[]
   for t,g in enumerate(row):
    a=m.new_int_var(0,26,f'a{b}_{t}');q=m.new_int_var(0,2,f'q{b}_{t}');tab=atlas_for(d,key,b,t);tuples=[]
    for p in phis:
     z=tab.index(p);al=z//3 if i%2==0 else z%27;ql=z%3 if i%2==0 else z//27
     if al<27 and ql<3:tuples.append((p,al,ql))
    m.add_allowed_assignments([xx[g],a,q],tuples);m.add_element(state,[context(i,z)for z in range(d['states'])],q);ix=m.new_int_var(0,27*d['states']-1,f'ix{b}_{t}');m.add(ix==27*state+a);nxt=m.new_int_var(0,d['states']-1,f'n{b}_{t}');m.add_element(ix,[advance(i,z,l)for z in range(d['states'])for l in range(27)],nxt);state=nxt;a_row.append(a)
   aa.append(a_row)
  vv={c:m.new_bool_var(str(c))for c in targets}
  for c,v in EE:m.add(aa[c[0]][c[1]]==aa[v[0]][v[1]]).only_enforce_if(~vv[v])
  m.minimize(sum(vv.values()));s=cp_model.CpSolver();s.parameters.num_search_workers=1;s.parameters.max_time_in_seconds=5;st=s.solve(m);assert st==cp_model.OPTIMAL and round(s.objective_value)==best,(j,st,best);rows.append(dict(case=j,index=i,permutations=perms,k_min=best,CP=int(round(s.objective_value)),shared_target_counted_once=True))
 dump('TINY_RELEASE_AGREEMENTS1230',dict(utc=utc(),status='PASS',cases=30,rows=rows,scope='Two3-cell hostprefixes, fixed orientation and restricted6-or-fewer physical naming pool; actual hoststate and publicatlas equations. This tests exact targetcost and fullstate semantics, not full-size unknown-key power.'))
if __name__=='__main__':run_tiny()
