import json,hashlib,random,statistics,sys,csv
from fractions import Fraction as F
from pathlib import Path
O=Path(__file__).resolve().parent;G=O/'generated';P=json.loads((O/'PROTOCOL.json').read_text());K=P['knots']
def exact(x):return str(x.numerator)+'/'+str(x.denominator)
def predict(x):
 if x<=K[0][0]:return F(K[0][1])
 if x>=K[-1][0]:return F(K[-1][1])
 for (a,p),(b,q) in zip(K,K[1:]):
  if a<=x<=b:return F(p)+(F(q)-F(p))*F(x-a,b-a)
 raise ValueError('rank')
def sha(x):return hashlib.sha256(x).hexdigest()
def canonical(q):return json.dumps(q,sort_keys=True,separators=(',',':')).encode()
def export(packets):
 rows=[]
 for q in packets:
  rank=q['score']['rank'];pred=predict(rank);c=q['c'];rows.append(dict(group=q['group'],language=q['language'],c=c,rank=rank,pred=exact(pred),packet_sha=sha(canonical(q))))
 rows.sort(key=lambda q:(q['group'],q['c']));return {'rows':rows,'footer':sha(canonical(rows))}
def finalizer(doc,packets):
 rows=doc['rows'];assert doc['footer']==sha(canonical(rows)),'footer'
 assert len(rows)==192 and len(packets)==192,'count'
 assert {(q['group'],q['c']) for q in rows}=={(g,c) for g in range(8,40) for c in range(6)},'grid'
 expected=export(packets);assert rows==expected['rows'],'provenance or prediction'
 assert all(q['language']==('en' if q['group']%2==0 else 'fi') for q in rows),'language'
 rr=random.Random(266000000);draws=[[rr.randrange(32) for _ in range(32)] for _ in range(2000)]
 def ci(v):
  z=sorted(sum(v[i] for i in d)/32 for d in draws);return [z[49],z[1949]]
 cells=[]
 for c in range(6):
  v=sorted((q for q in rows if q['c']==c),key=lambda q:q['group']);assert len(v)==32
  e=[F(q['pred'])-F(c,10) for q in v];success=[int(abs(x)<=F(7,100)) for x in e];conf=[sum(min(range(6),key=lambda j:(abs(F(q['pred'])-F(j,10)),j))==j for q in v) for j in range(6)]
  cells.append({'c':c/10,'within_07':sum(success),'EN':sum(success[::2]),'FI':sum(success[1::2]),'MAE_exact':exact(sum(map(abs,e))/32),'bias_exact':exact(sum(e)/32),'rank_range':[min(q['rank'] for q in v),max(q['rank'] for q in v)],'confusion':conf,'conditional_group_bootstrap95':{'success_fraction':ci(success),'MAE':ci(list(map(lambda x:float(abs(x)),e))),'bias':ci(list(map(float,e)))}})
 return {'status':'PASS' if all(cells[c]['within_07']>=26 for c in (2,3,4)) else 'MISS','cells':cells,'groups':32,'packets':192,'intervals':'2000 group bootstrap, fixed trained curve; conditional and descriptive'}
def report(result):
 return 'Q4 condition I: '+result['status']+'; counts '+str([result['cells'][i]['within_07'] for i in (2,3,4)])+'; 32 groups, 192 packets.'
def main():
 packets=[json.loads(x) for x in (G/'main_packets.jsonl').open()];doc=export(packets);result=finalizer(doc,packets);(O/'EXPORT.json').write_text(json.dumps(doc,indent=2)+'\n');(O/'RESULTS.json').write_text(json.dumps(result,indent=2)+'\n');(O/'REPORT_CORE.txt').write_text(report(result)+'\n')
if __name__=='__main__':main()
