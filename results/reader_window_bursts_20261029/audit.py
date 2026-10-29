"""Post-seal independent replay and stratified uncertainty; no Eye access."""
from common import *
from collections import Counter,defaultdict
from scipy.stats import beta
from eye import burst_lengths

def inverse(p):
 q=[0]*len(p)
 for j,v in enumerate(p):q[v]=j
 return q

def physical(k,seq,decode=False):
 # Face-to-location representation, unlike the published pull-deck engine.
 N=len(k['deck']);R=k['read'];A=len(R);loc=inverse(k['deck'])
 U=[inverse(p) for p in k['actions']];spare=min(set(range(N))-set(R))
 last=-1;h=[0]*(0 if k['id']=='K0' else k['H']);out=[];states=[]
 for v in seq:
  sites=R if k['id']=='K0' else [R[(sum(h)-a)%A] for a in range(A)]
  P=loc[:]
  if last>=0 and loc[last] in sites:
   other=loc.index(spare);P[last],P[other]=spare,loc[last]
  a=sites.index(P[v]) if decode else v
  face=v if decode else P.index(sites[a])
  assert face!=last
  out.append(a if decode else face);last=face
  loc=[U[a][p] for p in loc]
  if h:h=h[1:]+[a]
  states.append(inverse(loc))
 return out,states

def bounds(k,n,alpha=.05):
 return [0. if k==0 else float(beta.ppf(alpha/2,k,n-k+1)),
         1. if k==n else float(beta.ppf(1-alpha/2,k+1,n-k))]

def main():
 clock('3 before independent audit')
 for p in read('SEAL.json')['files']+read('SEAL.json')['dependency_files']:
  assert pin(ROOT/p['path'])['sha256']==p['sha256'],p['path']
 mask_target='='*24+'!'*4+'='*4+'!'*4+'='*13
 strata=defaultdict(Counter);hists=defaultdict(Counter);replay=0;chars=0;rows=0
 checked=Counter();trials=Counter();last_trial=None;packet=[]
 for line in (GEN/'main.jsonl').open():
  q=json.loads(line);rows+=1;key=(q['reader'],q['cell'],q['language']);s=strata[key]
  mask=q['mask'];assert len(mask)==49 and mask[:24]=='='*24
  assert q['exact_mask']==(mask==mask_target)
  assert q['any13']==('='*13 in mask[24:])
  fork=mask.find('!',24);ret=fork>=0 and '='*13 in mask[fork+1:]
  assert ret==q['return13']
  bs=burst_lengths([v=='=' for v in mask],24);assert bs==q['bursts']
  s['n']+=1;s['mask']+=q['exact_mask'];s['any13']+=q['any13'];s['return13']+=ret
  hists[key[:2]].update(bs)
  for tick,supp in q['supports']:
   assert supp<=min(83,32*sum(e<=tick for e in q['edits']))
  if q['trial']!=last_trial:
   if packet:assert len(packet)==21 and len({(x['reader'],x['cell']) for x in packet})==21
   last_trial=q['trial'];packet=[]
  packet.append(q);trials[q['trial']]+=1
  if 'key' not in q:continue
  k=q['key'];cts=[];states=[]
  for pt,ct in zip(q['pt'],q['ct']):
   v,st=physical(k,pt);assert v==ct
   dec,_=physical(k,ct,True);assert dec==pt
   cts.append(v);states.append(st);chars+=len(pt)
  assert ''.join('=' if a==b else '!' for a,b in zip(*cts))==mask
  assert [[t,sum(a!=b for a,b in zip(states[0][t-1],states[1][t-1]))] for t,_ in q['supports']]==q['supports']
  replay+=1
 assert len(packet)==21 and len(trials)==20000 and all(v==21 for v in trials.values())
 assert rows==420000 and replay==168
 main_data=read('MAIN.json');out={}
 for reader in ('LF4','LF3','K0'):
  out[reader]={}
  for cell in ('k0','k1','k2','k3','k4','fixed2','free_text'):
   z={};group=main_data['cells'][reader][cell]
   assert {str(k):v for k,v in sorted(hists[reader,cell].items())}==group['bursts']
   for metric,field in [('mask','exact_mask'),('any13','any13'),('return13','return13')]:
    by={l:strata[reader,cell,l] for l in ('en','fi')}
    assert sum(v[metric] for v in by.values())==group[field]['hits']
    assert all(v['n']==10000 for v in by.values())
    # Bonferroni over two fixed source strata gives simultaneous >=95%
    # coverage; averaging their endpoints covers their balanced mean.
    individual={l:{'hits':v[metric],'n':v['n'],'exact95':bounds(v[metric],v['n']),
                   'exact97_5':bounds(v[metric],v['n'],.025)} for l,v in by.items()}
    conservative=[sum(v['exact97_5'][j] for v in individual.values())/2 for j in (0,1)]
    z[field]={'languages':individual,'balanced_mean_conservative95':conservative}
   out[reader][cell]=z
 probe={}
 for r,cs in main_data['cells'].items():
  used=covered=det=0
  for c,v in cs.items():
   for x in v['uniform_probe_calibration']:
    if x['prediction'] in (0,1):
     assert x['hits']==round(x['prediction']*x['n']);det+=1
    else:
     used+=1;covered+=x['exact95'][0]<=x['prediction']<=x['exact95'][1]
  probe[r]={'nondeterministic_strata':used,'prediction_inside_nominal95':covered,'deterministic_strata_pass':det}
 save('AUDIT.json',{'status':'PASS','rows_recounted':rows,'unique_replicates':len(trials),'independent_physical_pairs':replay,'independent_physical_characters':chars,'mask_and_burst_mismatches':0,'all_frozen_scientific_pins_match':True,'uniform_probe_interval_checks':probe,'interval_scope':'Pooled frozen binomial intervals are reference intervals under a common mixture probability. Fixed balanced books can have different probabilities. Separately exact per-language intervals and conservative simultaneous weighted intervals are reported; this uncertainty refinement does not alter the predeclared point-rate verdict.'})
 save('STRATIFIED_INTERVALS.json',out)
 clock('3 independent audit checkpoint')
 print(json.dumps({'status':'PASS','rows':rows,'physical_pairs':replay,'characters':chars}))

if __name__=='__main__':main()
