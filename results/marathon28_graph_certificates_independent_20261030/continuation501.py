"""Pre-replay whole-route artificial instrument, then frozen historical replay."""
import copy, hashlib, json, pathlib, sys, time
import cert501 as C
import run501 as R
P=pathlib.Path(__file__).resolve().parent; D=P/'generated/continuation'
def writejson(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def fixtures():
 seq=list(range(26));rev=list(reversed(seq));rot=seq[1:]+seq[:1]
 S=[seq*4,seq+rev+rot+rev,seq*4]
 h0=R.passage(0,1,26,26,26,S);h1=R.passage(0,1,52,52,26,S)
 H=[copy.deepcopy(h0) for _ in range(12)]+[copy.deepcopy(h1) for _ in range(3)]
 H += [R.passage(0,1,0,0,26,S),R.passage(0,2,0,0,26,S),R.passage(1,2,0,0,26,S)]
 H += [R.passage(0,1,26,52,26,S),R.passage(0,1,52,26,26,S),R.passage(0,1,26,78,26,S)]
 return S,H,H[4:]
def measure(S,H):
 g=C.compute(S,H);C.verify(S,H,g);return g

def construct(S,H,loss):
 good=measure(S,H);bad=measure(S,loss)
 assert all(C.hits(good).values()),(good,C.hits(good))
 assert C.hits(good)['passages'] and not C.hits(bad)['passages']
 rows=[]
 for a in ('K0','SUM83','AFF83','HASH8','TAB83','LCG82'):
  for ctrl in (False,True):
   for trial in range(32):
    graph=bad if a=='HASH8' and not ctrl else good
    rows.append(dict(trial=trial,id=a+('_NULL' if ctrl else ''),S2=60,E8=.2,doubles=0,graph=graph))
 return rows

def consumer(rows,S,H,loss):
 out=[]
 for row in rows:
  g=row['graph'];C.verify(S,loss if row['id']=='HASH8' else H,g)
  h=C.hits(g);out.append({**row,'hits':h,'joint':all(h.values())})
 return out

def prepare():
 S,H,L=fixtures(); D.mkdir(parents=True,exist_ok=True);work=D/'instrument';work.mkdir(exist_ok=False)
 rows=construct(S,H,L);C.write(work/'certificates.jsonl',rows);rows=C.read(work/'certificates.jsonl')
 actual=consumer(rows,S,H,L);agg=R.aggregate(actual,True);original=R.aggregate(actual,False)
 assert sum(r['id']=='HASH8' and not r['hits']['passages'] for r in actual)==32
 assert agg['HASH8']['floor_hits']['passages']==0 and agg['HASH8']['joint_count']==0 and agg['HASH8']['verdict']=='NONE'
 assert agg['K0']['joint_count']==32 and agg['K0']['verdict']=='NULL_REACHES'
 # Compare the same fully passing baseline to all 32 individual losses.
 reference=[{**r,'graph':measure(S,H)} if r['id']=='HASH8' else r for r in rows]
 baseline=consumer(reference,S,H,H); before={(r['id'],r['trial']):r for r in baseline};changed=[r['trial'] for r in actual if r['id']=='HASH8' and before[(r['id'],r['trial'])]['hits']['passages'] and not r['hits']['passages']]
 assert len(changed)==32 and len(set(changed))==32
 expected=R.aggregate(baseline,True);assert expected['HASH8']['verdict']=='NULL_REACHES'
 comp={'loss_groups':changed,'baseline_hash8':expected['HASH8'],'loss_hash8':agg['HASH8']};writejson(work/'comparison.json',comp)
 report=R.render(agg);(work/'report.txt').write_text(report)
 forged=copy.deepcopy(rows[0]);forged['graph']['witnesses'][0]=[0,1];C.write(work/'false_witness.jsonl',[forged]);falsehash=C.digest(work/'false_witness.jsonl')
 try:C.verify(S,H,C.read(work/'false_witness.jsonl')[0]['graph']);raise RuntimeError('false witness accepted')
 except AssertionError:pass
 mut=report.replace('floors=0,', 'floors=32,',1);assert mut!=report;(work/'false_report.txt').write_text(mut);assert (work/'false_report.txt').read_text()!=R.render(R.aggregate(consumer(C.read(work/'certificates.jsonl'),S,H,L),True))
 rebuild=work/'empty_rebuild';rebuild.mkdir(); regenerated=construct(S,H,L);C.write(rebuild/'certificates.jsonl',regenerated);again=consumer(C.read(rebuild/'certificates.jsonl'),S,H,L)
 assert C.digest(work/'certificates.jsonl')==C.digest(rebuild/'certificates.jsonl')
 assert R.aggregate(again,True)==agg and R.aggregate(again,False)==original and R.render(R.aggregate(again,True))==report
 rebuilt_reference=[{**r,'graph':measure(S,H)} if r['id']=='HASH8' else r for r in regenerated]
 rebuilt_baseline=consumer(rebuilt_reference,S,H,H)
 rebuilt_before={(r['id'],r['trial']):r for r in rebuilt_baseline}
 rebuilt_changed=[r['trial'] for r in again if r['id']=='HASH8' and rebuilt_before[(r['id'],r['trial'])]['hits']['passages'] and not r['hits']['passages']]
 rebuilt_comp={'loss_groups':rebuilt_changed,'baseline_hash8':R.aggregate(rebuilt_baseline,True)['HASH8'],'loss_hash8':R.aggregate(again,True)['HASH8']}
 writejson(rebuild/'comparison.json',rebuilt_comp);(rebuild/'report.txt').write_text(R.render(R.aggregate(again,True)))
 assert C.digest(rebuild/'comparison.json')==C.digest(work/'comparison.json') and C.digest(rebuild/'report.txt')==C.digest(work/'report.txt')
 writejson(P/'CONTINUATION_INSTRUMENT.json',{'loss_groups_detected':len(changed),'good_actual_hits':C.hits(measure(S,H)),'loss_actual_hits':C.hits(measure(S,L)),'good_verdict':expected['HASH8']['verdict'],'loss_verdict':agg['HASH8']['verdict'],'false_witness_sha256':falsehash,'false_report_sha256':C.digest(work/'false_report.txt'),'both_rules':True,'empty_rebuild':True,'injected_graph_fields':False,'note':'32 copies of the same deterministic artificial graph; baseline versus loss, not independent stochastic trials.'})

def historical(mode):
 R.GEN=D/('rebuild' if mode=='rebuild' else 'replay');R.GEN.mkdir(exist_ok=True)
 for action in (('census','compare') if mode in ('census','rebuild') else ('pilot','pilot_compare')):
  sys.argv=['run501.py',action];R.main()
 if mode=='rebuild':
  for n in ('main','main_v2'):
   for f in (f'census_{n}.jsonl',f'compare_{n}.json',f'{n}_original.json',f'{n}_amended.json',f'{n}_original.txt',f'{n}_amended.txt'):
    assert C.digest(D/'replay'/f)==C.digest(D/'rebuild'/f),f
if __name__=='__main__':
 if sys.argv[1]=='prepare':prepare()
 else:historical(sys.argv[1])
