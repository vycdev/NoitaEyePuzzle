from common import *
def main():
 clock('Stage0 before saved PILOT structure dose response');src=ROOT/'results/static_label_bias_20261029/generated/pilot_packets.jsonl';dst=GEN/'dose_packets.jsonl'
 deadline=min(time.time()+2300,START.timestamp()+14400-600)
 if not dst.exists():node('stage0.cjs',[src,dst,deadline],'dose.log',2350)
 C=card();out=[]
 with (GEN/'dose_scores.jsonl').open('x') as f:
  for q in rows(dst):
   s=C.score(q)[0];s.update(id=q['id'],trial=q['trial']);out.append(s);f.write(json.dumps(s)+'\n')
 groups={k:[s for s in out if s['id']==k] for k in sorted({s['id'] for s in out})};assert len(groups)==14 and all(len(a)==64 for a in groups.values())
 z={k:dict(n=64,structure={t:dict(hits=sum(s['hits'][t] is True for s in a),unknown=sum(s['hits'][t] is None for s in a),pass_=sum(s['hits'][t] is True for s in a)>=7) for t in C.THRESHOLDS},joint=sum(s['joint'] is True for s in a),doubles=sum(s['doubles'] for s in a)) for k,a in groups.items()}
 save('STAGE0.json',dict(cells=z,order=list(C.THRESHOLDS),BASE_sanity=all(all(v['pass_'] for v in z[k]['structure'].values()) for k in ['BASE-m16','BASE-m20']),input=pin(src),descriptive_only=True));clock('Stage0 completed checkpoint')
if __name__=='__main__':main()
