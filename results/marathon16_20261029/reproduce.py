"""Replay frozen scientific bulk without reusing the historical wall-time cap.

Post-seal delivery utility; never changes the scientific programs or receipts.
"""
from common import *
import stats

def main():
    import argparse
    ap=argparse.ArgumentParser();ap.add_argument('stage',choices=['pilot','main']);ap.add_argument('prefix');a=ap.parse_args()
    assert a.prefix.replace('_','').isalnum() and not a.prefix.startswith(('pilot','main','saved','hand','fresh'))
    p=read('protocol.json')
    for x in p['pins']:assert pin(x['path'])==x,x['path']
    arms=ARMS if a.stage=='pilot' else read('PILOT.json')['selected']
    assert arms,'frozen binding stop: no such cohort'
    n=32 if a.stage=='pilot' else 128;base=214020000 if a.stage=='pilot' else 214100000
    jobs=[dict(id=id,trial=t,control=c,stage=a.stage) for t in balanced(base,n) for id in arms+['TB3'] for c in [False,True]]
    qs=node('draw',jobs,a.prefix,3600)
    original=rows(GEN/(a.stage+'_packets.jsonl'));assert qs==original
    ss=[stats.score(q) for q in qs];s=''.join(json.dumps(clean(v))+'\n' for v in ss)
    dst=GEN/(a.prefix+'_scores.jsonl');assert not dst.exists();dst.write_text(s)
    assert s==(GEN/(a.stage+'_scores.jsonl')).read_text()
    print(json.dumps(dict(status='PASS',packets=len(qs),exact_packets=True,exact_scores=True,outputs=[pin(GEN/(a.prefix+'_packets.jsonl')),pin(dst)])))
if __name__=='__main__':main()
