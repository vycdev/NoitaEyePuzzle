#!/usr/bin/env python3
import collections,json,sys

def stats(rows):
 cs=[c for r in rows for c in r['comparisons']];es=[c for c in cs if c['event']]; gs=[g for r in rows for g in r['groups']]
 return {'packets':len(rows),'opportunity':sum(bool(r['comparisons']) for r in rows),'conflict_packets':sum(any(g['edges'] for g in r['groups']) for r in rows),'event_packets':sum(any(c['event'] for c in r['comparisons']) for r in rows),'strict_gap_event_packets':sum(any(c['event'] and c['relation']=='gap' for c in r['comparisons']) for r in rows),'groups':len(gs),'graph_exact':dict(collections.Counter(str(g['exact']) for g in gs)),'caps':sum(g['capped'] for g in gs),'comparisons':len(cs),'relations':dict(collections.Counter(c['relation'] for c in cs)),'source_conflicts':sum(bool(c['disagreements']) for c in cs),'inverse_conflicts':sum(c['inverse'] for c in cs),'inverse_only':sum(c['inverse'] and not c['disagreements'] for c in cs),'direct_events':len(es),'event_relations':dict(collections.Counter(c['relation'] for c in es)),'event_grades':dict(collections.Counter(str(sum(c['grades'])) for c in es)),'event_forced_arrows':sum(len(c['forced']) for c in es),'event_off_overlap_arrows':sum(len(c['off_overlap']) for c in es),'event_overlap_equal':sum(c['overlap_plain_equal'] for c in es),'event_overlap_length':sum(c['overlap_length'] for c in es),'event_fringe_equal':sum(c['fringe_plain_equal'] for c in es),'event_fringe_length':sum(c['fringe_length'] for c in es)}
def all_stats(rows):
 d={'all':stats(rows)}
 for co in sorted({r['cohort'] for r in rows}):
  rr=[r for r in rows if r['cohort']==co];d[co]=stats(rr)
  for lang in ('en','fi'):d[co+'_'+lang]=stats([r for r in rr if r['language']==lang])
 return d
if __name__=='__main__':print(json.dumps(all_stats(json.load(open(sys.argv[1]))['rows']),indent=2))
