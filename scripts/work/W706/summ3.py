"""Summaries for W706 calibration and eye runs."""
import json, sys, statistics
from collections import Counter

def cal(path):
    res = json.load(open(path))
    out = {}
    for cell, name in ((2, 'QC EN27'), (3, 'QC FI30')):
        rs = [r for r in res if r['cell'] == cell]
        fx = [r for r in rs if r['plant'] == 'fixed']
        ch = [r for r in rs if r['plant'] == 'changing']
        d = {
            'fixed_found_replayed': sum(r['status'] == 'open' and r['replay'] and r['legal'] for r in fx),
            'fixed_equals_planted_on_visited': sum(bool(r.get('equals_planted_on_visited')) for r in fx),
            'fixed_cap': sum(r['status'] == 'cap' for r in fx),
            'fixed_false_reject': sum(r['status'] == 'closed' for r in fx),
            'changing_closed_verified': sum(r['status'] == 'closed' and r.get('verify') == 'verified' for r in ch),
            'changing_closed_verify_timeout': sum(r['status'] == 'closed' and r.get('verify') == 'timeout' for r in ch),
            'changing_closed_verify_failed': sum(r['status'] == 'closed' and r.get('verify') not in ('verified', 'timeout') for r in ch),
            'changing_open_consistent': sum(r['status'] == 'open' for r in ch),
            'changing_cap': sum(r['status'] == 'cap' for r in ch),
            'n_fixed': len(fx), 'n_changing': len(ch),
            'nodes_median_fixed_found': statistics.median([r['nodes'] for r in fx if r['status'] == 'open']) if any(r['status'] == 'open' for r in fx) else None,
            'nodes_max_fixed_found': max([r['nodes'] for r in fx if r['status'] == 'open'], default=None),
            'nodes_median_changing_closed': statistics.median([r['nodes'] for r in ch if r['status'] == 'closed']) if any(r['status'] == 'closed' for r in ch) else None,
            'nodes_max_changing_closed': max([r['nodes'] for r in ch if r['status'] == 'closed'], default=None),
            'verify_sec_max': max([r.get('verify_wall', 0) for r in ch if r['status'] == 'closed'], default=None),
            'search_sec_max_decided': max([r['sec'] for r in rs if r['status'] != 'cap'], default=None),
        }
        d['pass'] = (d['fixed_false_reject'] == 0 and d['fixed_found_replayed'] >= 30 and d['changing_closed_verified'] >= 24)
        out[name] = d
    return out

def eyes(paths):
    rows = []
    for p in paths:
        rows += json.load(open(p))
    c = Counter()
    for r in rows:
        if r['status'] == 'closed':
            c['closed_verified' if r.get('verify') == 'verified' else 'closed_unverified_' + str(r.get('verify'))] += 1
        elif r['status'] == 'open':
            c['survives' if r.get('survives') else 'open_unreplayed'] += 1
        else:
            c['cap'] += 1
    return dict(c), rows

if __name__ == '__main__':
    if sys.argv[1] == 'cal':
        print(json.dumps(cal(sys.argv[2]), indent=1))
    else:
        c, rows = eyes(sys.argv[2:])
        print(c)
        for r in rows:
            print(r['idx'], r['tag'], r['deck'], r['frame'], r['safe'], r['readers'], r['actions'], r['status'], r.get('nodes'), r.get('sec'), r.get('verify'), r.get('verify_wall'))
