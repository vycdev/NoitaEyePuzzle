import sys,json,hashlib
from pathlib import Path
import pipeline as P
HERE=P.P;G=P.G

def pinpaths():
 io=json.loads((G/'rehearsal_io.json').read_text());reads=[x for x in io['reads'] if not x.startswith(str(G))];modules=io['modules']; own=[p for p in HERE.glob('*.py')]+[HERE/'worker.cjs',HERE/'rebuild.cjs',P.ROOT/'scripts/marathon8b_card_20261029.py',P.ROOT/'results/marathon8b_20261029/FINGERPRINT_CARD_V2.json']
 extra=[]
 for folder,names in [('quarantine_amplitude_dial_20261029',['GENERATED_MANIFEST.json','protocol.json','generated/pilot_packets.jsonl','generated/pilot_scores.jsonl','generated/confirm_packets.jsonl','generated/confirm_scores.jsonl']),('marathon13_20261029',['GENERATED_MANIFEST.json','generated/pilot_packets.jsonl','generated/pilot_scores.jsonl']),('tc_late_onset_20261029',['GENERATED_MANIFEST.json','generated/confirm_packets.jsonl','generated/confirm_scores.jsonl'])]:
  extra.extend(str(Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results')/folder/n) for n in names)
 extra += ['/Users/vycdev/code/NoitaEyePuzzle-lane4/results/lag_shape_redteam_20261029/'+n for n in ('PROTOCOL.json','PILOT.json','GENERATED_MANIFEST.json','generated/synthetic_pairs.jsonl')]
 extra += ['/Users/vycdev/code/NoitaEyePuzzle-lane4/results/marathon12_20261029/generated/confirm_packets.jsonl']
 paths=sorted(set(reads+modules+[str(x) for x in own]+extra));return [P.pin(x) for x in paths],reads,modules

def protocol(rehearsal=False):
 pins,reads,modules=pinpaths();return {'purpose':'step173 saved-only mock' if rehearsal else 'step173 fixed QM8; synthetic only', 'pins':pins,'node_reads':reads,'node_modules':modules,'framing':'historical BE3, fixed source, 83 sites, 9 messages','law':'Q4 base 37 active F/42 N, four nonreader FIFO; common sparse-cross S; 8 swaps per class and letter; unchanged salts and draw order; namespace IDs only change','trials':{'pilot':P.balanced(173020000,32),'main':P.balanced(173200000,256)},'controls':'shared alphabet-key permutation, paired source; not readability nulls','decision':'pilot 32 pairs; structure each >=4, S2 66 in inverse empirical central95, no doubles/guards and 10x elapsed fits cap less 1200s; otherwise TOO WEAK, no main. Main original v4 >=5 onset+D66 and JOINT. Full v3/v4 additionally E8 containment; provisional v5 v3 plus marginal central95, no packet tolerance.','marginals':'c1/S2,c4/S2; weighted OLS log((c+.5)/o) on 2.5,6.5,12.5,24.5; (rate1/rate5-32)/(rate17-32/rate5-16). No S2 or any zero first-four opportunities: all missing. Zero 0/0 is missing, positive/zero is +inf. 156 diagnostics separate.','shape_cutoff':7.814727903251179,'validation':'16 predetermined records: first four each original/control and EN/FI; first eight paired seeds; no replacement','cap_seconds':10800,'threads':1,'bootstrap':'10000 paired trial resamples seed173900001; percentile 2.5/97.5','no_eye_reads':True}
def write(p):
 (HERE/'PROTOCOL.json').write_text(json.dumps(p,indent=2)+'\n');(HERE/'PROTOCOL.sha256').write_text(hashlib.sha256((HERE/'PROTOCOL.json').read_bytes()).hexdigest()+'\n')
if __name__=='__main__':
 P.clock('freeze before');
 for name,base,n in [('pilot',173020000,32),('main',173200000,256)]: (G/(name+'_jobs.json')).write_text(json.dumps(P.jobs(name,base,n))+'\n')
 x=protocol();x['pins'] += [P.pin(G/'pilot_jobs.json'),P.pin(G/'main_jobs.json')];write(x);P.verify();P.clock('freeze checkpoint')
