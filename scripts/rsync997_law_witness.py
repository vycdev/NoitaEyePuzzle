"""Extract a short certificate from the sealed law receipt; no packet access."""
from rsync997_common import *
def main():
 d=read(R/'EYE_LAWS997.json');edges=d['progressive_copy']['witness_edges'];seen={};witness=None
 for e in edges:
  x,y=e['labels'];tag=(x,e['offset'])
  if tag in seen and seen[tag]['labels'][1]!=y:witness=[seen[tag],e];break
  seen[tag]=e
 if witness is not None:
  write(R/'LAW_COMPACT_WITNESS997.json',dict(receipt_sha256=sha(R/'EYE_LAWS997.json'),label='COMMON_RHO_POWER_CONTRADICTION',edges=witness,proof='Both edges have the same source label and integer clock offset, but different target labels. A fixed permutation power is a function; it cannot satisfy both edges. This rejects only the common-clock/copy interpretation.',packet_access=False,new_law_application=False))
 else:
  write(R/'LAW_COMPACT_WITNESS997.json',dict(receipt_sha256=sha(R/'EYE_LAWS997.json'),label='FULL_GRAPH_CERTIFICATE',witness='See81-label component with cycle-error gcd1 in EYE_LAWS997.json; a legal cycle has length>=81 but would have to divide1.',packet_access=False,new_law_application=False))
 print(canon(read(R/'LAW_COMPACT_WITNESS997.json')))
if __name__=='__main__':stage('stage1_certificate_extraction',main)
