"""Summaries of calib5.json and eyes5.json as markdown table rows."""
import json, sys
log = json.load(open('out/calib5.json'))
print('| cell | run | fixed found+replayed | = plant on visited | fixed caps | false rej | changing verified | verify timeout | changing caps | max search s | max verify s | verdict |')
print('|---|---|---|---|---|---|---|---|---|---|---|---|')
for c in log:
    s = c['summary']
    if 'packets_run' not in s:
        print('| %s | 0 | | | | | | | | | | %s |' % (s['cell'], s['verdict'])); continue
    print('| %s | %d | %d/%d | %d | %d | %d | %d/%d | %d | %d | %.2f | %.2f | %s |' % (
        s['cell'], s['packets_run'], s['fixed_found_replayed'], s['fixed_run'], s['fixed_equal_planted'], s['fixed_caps'],
        s['false_rejections'], s['changing_verified'], s['changing_run'], s['changing_closed_verify_timeout'],
        s['changing_caps'], s['max_search_sec'], s['max_verify_wall'], s['verdict']))
