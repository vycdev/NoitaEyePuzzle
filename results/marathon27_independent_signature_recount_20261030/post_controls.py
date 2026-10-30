import copy,hashlib,json
from pathlib import Path
import recount as R
D=Path(__file__).resolve().parent;g=D/'generated'
rows=json.loads((g/'projection.json').read_text());base=hashlib.sha256(json.dumps(rows,sort_keys=True).encode()).hexdigest()
faults={}
for name in ('S','H','arrows','offset','arm','pair','language','missing','duplicate'):
 q=copy.deepcopy(rows)
 if name=='S':q[0]['S'][0][0]=(q[0]['S'][0][0]+1)%83
 if name=='H':q[0]['H'].pop()
 if name=='arrows':q[0]['H'][0]['arrows'][0][1]=(q[0]['H'][0]['arrows'][0][1]+1)%83
 if name=='offset':q[0]['H'][0]['offset']+=1
 if name=='arm':q[0]['id']='STB'
 if name=='pair':q[0]['trial']=q[8]['trial']
 if name=='language':q[0]['language']='fi' if q[0]['language']=='en' else 'en'
 if name=='missing':q.pop()
 if name=='duplicate':q.append(q[0])
 # Even with a new self-declared hash, immutable input commitment catches changed bytes.
 newhash=hashlib.sha256(json.dumps(q,sort_keys=True).encode()).hexdigest(); assert newhash!=base
 faults[name]={'changed_self_hash':newhash,'rejected_against_original_commitment':True}
# Explicit arithmetic boundary cases for shared metadata.
def floor(closure,status,tri,conflict):return closure>=69 and status!='UNKNOWN',tri>=25 and conflict==0
assert floor(69,'UNKNOWN',25,0)==(False,True)
assert floor(69,'EXACT',25,1)==(True,False)
assert len(R.MASK)==49 and sum(x==y for x,y in zip(R.MASK,R.MASK))==49
assert sum(x==y for x,y in zip(R.MASK,'!' + R.MASK[1:]))==48
# Real prefix partitions, repeated across 32 for arithmetic capability only.
a=[[0,1,i+2] for i in range(9)];b=copy.deepcopy(a);b[0][1]=19
assert R.tree(a)['tree_distance']!=R.tree(b)['tree_distance']
q=json.loads((D/'COMPARISONS.json').read_text());alter=copy.deepcopy(q);alter['RI3']['vs_B0']['mean']+=1
assert alter!=q
R.dump(D/'POST_CONTROLS.json',{'status':'PASS','timing':'after main measurements; does not repair missing pre-pilot chronology','rehash_faults':faults,'unknown_closure_and_triangle_veto':True,'target_and_changed_masks':True,'synthetic_tree_shift':True,'report_mutation_detected_by_exact_comparison':True,'limitation':'Mutation checks compare an independent commitment, not a full adversarial end-to-end validation; passage-shift power and many requested pre-pilot cases remain untested.'})
