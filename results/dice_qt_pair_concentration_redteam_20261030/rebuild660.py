"""Independent all-group reconstruction of summary from pair rows."""
import statistics

def rebuild(rows,arms,planned):
 groups={}
 for arm in arms:
  ar=[r for r in rows if r['arm']==arm]
  labels=['all']+['language:'+x for x in sorted({r.get('language') for r in ar if r.get('language')})]+['book:'+str(x) for x in sorted({r.get('book') for r in ar if r.get('book')})]
  for label in labels:
   z=[r for r in ar if label=='all' or label=='language:'+str(r.get('language')) or label=='book:'+str(r.get('book'))]
   valid=[r for r in z if r['status']=='OK'];allcounts=[[v[0] for v in r['v']] for r in valid];allopps=[[v[1] for v in r['v']] for r in valid];totals=[sum(v) for v in allcounts];t=[];d=[];t_reach=d_reach=0
   for c,n in zip(allcounts,totals):
    if n:
     top=sum(sorted(c)[-2:]);fix=c[0]+c[34];t.append(top/n);d.append(fix/n);t_reach+=66*top>=29*n;d_reach+=66*fix>=29*n
   q=lambda x:[min(x),statistics.median(x),max(x)] if x else None
   groups[arm+'/'+label]={'planned':planned if label=='all' else len(z),'missing_or_fail':(planned-len(z) if label=='all' else 0)+sum(r['status']!='OK' for r in z),'undefined':totals.count(0),'S2_strata':[totals.count(0),sum(0<x<45 for x in totals),sum(45<=x<=95 for x in totals),sum(x>95 for x in totals)],'T2_quantiles':q(t),'D2_quantiles':q(d),'T2_reach':t_reach,'D2_reach':d_reach,'pooled_counts':[sum(v[i] for v in allcounts) for i in range(36)],'pooled_opportunities':[sum(v[i] for v in allopps) for i in range(36)],'fixed_opportunities':[[r['trial'],r['v'][0][1],r['v'][34][1]] for r in valid]}
 return groups

def render(groups):
 lines=['| Group | Planned | Missing or failed | Undefined | T2 reaches | D2 reaches | T2 median | D2 median |','|---|---:|---:|---:|---:|---:|---:|---:|']
 for k in sorted(groups):
  g=groups[k];p=lambda field:'undefined' if g[field] is None else format(g[field][1],'.6f')
  lines.append('| '+k+' | '+str(g['planned'])+' | '+str(g['missing_or_fail'])+' | '+str(g['undefined'])+' | '+str(g['T2_reach'])+' | '+str(g['D2_reach'])+' | '+p('T2_quantiles')+' | '+p('D2_quantiles')+' |')
 return '\n'.join(lines)+'\n'
