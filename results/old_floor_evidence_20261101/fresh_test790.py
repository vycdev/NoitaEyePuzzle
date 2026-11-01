print('790_FRESH_SPEC_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from protocol790 import *
# Inert executable specification. A later authorized executor supplies an
# independently sealed complete fresh bundle under these exact pinned laws.
# No source/key/ciphertext generator or scheduler is imported here.
def adjudicate(bundle,config):
 assert config['status']=='READY', 'NOT_READY: missing budget/design/seed freeze; fresh execution prohibited'
 assert bundle['protocol_sha256']==digest(config)
 assert bundle['fresh_namespace_sealed_before_draws']is True
 assert bundle['no_historical_or_pilot_rows']is True
 endpoints=[];nulls=[]
 for c in bundle['family_counts']:
  assert c['candidate']=='I_ARC'and c['reference']in ['K0_F1L','K0_FSL']and c['endpoint']in ['CM5F','CMm5']
  ct=c['table00_01_10_11'];assert sum(ct)==bundle['N'];w,l=ct[2],ct[1];d=w+l
  endpoints.append(dict(endpoint=c['endpoint'],discordances=d,passes=d>=64 and w>=boundary(d,800)))
 assert len({(c['reference'],c['endpoint'])for c in bundle['family_counts']})==4 and len(endpoints)==4
 for c in bundle['null_counts']:
  assert c['parent']in ['I_ARC','K0_F1L','K0_FSL']and c['endpoint']in ['CM5F','CMm5']
  ct=c['table00_01_10_11'];assert sum(ct)==bundle['N'];w,l=ct[2],ct[1];d=w+l
  nulls.append(dict(null_hits=ct[1]+ct[3],discordances=d,passes=d>=16 and w>=boundary(d,1200)))
 assert len({(c['parent'],c['endpoint'])for c in bundle['null_counts']})==6 and len(nulls)==6
 return dict(verdict=first_match(bundle['controls_passed'],bundle['complete'],bundle['source_laws_passed'],nulls,endpoints),family=endpoints,nulls=nulls,claim='Retention under frozen priors only; no incremental-graph-information or cipher identity claim')
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser(description='Inert queue882 count-level fresh-test specification; will refuse current NOT_READY configuration. No generation.')
 p.add_argument('bundle');p.add_argument('--config',required=True);p.add_argument('--output',required=True);args=p.parse_args()
 config=read(args.config);answer=adjudicate(read(args.bundle),config);target=pathlib.Path(args.output).resolve();assert target.is_relative_to(D);save(target.name,answer,target.parent)
