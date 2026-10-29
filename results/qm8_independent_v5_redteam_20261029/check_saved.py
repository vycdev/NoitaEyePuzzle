import os,sys,json,hashlib,math,collections
from pathlib import Path
sys.dont_write_bytecode=True
P=Path(__file__).resolve().parent; ROOT=P.parents[1]; G=P/'generated'; L=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results')
sys.path.insert(0,str(ROOT/'scripts'));import marathon8b_card_20261029 as card
import onset, independent, shape, analysis

def rows(p):
 with open(p) as f:return [json.loads(x) for x in f]
def authenticate(folder,name):
 m=json.loads((folder/'GENERATED_MANIFEST.json').read_text()); x=next(x for x in m['files'] if Path(x['path']).name==name);p=folder/'generated'/name;b=p.read_bytes();assert len(b)==x['bytes'] and hashlib.sha256(b).hexdigest()==x['sha256'];return dict(path=str(p),bytes=len(b),sha256=x['sha256'])
def main():
 auth=[]
 for folder,names in [('quarantine_amplitude_dial_20261029',['pilot_packets.jsonl','pilot_scores.jsonl','confirm_packets.jsonl','confirm_scores.jsonl']),('marathon13_20261029',['pilot_packets.jsonl','pilot_scores.jsonl']),('tc_late_onset_20261029',['confirm_packets.jsonl','confirm_scores.jsonl'])]:
  for n in names:auth.append(authenticate(L/folder,n))
 originals={}; scores={}
 for stage in ['pilot','confirm']:
  for q in rows(L/'quarantine_amplitude_dial_20261029/generated'/f'{stage}_packets.jsonl'):
   if q['id']=='QM8': originals[stage,q['trial'],q['control']]=q
  for s in rows(L/'quarantine_amplitude_dial_20261029/generated'/f'{stage}_scores.jsonl'):
   if s['id']=='QM8': scores[stage,s['trial'],s['control']]=s
 checks=[]
 for q in rows(G/'saved_replay_v4.jsonl'):
  key=q['stage'],q['trial'],q['control'];s=scores[key];assert q==originals[key]
  assert [independent.physical(q['key'],c)[0] for c in q['S']]==q['pt'];independent.action_law(q['key'])
  v=card.score(q)[0];assert all((abs(v[k]-s[k])<=1e-9 if isinstance(v[k],float) else v[k]==s[k]) for k in v)
  o=onset.recount(q['S']);l,opp=independent.independent_lags(q['S']);assert l==o['lag_counts']==s['lag_counts'] and opp==o['opportunities']==s['opportunities']
  for k in ('S2','E8','P8','median_onset','pairs_with_returns','bins'):assert o[k]==s[k]
  assert abs(shape.from_lags(l,opp)['shape']-s['shape'])<=1e-9
  totals=[sum(opp[a:b]) for a,b in analysis.EDGES];diagnostic=analysis.old(o['bins'],totals)
  for k,x in zip(('F_early','F_late','log_rate_slope','R_early_over_R_flat'),diagnostic):assert (x is None and s[k] is None) or abs(x-s[k])<=1e-9
  v=independent.measure(q,[24,24,24,5,9,5,20,20,20]);assert all(abs(v[k]-s[k])<=1e-9 if v[k] is not None else s[k] is None for k in v)
  checks.append(dict(stage=q['stage'],trial=q['trial'],control=q['control'],exact_packet=True,physical=True,all_card_fields=True,all64_lags=True,independent_scalars=True))
 anchors=[]
 for q in rows(G/'anchor_replay.jsonl'):
  folder='marathon13_20261029/generated/pilot_packets.jsonl' if q['id']=='Q4' else 'tc_late_onset_20261029/generated/confirm_packets.jsonl'
  original=next(x for x in rows(L/folder) if x['id']==q['id'] and x['trial']==q['trial'] and not x.get('control',False));assert q==original
  sf='marathon13_20261029/generated/pilot_scores.jsonl' if q['id']=='Q4' else 'tc_late_onset_20261029/generated/confirm_scores.jsonl'
  reference=next(x for x in rows(L/sf) if x['id']==q['id'] and x['trial']==q['trial'] and not x.get('control',False))
  k=q['key'] if q['id']=='Q4' else {**q['key'],'id':'BASE'}
  assert [independent.physical(k,c)[0] for c in q['S']]==q['pt']
  cv=card.score(q)[0];assert all((abs(cv[k]-reference[k])<=1e-9 if isinstance(cv[k],float) else cv[k]==reference[k]) for k in cv)
  o=onset.recount(q['S']);lc,op=independent.independent_lags(q['S']);assert lc==reference['lag_counts'] and op==reference['opportunities']
  for k in ('S2','E8','P8','bins'):assert o[k]==reference[k]
  anchors.append(dict(id=q['id'],trial=q['trial'],exact_packet=True,physical=True,card=True,lags=True,adapter='148' if q['id']=='Q4' else '121'))
 (P/'SAVED_CHECKS.json').write_text(json.dumps(dict(status='PASS for listed checks only',authenticated=auth,checks=checks,anchors=anchors,initial_failure='python command absent; saved job file not created, worker raised ENOENT; retry with venv python'),indent=2)+'\n')
if __name__=='__main__':main()
