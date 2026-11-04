"""Post-seal accounting of joint-bound costs; never alters a solver grade."""
import sys;sys.dont_write_bytecode=True
from jb1008_recount import parse_input
from jb1008_common import *
def quantiles(ts):
 ts=sorted(ts)
 return dict(median=ts[len(ts)//2]if ts else 0,p95=ts[math.ceil(.95*len(ts))-1]if ts else 0,maximum=max(ts,default=0))
def main():
 clock('stage7_anatomy_before');calls=[json.loads(x)for x in(G/'calls1008.jsonl').read_text().splitlines()];groups=collections.defaultdict(list);caps=[]
 for s in calls:
  name=s['name']
  if not name.startswith(('CAP3_','WIT3_','PILOT_','LAD_','GATE_','EYE_')):continue
  if name.startswith('PILOT_'):stage='pilot_e'+str(s['e'])
  elif name.startswith('LAD_'):stage=f'ladder_A{s["A"]}_e{s["e"]}'
  else:stage=name.split('_')[0]
  groups[stage].append(s)
  if s['status']=='UNKNOWN':
   ks=[json.loads(x)for x in(G/'outputs'/(name+'.jsonl')).read_text().splitlines()if '"keyword_stats"'in x]
   k=ks[-1];caps.append(dict(call=name,A=s['A'],e=s['e'],last=k,summary={t:s[t]for t in ['masks','oracles','nodes','naming_entries','joint_checks','joint_pruned','joint_root_beyond_interval','joint_states','joint_seconds','joint_reuses']},reason=('A joint crib prefix reached latent suffix naming. The cap leaves its naming subtree or optional correction-mask enumeration unexhausted; crib feasibility alone cannot refute it.'if k['nodes']else'The call remains a timing UNKNOWN during joint queries or correction masks. Internal forest expiry is admission to fallback, not a certificate of joint feasibility or infeasibility.')))
 out={}
 for group,ss in groups.items():
  kk=[json.loads(x)for s in ss for x in(G/'outputs'/(s['name']+'.jsonl')).read_text().splitlines()if '"keyword_stats"'in x]
  checks=sum(s['joint_checks']for s in ss);seconds=sum(s['joint_seconds']for s in ss);words=sum(s['words']for s in ss);beyond=sum(s['joint_root_beyond_interval']for s in ss);old=sum(s['root_pruned']-s['joint_root_beyond_interval']for s in ss)
  out[group]=dict(calls=len(ss),started_keywords=words,interval_root_prunes=old,joint_extra_root_prunes=beyond,joint_extra_fraction_of_interval_survivors=beyond/(words-old)if words>old else 0,joint_checks=checks,joint_prunes=sum(s['joint_pruned']for s in ss),joint_seconds=seconds,joint_seconds_per_check=seconds/checks if checks else 0,joint_cost_per_queried_keyword_seconds=quantiles([k['joint_seconds']for k in kk if k['joint_checks']]),core_reuses=sum(s['joint_reuses']for s in ss),stored_cores=sum(s['joint_cores']for s in ss),mean_consulted_action_rows=sum(s['joint_row_bits']for s in ss)/max(1,sum(s['joint_cores']for s in ss)))
 write(R/'ANATOMY1008.json',dict(groups=out,caps=caps,posthoc_diagnostic_only=True,scope='Started keywords only; unvisited capped work is not counted as pruned. Per-keyword time excludes action-table startup. V1 development calls are separately preserved.'));clock('stage7_anatomy_checkpoint',caps=len(caps))
if __name__=='__main__':main()
