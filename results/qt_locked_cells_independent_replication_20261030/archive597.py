import json,sys,pathlib,hashlib
from inverse597 import codec
from counters597 import returns,structure
root=pathlib.Path(__file__).resolve().parent
arc=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/queued_reader_tape_grid_20261030/generated/main')
read=lambda p:[json.loads(s) for s in open(p) if s.strip()]
packets=read(arc/'packets.jsonl'); original=[q for q in packets if not q['control']]; trials=[]
for q in original:
 if q['trial'] not in trials:trials.append(q['trial'])
trials=trials[:16];(root/'generated/archive_jobs.json').write_text(json.dumps({'trials':trials,'stage':'main'}))
if '--prepare' in sys.argv:sys.exit(0)
new=read(root/'generated/archive_packets.jsonl'); expected={(q['trial'],q['id']):q for q in original if q['trial'] in trials}; scores={(q['trial'],q['id']):q for q in read(arc/'scores.jsonl') if not q['control'] and q['trial'] in trials}
assert len(new)==80==len(expected)
characters=0; fields=['passages','extras','max_offsets','closures','noncommuting','triangle_agreements','triangle_failures','hits']; lagfields=['lag_counts','opportunities','S2','E8','first_counts','risk_counts']
for q in new:
 old=expected[q['trial'],q['id']];s=scores[q['trial'],q['id']]
 for f in ['key','pt','S','H','source_hash','key_hash','book','language','guards','selected_guards']:assert q[f]==old[f],(q['trial'],q['id'],f)
 for p,c in zip(q['pt'],q['S']):
  assert codec(q['key'],p)[0]==c and codec(q['key'],c,True)[0]==p;characters+=len(p)
 ret=returns(q['S']);st=structure(q['S'],q['H'])
 for f in lagfields:assert ret[f]==s[f],(q['trial'],q['id'],f)
 for f in fields:assert st[f]==s[f],(q['trial'],q['id'],f,st[f],s[f])
result={'status':'ARCHIVED_REPLAY_AGREES','groups':len(trials),'cells':5,'packets':len(new),'characters':characters,'trials':trials,'scope':'every emitted symbol; source, key, ciphertext, passage data, guards and independent lag/structure counters; no producer encoder or measurement imports'}
(root/'ARCHIVE.json').write_text(json.dumps(result,indent=2)+'\n');print(result)
