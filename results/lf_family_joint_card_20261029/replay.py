from common import *
from study import score,checkpins
def main():
 assert len(sys.argv)==2 and sys.argv[1].replace('_','').isalnum()
 tag=sys.argv[1];checkpins();clock('delivery replay '+tag+' before');receipts=[]
 for name in ['development','calibration','main']:
  jobs=json.loads((GEN/(name+'_jobs.json')).read_text());new=tag+'_'+name;qs=node(jobs,new);p=GEN/(new+'_scores.jsonl')
  with p.open('x') as f:
   for q in qs:f.write(json.dumps(clean(score(q)),separators=(',',':'))+'\n')
  for suffix in ['_packets.jsonl','_scores.jsonl']:
   a=pin(GEN/(name+suffix));b=pin(GEN/(new+suffix));assert (a['bytes'],a['sha256'])==(b['bytes'],b['sha256']);receipts.append(dict(stage=name,kind=suffix,sha256=a['sha256'],bytes=a['bytes']))
  clock('delivery replay '+new+' checkpoint')
 save('REPLAY_'+tag+'.json',dict(status='PASS',receipts=receipts));clock('delivery replay '+tag+' complete')
if __name__=='__main__':main()
