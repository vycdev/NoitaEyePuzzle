import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import json,statistics,collections,math
from pathlib import Path
import census,audit
O=Path(__file__).resolve().parent;G=O/'generated';census.clock('detailed independent record and strata audit start')
qs=census.load();rows=json.loads((G/'packets.json').read_text());p={audit.key(q):q for q in qs};r={audit.key(x):x for x in rows};histpath=Path('/Users/vycdev/code/NoitaEyePuzzle/results/s2_provenance_attribution_20261029/generated/attributions.jsonl')
with histpath.open() as f:hist={audit.key(z):z for line in f if (z:=json.loads(line))['mechanism']=='GX'}
idx={k:{(x['i'],x['j'],x['t']):x for x in v['eligible']} for k,v in hist.items() if k in p};diff=[];counts=collections.Counter(); selected=set()
for lev in ('S0','S1'):
 for lang in ('en','fi'):
  trials=sorted({q['trial'] for q in qs if q['source_level']==lev and q['language']==lang})[:2]
  selected.update(k for k,q in p.items() if q['source_level']==lev and q['language']==lang and q['trial'] in trials)
# Reconstruct fixed body marginals and last-write provenance directly, independently of census implementation.
body={};tags={}
for k in selected:
 q=p[k];key=q['key'];pi=key.get('pi',list(range(len(key['read']))));freq=[];prov=[[None]*len(s) for s in q['pt']];be=[[False]*len(s) for s in q['pt']];ow=[[False]*len(s) for s in q['pt']]
 for i,s in enumerate(q['pt']):
  rs=[key['read'][pi[a]] for a in s[census.OPEN[i]:]];cnt=collections.Counter(rs);freq.append([cnt[v]/len(rs) for v in range(83)])
  if any(abs(freq[-1][v]-r[k]['body_frequencies'][i][v])>1e-14 for v in range(83)):diff.append([k,'body_frequency',i])
 for event in q['baseline_events']:
  for t in range(len(event['tokens'])):prov[event['body']][event['at']+t]=(event.get('phrase',0),event['source']+t)
 for event in q['edits']:
  for i in event['members']:
   for t in range(event['at'],event['at']+event['L']):ow[i][t]|=prov[i][t] is not None;prov[i][t]=None;be[i][t]=True
 body[k]=freq;tags[k]=(prov,be,ow)
with (G/'opportunities.jsonl').open() as f:
 for line in f:
  z=json.loads(line);k=audit.key(z);h=idx[k][(z['i'],z['j'],z['t'])];counts['historical_records']+=1
  for a,b in [('lag','lag'),('copy','copy'),('F','fixed'),('same','same_read'),('be_i','be_i'),('be_j','be_j'),('ow_i','be_overwrote_copy_i'),('ow_j','be_overwrote_copy_j')]:
   if z[a]!=h[b]:diff.append([k,z['i'],z['j'],z['t'],a,z[a],h[b]])
  if bool(z['ret'])!=(h['relation'] is not None):diff.append([k,'return',z['i'],z['j'],z['t']])
  if k in selected:
   i,j,t=z['i'],z['j'],z['t'];delta=z['delta'];fi,fj=body[k][i],body[k][j];bank=sum(fi[delta[v]]*fj[v] for v in range(83));fixed=sum(fi[v]*fj[v] for v in range(83) if delta[v]==v);un=z['F']/83 if z['same'] else (83-z['F'])/(83*82)
   prov,be,ow=tags[k];a,b=prov[i][t],prov[j][t];cl=('copied_aligned' if a==b else 'copied_misaligned') if a is not None and b is not None else ('one_copied' if (a is None)!=(b is None) else 'background')
   for name,val in [('bank',bank),('uniform',un),('weighted_fixed',fixed)]:
    if not math.isclose(z[name],val,abs_tol=1e-13):diff.append([k,i,j,t,name])
   if (z['copy'],z['be_i'],z['be_j'],z['ow_i'],z['ow_j'])!=(cl,be[i][t],be[j][t],ow[i][t],ow[j][t]):diff.append([k,i,j,t,'provenance'])
   counts['independent_complete_records']+=1
assert counts['historical_records']==sum(len(x) for x in idx.values())
# Summaries use ordinary packet medians, with paired difference distributions in the same units.
def metric(x,sk):
 v=x['strata'][sk];n=v['n'];ci=sum(y*y for y in v['reader_i'].values())/n**2 if n else 0;cj=sum(y*y for y in v['reader_j'].values())/n**2 if n else 0
 return dict(opportunities=n,observed=v['observed'],uniform=v['uniform'],bank=v['bank'],F_sum=v['F_sum'],weighted_fixed_sum=v['weighted_fixed_sum'],residual=v['observed']-v['uniform'],bank_minus_uniform=v['bank']-v['uniform'],observed_minus_bank=v['observed']-v['bank'],reader_i_concentration=ci,reader_j_concentration=cj)
def summary(vals):return dict(mean=statistics.mean(vals),median=statistics.median(vals))
out={}
for lev in ('S0','S1'):
 for sk in next(iter(rows))['strata']:
  a=[x for x in rows if x['source_level']==lev and not x['control']];b={(x['trial'],x['language']):x for x in rows if x['source_level']==lev and x['control']};ma=[metric(x,sk) for x in a];mb=[metric(b[(x['trial'],x['language'])],sk) for x in a];out[lev+'|'+sk]={}
  for f in ma[0]:out[lev+'|'+sk][f]={'study':summary([x[f] for x in ma]),'control':summary([x[f] for x in mb]),'paired_control_minus_study':summary([y[f]-x[f] for x,y in zip(ma,mb)])}
census.save(O/'STRATA.json',out);census.save(O/'RECORD_AUDIT.json',dict(counts=dict(counts),differences=diff,status='PASS' if not diff else 'FAIL',scope='All records versus step239 fields after seal; selected 16 independent body frequencies, q values, provenance and weighted overlap; separate scatter audit checked all selected Delta and reads.'))
census.clock('detailed record and strata checkpoint');assert not diff
