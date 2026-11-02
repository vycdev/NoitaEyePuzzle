"""Report-only old898 Finnish rescoring; no search and no gate regrading."""
from common902 import *
def packet_score(pt,A,lp):
 return math.fsum(float(lp[((b[i-3]*A+b[i-2])*A+b[i-1])*A+b[i]]) for b in pt for i in range(3,len(b)))
def run():
 t=time.monotonic();old=ROOT/'results/small_key_solver_20261102';lp=np.load(old/'generated/lm30.npy');cal=[]
 for line in (G/'calibration_packets.jsonl').open():
  p=json.loads(line)
  if p['row']['A']==30:cal.append(packet_score(p['plaintext'],30,lp))
 floor=min(cal);d=read(R/'DIAGNOSIS.json');rs=[]
 for stage,case in [('pilot','pilot_4_PLANT'),('gate','gate_2_PLANT')]:
  p=read(old/'generated'/f'{stage}_answers'/f'{case}.json');s=packet_score(p['plaintext'],30,lp)
  rs.append(dict(case=case,old_898_model_score=s,old_floor=read(old/'SCORE30.json')['threshold'],old_model_out_of_sample_C_floor=floor,margin=s-floor,passes=s>=floor,calibration_n=384,report_only=True))
 d['same_898_model_new_C_floor']=rs
 for r in d['new_floor_rescore']:r.pop('old_model_new_floor_margin',None);r.pop('warning',None)
 d['source_qualification']='REAL and NONE are both759 Gibbs sources with different equality geometry and book-specific models. A lexical test must distinguish these actual inherited sources; a natural-text FRR claim would be invalid.'
 write(R/'DIAGNOSIS.json',d);charge('report_only_old_Finnish_rescore',time.monotonic()-t);checkpoint('stage0_report_only_rescore_complete',rows=rs,seconds=time.monotonic()-t)
if __name__=='__main__':run()
