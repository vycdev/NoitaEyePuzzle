"""Audit already sealed-format run traces for guard/history and support invariance."""
import json,sys
from collections import Counter
from pathlib import Path
p=Path(__file__).resolve().parent/'generated';name=sys.argv[1];r=json.loads((p/(name+'_report.json')).read_text());runs=r['runs'];c=Counter()
for w in runs:
 s=w['states'];c['spans']+=1;c['equal_onset_decks']+=w['onset_support']==0;c['unequal_onset_decks']+=w['onset_support']!=0;c['earlier_unequal_decks']+=w['ever_unequal_before'];c['histories_differ_at_onset']+=s[0]['history_left']!=s[0]['history_right'];c['guard_active_ticks']+=sum(z['guard_left'] or z['guard_right'] for z in s);c['guard_changed_ticks']+=sum(z['guard_changed_left'] or z['guard_changed_right'] for z in s);c['plaintext_unequal_ticks']+=sum(not z['plaintext_equal'] for z in s)
 for a,b in zip(s,s[1:]):
  if a['plaintext_equal']:
   c['common_action_support_checks']+=1
   if a['support']!=b['support']:raise AssertionError('common-action support changed')
(p/(name+'_span_audit.json')).write_text(json.dumps(dict(c),indent=2)+'\n')
