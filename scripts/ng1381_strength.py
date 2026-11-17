"""Sound negative controls on existing synthetic toy/known-key cases only."""
from ng1381_run import *
def emit_input(tag,base,states,edges,obs,bankpath,q=None,msgs=None):
 p=parse_input(base);n=p['n'];a=p['a'];old=Path(base).read_text().splitlines();head=old[0].split();head[3]='30'
 lines=[' '.join(head),' '.join(map(str,q if q is not None else p['q']))]+[' '.join(map(str,row)) for row in p['T']]
 lines+=[f'{states} {len(edges)} {len(obs)}']+[' '.join(map(str,z)) for z in edges+obs]+['0']
 cs,cr=(p['ciphertext'],p['crib']) if msgs is None else msgs
 lines+=[str(len(cs))]
 for ct,known in zip(cs,cr):lines+=[' '.join(map(str,[len(ct),*ct,*[-1 if x is None else x for x in known]]))]
 lines+=old[-5:-3]+[str(bankpath)]+old[-2:];ip=G/'inputs'/(tag+'.txt');ip.write_text('\n'.join(lines)+'\n');return ip

def run():
 began=clock('STRENGTH_BEGIN')
 # Update the prefix observation graph along with the changed emitted card.
 base=BR/'inputs/ROUND_EN1.txt';p=parse_input(base);ct=[r[:] for r in p['ciphertext']];ct[0][1]=(ct[0][1]+1)%29;edges=[];obs=[];states=1
 for cts,cr in zip(ct,p['crib']):
  state=0
  for t,x in enumerate(cr):
   if x is None:break
   obs.append([state,p['readers'][x],cts[t]]);edges.append([state,states,x]);state=states;states+=1
 bp=G/'banks/EMIT_IMPOSSIBLE.bank';bankwrite(bp,[[tuple(r)] for r in truth('EN1')['key']['T']],29)
 ip=emit_input('EMIT_IMPOSSIBLE',base,states,edges,obs,bp,msgs=(ct,p['crib']))
 s=probe_bank('EMIT_IMPOSSIBLE',ip,bp,30)
 checkpoint('STRENGTH_CHANGED_EMIT_SOUND',exact_single_row_impossible=True,status=s['status'],all_other_rows_and_names_supplied=True,deleted_by_ordinary_root=s['rows_deleted'],deleted_beyond_root=s['rows_deleted_by_probing'],expected='UNSAT after one emitted card changed; exact one-row physical replay disagrees',correction='Earlier IMPOSSIBLE_SOURCE changed ciphertext but retained stale prefix observations. It is superseded by this rebuilt prefix graph; no main settings changed.')
 # Analytic exact single-row test: return to the anchored Q state after k
 # repeated actions. A row is impossible iff its action^k moves anchor0.
 base=LB/'inputs/TOY_MULTI_BEAM.txt';p=parse_input(base);banks=bankread(LB/'banks/toy.bank');true=read(G/'outputs/TOY7_N0P0.json')['certified_best']['T'][1];F=[(x+1)%7 for x in true];z=list(range(7));k=0
 while True:
  z=[z[v] for v in F];k+=1
  if z==list(range(7)):break
  assert k<420
 impossible=[]
 for row in banks[1]:
  ff=[(v+1)%7 for v in row];v=0
  for _ in range(k):v=ff[v]
  if v!=0:impossible.append(row)
 assert impossible
 bp=G/'banks/LEGAL_IMPOSSIBLE_ROW.bank';bankwrite(bp,banks,7);edges=[[j,(j+1)%k,1] for j in range(k)];q=[-1]*7;q[0]=0
 ip=emit_input('LEGAL_IMPOSSIBLE_ROW',base,k,edges,[],bp,q=q,msgs=([],[]));s=probe_bank('LEGAL_IMPOSSIBLE_ROW',ip,bp,120);after=bankread(ROOT/s['bank']['path'])
 checkpoint('STRENGTH_LEGAL_ROW',exact_single_row_impossible_rows=len(impossible),deleted_impossible=sum(r not in after[1] for r in impossible),true_row_survived=tuple(true) in after[1],probe_deleted=s['rows_deleted_by_probing'],root_deleted=s['rows_deleted']-s['rows_deleted_by_probing'],rounds=s['round_count'],status=s['status'],test='Exact action^k anchor return on existing7card rows; Q0=0. Legal wrong rows, no invalid permutation injected.',row_true=true,k=k)
 # Recheck the exhaustive finite truth in a timed/reaped verifier child.
 x=load_run('TOY7_N0P0');expected=textset(x);spec=G/'inputs/VERIFY_TOY_BRUTE.json';write(spec,dict(brute=True,source=str(base),expected=[b.hex() for b in sorted(expected)]));x=calls([dict(tag='VERIFY_TOY_BRUTE',input=ROOT/'scripts/ng1381_verify.py',binary=Path(sys.executable),cap=60,args=[str(spec)])])[0]
 checkpoint('STRENGTH_END',seconds=clock('strength_end')-began,brute_timed_child=read(x['op']))
if __name__=='__main__':run()
