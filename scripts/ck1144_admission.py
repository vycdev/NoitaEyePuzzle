"""Ordered COUNTGATE, existential F, unchanged1054, and exact49 admission."""
from ck1144_solver import *
import ctypes
_LIB=None

def arr(v):return (ctypes.c_int*len(v))(*v)
def prepare():
 global _LIB
 src=ROOT/'scripts/ck1144_metrics.cpp';src.write_bytes((ROOT/'scripts/m96_1141_metrics.cpp').read_bytes())
 subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(src),'-o',str(G/'metrics.dylib')],check=True)
 _LIB=ctypes.CDLL(str(G/'metrics.dylib'));_LIB.cy_metrics.argtypes=[ctypes.c_void_p]*3+[ctypes.c_int,ctypes.c_void_p]

def measures(ct):
 out=(ctypes.c_int*(8+len(COPIES)))();assert _LIB.cy_metrics(arr(sum(ct,[])),arr(list(map(len,ct))),arr(sum(map(list,COPIES),[])),len(COPIES),out)==0
 keys=['detected','non_identity','merged','closures','raw_closures','noncommuting','defined_comparisons','copies_found'];C=collections.Counter(sum(ct,[]));N=sum(map(len,ct))
 return dict(zip(keys,map(int,out[:8])))|dict(lengths=list(map(len,ct))==L,forks=sum(lcp(ct[i],ct[j])==f for i,j,f in TREE),mask49=[a==b for a,b in zip(ct[0][:49],ct[1][:49])]==MASK,doubles=sum(a==b for r in ct for a,b in zip(r,r[1:])),labels=len(C),pearson=sum((C[g]-N/83)**2/(N/83) for g in range(83)),max_count=max(C.values()))
NS={};defs(ROOT/'scripts/cy1135_measure.py',{'invariant_checks'},NS)
checks=NS['invariant_checks']

def run():
 clock('stage2_admission_before');prepare();counts={r['label']:r for r in read(R/'COUNTGATE1144.json')['reports']};rows=[]
 for p in read(R/'OPENING_PROOFS1144.json')['rows']:
  row=dict(host=p['host'],variant=p['variant'],opening_status=p['status'],kill=[])
  if p['status']!='COMPATIBLE':row.update(verdict=p['status'],kill=['opening_proof_or_reset_alias']);rows.append(row);continue
  c=counts[p['host']+'__'+p['variant']];row.update(countgate=c['admitted'],N=c['N'],mechanical_bits=c['mechanical_bits'],naming_bits=c['naming_bits'],extra_bits_to_1140=c['extra_bits_against_1140'],expected49=c['expected_random_survivors49'],expected1027=c['expected_random_alias_classes1027'])
  if not c['admitted']:row.update(verdict='COUNTGATE_REJECT',kill=['E49_below_one']);rows.append(row);continue
  d=descriptor(p['host']);v=p['variant'];w=read(ROOT/p['witness']['path']);ct=w['ciphertext'];F=next((dict(body=b,other_body=a,clock=t,other_clock=t+1,glyph=ct[b][t],source_ranks=[w['plaintext'][b][t],w['plaintext'][a][t+1]]) for b in range(9) for a in range(9) if b!=a for t in range(48) if ct[b][t]==ct[a][t+1]),None)
  assert F is not None,'NO_EXISTENTIAL_F_WITNESS';assert literal(d,v,w['key'],w['plaintext'])==ct
  row['UNARY_SCREEN1100_F']=dict(admits_F=True,witness=F,complete_physical_packet=p['witness'],scope='Positive existential witness, not a marginal reach relaxation; no key fitted to Eye facts.')
  cases=[]
  for i in range(2):
   a=read(G/f'answers/development{i}.json');cy=encode(d,v,a['key'],a['plaintext']);assert literal(d,v,a['key'],a['plaintext'])==cy;ms=measures(cy);ck=checks(ms);op=G/f'outputs/admission_{v}_{i}.json';write(op,dict(ciphertext=cy,metrics=ms,checks=ck));cases.append(dict(case=i,metrics=ms,checks=ck,artifact=pin(op)))
  row['cases']=cases;bad=sorted({k for c in cases for k,val in c['checks'].items() if not val})
  if bad:row.update(verdict='1054_SOURCE_CONTRACT_REJECT',kill=bad)
  else:
   row['own_first49']=dict(status='SAT_FOR_EVERY83ARY49STRING',proof='All variants reset the first body. Its first49phases are distinct0..48. Fixsource0 and assignk_t=g_t-B[0]mod83. No priorbody exists; alllater sources remain existential. This is an exact constructive decision, without any Eye glyph reconstruction.')
   row['MASKSAT']=dict(status='SAT',full49_mask=True,complete_chained_witness=p['witness']);row.update(verdict='ADMITTED')
  rows.append(row);print('ADMISSION',v,row['verdict'],row['kill'],flush=True)
 admitted=[r['variant'] for r in rows if r['verdict']=='ADMITTED'];selected=admitted[:6]
 # Reset is a control, not part of the new-pair admission count.
 reset=[]
 for i in range(2):
  a=read(G/f'answers/development{i}.json');ms=measures(encode(descriptor(HOSTS[0]),'RESET',a['key'],a['plaintext']));assert all(checks(ms).values());reset.append(dict(case=i,metrics=ms,checks=checks(ms)))
 write(R/'KILL_TABLE1144.json',dict(status='COMPLETE',rows=rows,admitted=admitted,selected=selected,counts=dict(collections.Counter(r['verdict'] for r in rows)),reset_controls=reset,synthetic_only=True,scope='1054 rejects the fixed verbatim-window source/design contract, not the abstract carry mechanism. COUNTGATE rejects the narrow paid key menu, not all larger namings. No cap is an exclusion.'))
 clock('stage2_complete',admitted=admitted,selected=selected);checkpoint('stage2 ordered admission kill table and paid-bit accounting')
if __name__=='__main__':run()
