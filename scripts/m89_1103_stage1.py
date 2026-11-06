"""Freeze and price exact Noita design inversion before Eye permission."""
from m89_1103_science import *

def faults():
 rows=[]
 for i in range(4):
  d=read(ROOT/f'generated/bs1094/inputs/RESIST_gate_plant{i}_call.json');ct=d['ciphertext'];m=d['recipe']
  p=dict(n=83,bank=m['bank'],starts=SWITCH,late=49,phases=[0]*9,tail=[0]+[(7*b+1)%56 for b in range(1,9)],early=[list(range(83)) for _ in range(9)])
  T=literal(p,L);assert fixed_tables(T,ct,83)['verdict']=='SAT'
  for name,a,z in [('F',(4,30),(2,31)),('F2',(4,66),(4,126))]:
   assert not set(T[a[0]][a[1]])&set(T[z[0]][z[1]])
   child=copy.deepcopy(ct);child[z[0]][z[1]]=child[a[0]][a[1]];assert child[z[0]][z[1]]!=ct[z[0]][z[1]]
   r=fixed_tables(T,child,83);assert r['verdict']=='UNSAT'
   rows.append(dict(case=i,fact=name,coordinates=[a,z],glyph=child[a[0]][a[1]],changed_cells=1,verdict=r['verdict'],fixed_parameters=p,bank_intersection=[]))
 write(R/'FAULTS1103.json',dict(status='PASS',cases=rows,qualification='Fixed-parameter C0 controls. Free C0 deliberately admits F and F2 for some banks/phases; no claim that either pair alone refutes the whole class.'))

def main():
 clock('stage1_price_before');assert read(R/'REDUCED1103.json')['status']=='PASS';assert read(R/'FRESH_CONTROLS1103.json')['status']=='PASS';faults();build_detectors()
 definition=dict(classes={
 'C0':dict(name='PHASE_BANK',ring=83,bank_size=27,bank='Any cyclic independent 27-subset. Choose an occupied anchor as coordinate0; all shared static chart freedom is absorbed into the injective glyph sites.',clock='q=t+p_b*1[t>=s_b] mod83; independent body reset. s_b ranges from [49,49,25,6,10,6,21,21,21] through49; p_b in0..82; B intersect(B+1+p_b) empty ensures the insertion boundary has no doubles.',late_chart='At49, fix B+49+p_b pointwise. Order its complement by ((x*x+(b+1)*x)%83,x); rotate by a free k_b in0..55, with k_0=0. This strictly extends the1094 fixed7b+1 rotation and includes all gated REED16/ROTOR4/OFFSET4 rotations. One common static chart before these public late charts.',early_chart='Identity.'),
 'C1':dict(name='BODY_CHART',extends='C0',early_chart='At s_b, compose a free static site permutation E_b after the late chart if active. E_b fixes B+s_b+p_b pointwise. This contains the1102boundary-fixing swaps and strictly more.',coupling='Every body uses the SAME glyph site X_g. Its preimage through E_b and the late chart must lie in B+q. Because the bank, phases, shared prefix, fixed boundary sites and late rule remain coupled, this does not reduce to independent per-body Hall tests.')},
 injectivity='One distinct site X_g per observed glyph; all83labels therefore form a full bijection. No plaintext letters, source naming or selector.',framing='933 independent body clocks; conventional header events retained; no Eye access yet.',opening='Switches are strictly after each required fork; E1/W1 charts/clocks coincide through48, preserving the49mask. True source forks remain at2/5/9/20/24.',gauge='Common physical chart absorbed into X. Bank anchor normalized to0. Extra source-order rotations are not silently quotiented; exact full output-table signatures deduplicate any enumeration.',containment='All351gated1094bankmembers and all48gated1098REED16/ROTOR4/OFFSET4members specialize C0. All3538phase and1778early-swap1102members specialize C0/C1 respectively. Literal specialization431members is checked, including32sampled1102.',enumeration='Block complete design parameter tuples, not naming. Deduplicate full ordered table signatures before class counts. Stop at2^20distinct designs,600seconds/call; caps UNKNOWN. Unused raw parameter aliases are not distinct designs.',price_plan=dict(calls_per_class=['fresh first plant','fresh second plant','strict first-plant parent null'],cap_seconds=90,solution_limit=2,pass_rule='Every first-decision call must resolve SAT/UNSAT; two-solution price measured when SAT; measured calls must support a <600second Eye-call forecast. Any UNKNOWN first decision yields INVERSION_FAIL; Eye inversion forbidden then. No claim that finding two solutions completes enumeration.'),files=[pin(ROOT/'scripts'/f) for f in ['m89_1103_inversion.py','m89_1103_science.py','m89_1103_controls.py','m89_1103_stage1.py']],controls=[pin(R/f) for f in ['REDUCED1103.json','SETTLED_CONTROLS1103.json','FRESH_CONTROLS1103.json','FAULTS1103.json']])
 write(R/'INVERSION1103.json',dict(status='FROZEN_BEFORE_PRICE_AND_EYE',**definition));checkpoint('stage1 freeze exact C0 C1 encoders and control receipts before price')
 rows=[]
 for kind,indices in [('C0',[0,1]),('C1',[4,5])]:
  parent=read(G/f'controls/fresh{indices[0]}.json')['ciphertext'];child,cert=make_null(None,parent,1103030000+indices[0]);np_=G/f'controls/price_null_{kind}.json';write(np_,dict(ciphertext=child));write(R/f'PRICE_NULLCERT_{kind}_1103.json',cert)
  for label,ct in [(f'plant{i}',read(G/f'controls/fresh{i}.json')['ciphertext']) for i in indices]+[('null',child)]:
   clock('stage1_price_call_before',kind=kind,packet=label)
   r=solve(ct,kind,cap=90,count=2);out=G/f'outputs/price_{kind}_{label}.json';write(out,r)
   row=dict(kind=kind,packet=label,verdict=r['verdict'],seconds=r['seconds'],parameter_solutions=r['count_lower_bound'],count_complete=r['count_complete'],solver_status=r['solver_status'],output=pin(out));rows.append(row)
   write(R/'INVERSION_PRICE1103.json',dict(status='IN_PROGRESS',rows=rows));clock('stage1_price_call_complete',**{k:v for k,v in row.items() if k!='output'})
 ok=all(r['verdict']!='UNKNOWN' and r['seconds']<600 for r in rows)
 write(R/'INVERSION_PRICE1103.json',dict(status='INVERSION_PASS' if ok else 'INVERSION_FAIL',rows=rows,forecast_under_600=ok,reason=None if ok else 'One or more Eye-sized exposed synthetic first decisions remain UNKNOWN at90seconds. No resolved decision-time or enumeration-time forecast under10minutes can be justified for both classes.',stage2_permission=ok,stage3_branch='Full core list' if ok else 'F and F2 screens only; no Eye class inversion permitted',control_status='PASS',early_scope='No Eye content read or hashed.'))
 clock('stage1_complete',status='INVERSION_PASS' if ok else 'INVERSION_FAIL');checkpoint('stage1 seal exact inversion price and permission branch')

if __name__=='__main__':main()
