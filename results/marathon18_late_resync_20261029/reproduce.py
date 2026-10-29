"""Non-destructive replay into a new ignored destination."""
from common import *
import run,analysis
name=sys.argv[1] if len(sys.argv)>1 else 'replay_screen'
assert name.replace('_','').isalnum() and name not in ['screen','pilot','fixtures','source_support']
run.checkpins();jobs=json.loads((GEN/'screen_jobs.json').read_text());qs=node('draw',jobs,name,1800)
ss=run.write_scores(qs,GEN/(name+'_scores.jsonl'))
a=pin(GEN/'screen_packets.jsonl');b=pin(GEN/(name+'_packets.jsonl'));assert a['sha256']==b['sha256']
a=pin(GEN/'screen_scores.jsonl');b=pin(GEN/(name+'_scores.jsonl'));assert a['sha256']==b['sha256']
assert clean(analysis.finalizer(ss,'screen')['result'])==read('SCREEN.json')
save(name.upper()+'_RECEIPT.json',dict(status='PASS',packet_bytes_exact=True,score_bytes_exact=True,summary_exact=True))
print('PASS: all80 packet/score records and complete summary reproduce exactly.')
