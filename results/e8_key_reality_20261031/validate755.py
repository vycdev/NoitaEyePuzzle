import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from campaign755 import *
import importlib.util
def loadmodule(name,path):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def indep_e8(S):
 # Independent row-free return ratio; no pinned reducer or lag counter used.
 early=total=0
 for high in range(1,9):
  for low in range(high):
   a,b=S[high],S[low];f=0
   while f<min(len(a),len(b)) and a[f]==b[f]:f+=1
   if not 0<f<min(len(a),len(b)):continue
   for pos in range(f+1,min(f+33,len(a),len(b))):
    if a[pos]==b[pos]:total+=1;early+=pos-f<=8
 return early/total if total else None

def validate_all():
 clock('validation_before');seal=json.loads((D/'PRE_STAGE2_SEAL.json').read_text());changed=[n for n,h in seal['pins'].items() if hashlib.sha256((D/n).read_bytes()).hexdigest()!=h];assert not changed,changed
 samples=json.loads((G/'validation_packets.json').read_text());slowmod=loadmodule('slow748_owned_validation',ROOT/'results/sticky_class_dose_20261030/slow748.py');slow=[]
 for q in samples:
  H=slowmod.slow_detect(q['S']);assert canon(sorted(H,key=canon))==canon(sorted(A.detect(q['S']),key=canon));bfs=A.graph(H,True);uf=A.graph(H);assert bfs==uf;slow.append({'language':q['language'],'key_index':q['key_index'],'source_index':q['source_index'],'R':bfs['R'],'J':bfs['J'],'M':bfs['M'],'passages':len(H)})
 assert len(slow)==16
 server=Server();replays=[];objects=json.loads((G/'rectangle_objects.json').read_text())
 try:
  for q in samples:
   if q['key_index']>=4:continue
   l=q['language'];j=q['key_index'];i=q['source_index'];k=server.call({'mode':'keys','A':len(q['key']['read']),'trials':[q['key_trial']]})[0];s=server.call({'mode':'sources','trials':[q['source_trial']]})[0];r,new=packet(k,s,l,'rectangle',j,i);assert digest(new)==digest(q);replays.append({'language':l,'key':j,'source':i,'object_hash':digest(new)})
 finally:server.close()
 assert len(replays)==8
 selected=[];screen=json.loads((G/'screen_objects.json').read_text());sels=json.loads((G/'late_selection.json').read_text())
 for l in LANGS:
  for rank,k in enumerate(sels[l]['selected_keys']):
   legal(k['key']);vals=[]
   for sq in screen['sources'][l]:vals.append(indep_e8([codec(k['key'],p) for p in sq['source']['pt']]))
   mean=math.fsum(vals)/len(vals);assert abs(mean-sels[l]['selected_means'][rank])<1e-14;selected.append({'language':l,'key_trial':k['trial'],'mean':mean,'legal':True})
 # Independent sum-of-squares projection of every finite component and exact half identity.
 rows=readrows(G/'rectangle_rows.jsonl');z=json.loads((D/'RECTANGLE.json').read_text());err=0
 for l in LANGS:
  for f in METRICS:
   a=matrix(rows,l,f);s,k=a.shape;flat=a.ravel();g=float(flat.sum()/(s*k));rk=float(np.dot(a.sum(0)/s,a.sum(0)/s)/k-g*g);rs=float(np.dot(a.sum(1)/k,a.sum(1)/k)/s-g*g);tot=float(np.dot(flat,flat)/(s*k)-g*g);ri=tot-rs-rk;want=k/(k-1)*(rk-ri/(s-1));err=max(err,abs(want-z['languages'][l][f]['signed']['key']))
 assert err<1e-8
 empty=G/'empty_rebuild';empty.mkdir(exist_ok=False);(empty/'rows.jsonl').write_text(''.join(canon(r)+'\n' for r in rows));rebuilt=rectangle_summary(readrows(empty/'rows.jsonl'),objects['keys']);assert canon(rebuilt)==canon(z);(empty/'RECTANGLE.json').write_text(canon(rebuilt))
 held=readrows(G/'held_rows.jsonl');n=len(sels['en']['selected_keys']);hs=paired_stats(group_mats(held,n));old=json.loads((D/'HELD.json').read_text());assert all(canon(v)==canon(old[k]) for k,v in hs.items());details={}
 for f in ['S2','E8',*BINS,'J',*FLOORS,'joint','C5']:
  details[f]=paired_stats({l:(matrix(held,l,f)[:,:n],matrix(held,l,f)[:,n:]) for l in LANGS},seed=755960000,perms=10000)
 olddetails=json.loads((D/'HELD_DETAILS.json').read_text());assert all(canon(v)==canon(olddetails[k]) for k,v in details.items());corner=readrows(G/'corner_rows.jsonl');cr=corner_result({l:(matrix(corner,l,'C5')[:,:32],matrix(corner,l,'C5')[:,32:]) for l in LANGS});assert canon(cr)==canon(json.loads((D/'CORNER.json').read_text()))
 save('VALIDATION.json',{'status':'DONE','slow_detector_BFS':slow,'seed_object_replays':replays,'selected_key_independent_means':selected,'component_projection_max_error':err,'empty_canonical_rectangle_rebuild':True,'held_tables_intervals_permutations_rebuild':True,'corner_exact_rebuild':True,'frozen_code_changed':changed,'all_physical_packets_runtime':sum(json.loads((D/(s+'_PACKETS.json')).read_text())['packets'] for s in ['RECTANGLE','SCREEN','SPIKES','HELD','CORNER'])+512,'raw_Eye_reads':0,'Eye_receipt_read':'Stage6 only'})
 clock('validation_checkpoint');print('VALIDATION_DONE',flush=True)
if __name__=='__main__':validate_all()
