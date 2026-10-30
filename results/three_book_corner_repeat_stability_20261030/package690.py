import collections,hashlib,json,pathlib
from fractions import Fraction
import measure690 as m,pilot690 as p
p.clock('packaging_before')
for study in ('644','661'):
 d=json.loads((m.G/('tables_'+study)/'TABLES.json').read_text());
 # Rank full arm marginal rates within scope; all pairwise order changes/ties reported relative to reference.
 rankings={}
 for scope in ('all','en','fi'):
  arms=p.ARMS[study]
  for event in ('C','E'):
   for a,b in __import__('itertools').combinations(arms,2):
    def sign(v):
     aa=v['marginals'][a];bb=v['marginals'][b]
     if not aa['n'] or not bb['n']:return None
     z=Fraction(aa[event],aa['n'])-Fraction(bb[event],bb['n']);return (z>0)-(z<0)
    base=sign(d['masks']['reference'][scope]); rev=[];ties=[];untied=[];undefined=[]
    for mask,sc in d['masks'].items():
     if mask=='reference':continue
     now=sign(sc[scope])
     if now is None:undefined.append(mask)
     elif base is not None:
      if now*base<0:rev.append(mask)
      if now==0:ties.append(mask)
      if base==0 and now!=0:untied.append(mask)
    rankings[' / '.join((scope,event,a+' vs '+b))]={'reference_sign':base,'reversals':rev,'ties':ties,'departures_from_reference_tie':untied,'undefined':undefined}
 d['marginal_rankings']=rankings
 # Preserve compact canonical output with every exact fraction and every extremizing mask.
 (m.D/('TABLES_'+study+'.json')).write_text(json.dumps(d,sort_keys=True,separators=(',',':'))+'\n')
 (m.D/('TABLES_'+study+'.md')).write_text((m.G/('tables_'+study)/'TABLES.md').read_text())
 summary={}
 for e in ('C','E'):
  for pair in ('R_6_3 minus K0','R_6_3 minus R_6_3_NULL'):
   k=' / '.join(('all',pair,e,'allocation'))
   if k in d['extrema']:
    z=d['extrema'][k];summary[k]={x:z[x] for x in ('reference','minimum','maximum','minimum_masks','maximum_masks','sign_reversals','ties','undefined_masks')}
 (m.D/('SUMMARY_'+study+'.json')).write_text(json.dumps({'reference':d['masks']['reference'],'focus':summary,'retained_strata_multiplicities':d['retained_strata_multiplicities']},sort_keys=True,separators=(',',':'))+'\n')
# Bulk receipt includes all task-owned artifacts, their sizes and hashes.
files=[]
for path in sorted(m.G.rglob('*')):
 if not path.is_file():continue
 h=hashlib.sha256()
 with path.open('rb') as f:
  for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
 files.append({'path':str(path.relative_to(m.D)),'bytes':path.stat().st_size,'sha256':h.hexdigest()})
(m.D/'GENERATED_MANIFEST.json').write_text(json.dumps({'files':files,'total_bytes':sum(x['bytes'] for x in files),'reproduction':'See REPRODUCE.md; original main archives are read-only in lane 1.'},indent=2,sort_keys=True)+'\n')
p.clock('packaging_checkpoint')
