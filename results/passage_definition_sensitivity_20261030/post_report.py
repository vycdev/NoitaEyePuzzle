#!/usr/bin/env python3
"""Post-seal supplemental recount: all six contrasts and endpoint coordinates."""
import json, collections, itertools
import study
R=study.R;G=study.G
assert (R/'OUTPUT_SEAL.json').exists()
rows=json.loads((G/'main_output.json').read_text());inputs=json.loads((G/'main_input.json').read_text());bykey={study.key(x):x for x in inputs};assert len(bykey)==len(rows)
assert len(bykey)==128
for r in inputs:
 if r['control']:
  assert sorted(r['permutation'])==list(range(83)) and (r['trial'],r['arm'],False) in bykey
contrast=list(itertools.combinations(('00','01','10','11'),2));totals={};groups=[];witnesses={}
for row in rows:
 key=study.key(row);assert key in bykey;study.check(bykey[key]['S'],row['sets'])
 bucket=f"{row['language']}/{row['arm']}/{'null' if row['control'] else 'original'}";cell=totals.setdefault(bucket,{'records':0,'contrasts':{a+'-'+b:collections.Counter() for a,b in contrast}});cell['records']+=1
 entry={k:row[k] for k in ('trial','language','arm','control')};entry['passage_counts']={a:len(row['sets'][a]) for a in ('00','01','10','11')};entry['contrasts']={}
 for a,b in contrast:
  def freeze(z):return (*z[:5],tuple(map(tuple,z[5])))
  A=set(map(freeze,row['sets'][a]));B=set(map(freeze,row['sets'][b]));minus=A-B;plus=B-A;c=cell['contrasts'][a+'-'+b];c['different_records']+=bool(minus or plus);c['removed']+=len(minus);c['added']+=len(plus)
  ea={z[:5]:z[5] for z in A};eb={z[:5]:z[5] for z in B};c['same_endpoints_changed_map']+=sum(ea[k]!=eb[k] for k in ea.keys()&eb.keys())
  entry['contrasts'][a+'-'+b]={'removed':len(minus),'added':len(plus)}
  for typ,items in [('removed',minus),('added',plus)]:
   spans=list(items);c[typ+'_distinct_interval_endpoints']+=len({(z[0],z[2]) for z in spans}|{(z[0],z[2]+z[4]) for z in spans}|{(z[1],z[3]) for z in spans}|{(z[1],z[3]+z[4]) for z in spans});c[typ+'_covered_body_positions']+=len({(z[0],z[2]+i) for z in spans for i in range(z[4])}|{(z[1],z[3]+i) for z in spans for i in range(z[4])})
   for z in spans:c[typ+'_length_'+str(z[4])]+=1
   tag=a+'-'+b+'/'+typ
   if spans:
    z=min(spans,key=lambda q:(q[4],q[:5],q[5]))
    if tag in witnesses and witnesses[tag]['span'][4]<=z[4]:continue
    witnesses[tag]={'record':{k:row[k] for k in ('trial','language','arm','control')},'span':[*z[:5],[list(t) for t in z[5]]]}
 groups.append(entry)
report={'groups':groups,'buckets':totals,'witnesses':witnesses,'note':'Endpoint and coverage totals sum per-record distinct body coordinates; half-open interval endpoints include end boundaries.'}
study.dump(R/'ALL_CONTRASTS.json',report)
full=study.make_witnesses(inputs,{'witnesses':witnesses});study.dump(G/'all_witnesses.json',full)
minimal={}
for tag,w in full.items():
 S=w['bodies'];i,j,x,y,n,ar=w['span'];delta=y-x;cap=max(v for d in w['local_exhaustive'].values() for v in d['cuts'])+1
 diagonals={}
 for arm,d in w['local_exhaustive'].items():
  ci,cj=d['cuts'];start=max(ci,cj-delta);end=min(len(S[i]),len(S[j])-delta)
  diagonals[arm]={'start':start,'a':S[i][start:end],'b':S[j][start+delta:end+delta],'passing_windows':d['all_passing_windows'],'cuts':d['cuts']}
 minimal[tag]={'record':w['record'],'span':w['span'],'body_lengths':[len(z) for z in S[:j+1]],'prefix_certificate':[z[:cap] for z in S[:j+1]],'diagonal':delta,'diagonals':diagonals}
study.dump(G/'minimal_witnesses.json',minimal)
