"""Source-only freshness and prose audit; never selects by a solver result."""
from fn1074_common import *
def main():
 initial=read(R/'SOURCES1074.json');deferred=read(R/'DEFERRED_SOURCES1074.json');inv=read(G/'freshness_1074_deferred_inventory.json');prior=set(inv['hashes']);seen=set();checks=[]
 for row in deferred['rows']:
  if row['status']!='PASS':continue
  for key in ['normalized','raw']:
   p=ROOT/row[key]['path'];assert sha(p)==row[key]['sha256'];h=sha(p);assert h not in prior and h not in seen,(row['book'],key,'REUSED_SOURCE_BYTES');seen.add(h)
  checks.append(dict(book=row['book'],title=row['title'],fresh=True))
 # A title-only filter did not catch Tartuffe, a play. It was used solely in
 # an already failed free ROTATE7 pilot, never in an admitted gate.
 affected=[]
 for row in initial['rows']:
  if row['status']=='PASS'and row.get('title','').startswith('Tartuffe'):
   book=row['book'];uses=[dict(phase=phase,model=m,case=i)for phase,alloc in initial['allocation'].items()if isinstance(alloc,dict)for m,books in alloc.items()for i,b in enumerate(books)if b==book];assert uses==[dict(phase='free_pilot',model='ROTATE7',case=3)];affected.append(dict(book=book,title=row['title'],uses=uses,additional_source_failure=True,owner_credit_change=0))
 # List every initial allocation for explicit human-readable audit of titles.
 titles={r['book']:r.get('title')for r in initial['rows']if r['status']=='PASS'}
 write(R/'SOURCE_AUDIT1074.json',dict(status='PASS_WITH_DISCLOSED_SOURCE_CORRECTION',deferred_disjoint_raw_and_normalized_hashes=len(seen),deferred_books=checks,initial_allocated_titles={phase:{m:[dict(book=b,title=titles[b])for b in books]for m,books in alloc.items()}for phase,alloc in initial['allocation'].items()if isinstance(alloc,dict)},initial_nonprose_correction=affected,scope='Freshness includes corrected1066reservations over1004,1006-1074and direct explicitbooks/used_ids,then raw/normalized byte nonreuse. No protected aliases read. Prose-title screening is supplemented by title review before deferred plants.'))
 clock('source_audit_complete');checkpoint('source freshness audit and retained nonprose pilot correction')
if __name__=='__main__':main()
