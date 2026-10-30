"""Frozen supplement renderer; all numerical reduction uses rehearsed aggregate."""
from analysis739 import *
from run739 import compact_table

def supplement(rs,arms):
 z=aggregate(rs);out=['|Scope|Arm|Omega median [2.5%,97.5%]|Median O+V|J median|S2 median|E8 median|Occupancy bins1-4/5-8/9-16/17-32/33-64|13-run groups / runs|Exact mask|E with E8<=.227 [exact95%]|H|','|---|---|---|---:|---:|---:|---:|---|---|---|---|---|']
 for scope in ('all','en','fi'):
  for a in ORDER:
   if a not in arms or a not in z[scope]:continue
   v=z[scope][a];f=v['features'];q=f['Omega']['overall'];cells=[scope,a,str(q['median'])+' ['+str(q['q025'])+', '+str(q['q975'])+']',f['gap_total']['overall']['median'],f['J']['overall']['median'],f['S2']['overall']['median'],f['E8']['overall']['median'],' / '.join(str(v['occupancy_pooled'][b]) for b in T.BINS),str(v['run13']['count'])+' / '+str(v['run13_total']),v['exact_mask']['count'],str(v['E_and_E8_le_227'])+' '+str(v['E_and_E8_le_227_exact95']),v['H']];out.append('|'+ '|'.join(map(str,cells))+'|')
 return '\n'.join(out)+'\n'

def rehearse():
 from preblock_extra739 import primitive,enrich,coherent
 rr=[enrich(r) for r in primitive('CANDIDATE')];[coherent(r) for r in rr];text=supplement(rr,['K0',ARMS[0],ARMS[0]+'_NULL']);assert text==supplement(json.loads(json.dumps(rr,sort_keys=True)),['K0',ARMS[0],ARMS[0]+'_NULL']);save('SUPPLEMENT_RENDERER_CONTROL.json',dict(status='PASS',same_primitive_fixture_receipt='FINALIZER_CONTROLS.json',rendered=text));seal('PRE_BLOCK_SEAL.json')
if __name__=='__main__':
 if sys.argv[1]=='rehearse':rehearse()
 else:
  stage=sys.argv[1];rr=list(rows(G/stage/'rows.jsonl'));(D/(stage.upper()+'_SUPPLEMENT.md')).write_text(supplement(rr,ORDER))
