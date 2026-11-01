print('785_STAGE1_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common785 import *
clock('stage1_before')
def M(n,j):return math.factorial(n)//(math.factorial(n-2*j)*2**j*math.factorial(j)) if 2*j<=n else 0
counts=[]
for cell,(law,a,d,nn) in CELLS.items():
 n=11
 if law=='R':act=M(5,1)*M(6,1);bank=1
 else:act=M(a,1)*M(n-a,1);bank=a*n*math.comb(n-a,a)//(n-a)
 key=math.factorial(n)*bank*act**a
 counts.append(dict(cell=cell,n=n,a=a,d=d,k=2,actions_per_letter=act,action_bits=math.log2(act),ordered_cyclic_banks=bank,deck=math.factorial(n),labelled_keys=key,key_bits=math.log2(key)))
for a in [27,30]:
 for k in [4,6,8]:
  act=M(41,k//2)*M(42,k//2);counts.append(dict(cell='N83_R',n=83,a=a,k=k,actions_per_letter=act,action_bits=math.log2(act),labelled_keys=math.factorial(83)*act**a,key_bits=math.log2(math.factorial(83)*act**a)))
save('DESCRIPTION_COUNTS.json',dict(rows=counts,meaning='Abstract labelled descriptions, not recoverable entropy or finite PRNG support; d fixed adds no key choices. I includes cyclic bank origin.',model518_reference={'N11A3_action_upper_bits':66.30,'N11A3_recipe_upper_bits':91.55,'N11A4_action_upper_bits':79.67,'N11A4_recipe_upper_bits':104.92},rail_allocation='X5 and complement6 including site10, not two five-site rails plus a separately fixed site'))
hist=json.loads((FAIR/'FINAL_LABEL.json').read_text());census=json.loads((FAIR/'CENSUS_ROWS.json').read_text());import statistics
summary={cell:{m:hist['summary'][cell][m]['hits'] for m in ['kissat404','sampler']} for cell in ['OPEN_A4','CLOSED_A4','OPEN_A3','CLOSED_A3']}
medians={cell:statistics.median(r['unique_classes'] for r in census if r['cell']==cell and r.get('fresh')) for cell in summary}
save('LEAD_ARITHMETIC.json',dict(historical_first_classes=summary,historical_unique_medians=medians,rail_N83=[r for r in counts if r['n']==83],K0_recipe_per_letter_bits=8*math.log2(math.comb(83,2)),qualification='N83 rail numbers confirmed. Earlier read-register rungs exist; ciphertext-only open delayed R/I rung not found in named prior inputs. Omega values are owner-provided facts, not recalculated from eyes.'))
earlier=[]
for dr in ['lf_reader_known_text_rung_20261029','lf_reader_known_text_cnf_benchmark_20261029']:
 pk=json.loads((REPO/'results'/dr/'PILOT.json').read_text());rr=pk['rows'];earlier.append(dict(path=dr,decision=pk.get('decision'),passed=pk.get('passed',pk.get('pass')),rows=[{k:r.get(k) for k in ['mode','n','a','fraction','lengths','type','status','classes_found','first_search_s','search_s']} for r in rr],scope='known plaintext; LF4 uses three-letter history, not delayed action FIFO'))
save('EARLIER_RUNGS.json',earlier)
save('PROJECTIONS.json',dict(frozen_before_search=True,counts=read('PROTOCOL.json')['projection'],reason='Small formal action menu helps CNF; FIFO weakens local constraints; IRREG lacks full-rail parity shortcut. Projection is descriptive and not a gate.'))
clock('stage1_arithmetic_checkpoint')
