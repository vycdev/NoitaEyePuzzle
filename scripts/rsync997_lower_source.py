"""Canonical output-support covers for lower window bounds, not an Eye decode."""
from rsync997_common import *
from rsync997_source import prepare as base_prepare
from rsync997_lower_models import KS,VARIABLES

def prepare_for(j,alpha,bid,seed):
 src=base_prepare(alpha,bid,seed);k=KS[j//8];positions=VARIABLES[k];rng=random.Random(seed+997)
 row=list(src['text'][1])
 for t in positions:
  if t in[24,32]:continue
  old=row[t];new=rng.choice([c for c in ALPH[alpha]if c!=old and c!=' ']);row[t]=new;src['plaintext'][1][t]=ALPH[alpha].index(new);src['edits'].append(dict(body=1,position=t,old=old,new=new,reason=f'Frozen canonical minimum support cover for k{k}'))
 src['text'][1]=''.join(row);src['variable_positions']=positions;src['memory_k']=k;src['lower_member']=j
 assert[t for t in range(49)if src['plaintext'][0][t]!=src['plaintext'][1][t]]==positions
 return src
