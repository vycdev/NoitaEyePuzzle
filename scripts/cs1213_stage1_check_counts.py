"""Recount complete AF-menu prefixes and check the detent ladder nesting."""
from cs1213_common import *
def main():
 packets=read(G/'inputs/core_packets.json');rows=[]
 for name in packets:
  values=[]
  for tag in ('DETENT_CHANGES_1','DETENT_CHANGES_2','DETENT_CHANGES_4','DETENT_FULLY_FREE'):
   o=read(G/f'outputs/{name}_{tag}.json');assert o['tuples_tested']==4096;values.append(o['surviving_tuples'])
  assert values==sorted(values),(name,values);rows.append(dict(packet=name,tuples=4096,ladder_survivors=values))
 dump('LADDER_NESTING1213',dict(utc=utc(),status='PASS',rows=rows,meaning='Monotone necessary-filter projections on the same enumerated4096AFtuples. No extrapolation to untested tuples.'))
if __name__=='__main__':main()
