"""Closed-pilot context availability and consistency, explicitly separate."""
from common import *
from legacy_counters import measure
import pickle
def main():
 with (G/'pilot_features.pkl').open('rb') as f:data=pickle.load(f)
 summary={}
 for a in [*ARMS,'K0-independent']:
  cs=[c for q,c in zip(data['meta'],data['contexts']) if q['id']==a];opp=sum(c['opportunities'] for c in cs);con=sum(c['consistent_pairs'] for c in cs)
  summary[a]=dict(packets=len(cs),packets_with_opportunity=sum(c['has_opportunity'] for c in cs),opportunities=opp,consistent_pairs=con,pooled_consistency=con/opp if opp else 0,interpretation='availability and conditional consistency separate; ratio0 if no opportunity')
 for q,c in zip(rows(G/'pilot_packets.jsonl'),data['contexts']):assert measure(q['S'],['CONTEXT3'])['counts']['context']==[c['opportunities'],c['consistent_pairs']]
 save('CONTEXT_COUNTS.json',dict(arms=summary,independent_312_counter_checks=len(data['meta']),eye_context_not_read=True))
if __name__=='__main__':main()
