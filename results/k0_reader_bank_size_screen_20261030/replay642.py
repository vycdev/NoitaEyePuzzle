import json,pathlib,sys
import report642 as R
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';stage=sys.argv[1];actual=R.read(G/stage/'packets.jsonl');replay=R.read(G/(stage+'_replay')/'packets.jsonl');by={(x['trial'],x['id']):x for x in actual};scores=json.loads((G/stage/'scores.json').read_text());sb={(x['trial'],x['id']):x for x in scores}
for q in replay:
 assert q==by[q['trial'],q['id']];R.verify(q);assert R.score(q,True)==sb[q['trial'],q['id']]
out=G/(stage+'_replay')/'rebuild';assert not out.exists();R.writers(scores,out)
for f in ('summary.json','paired.json','status.json','report.md'):assert (out/f).read_bytes()==(G/stage/'tables'/f).read_bytes()
print(json.dumps({'stage':stage,'packets_exact':len(replay),'slow_recount':len(replay),'writers_rebuilt':4}))
