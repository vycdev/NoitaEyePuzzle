"""Descriptive guard and realized geometry census; no selections or labels."""
from common870 import *
import statistics
def desc(v):return dict(n=len(v),min=min(v),median=statistics.median(v),max=max(v),mean=statistics.mean(v))
checkpoint('guard_census_before');groups=defaultdict(list);geometry=[]
for slot in [0,1]:
 for p in map(json.loads,(G/'main'/f'part{slot}/packets.jsonl').open()):groups[p['id']].append(p['guards'])
 geometry+=list(map(json.loads,(G/'main'/f'part{slot}/geometry.jsonl').open()))
write(D/'MAIN_GUARDS.json',dict(descriptive=True,groups={a:desc(v) for a,v in groups.items()},definition='Bank-guard firing clocks, whether or not the replaced bank entry is selected. Same original virtual K0 guard; IRREG strong acceptance leaves it inactive.'))
write(D/'MAIN_GEOMETRY.json',dict(descriptive=True,groups={lang:dict(n=len(v),span=desc([g['span'] for g in v]),P=desc([g['P'] for g in v]),WF=desc([g['WF'] for g in v]),WN=desc([g['WN'] for g in v]),proposal_acceptance=sum(len(g['attempts']) for g in v)/sum(sum(g['attempts']) for g in v),maximum_letter_attempts=max(max(g['attempts']) for g in v)) for lang in ['all','en','fi'] for v in [[g for g in geometry if lang=='all' or g['language']==lang]]}))
checkpoint('guard_census_complete',packets=sum(map(len,groups.values())),keys=len(geometry))
