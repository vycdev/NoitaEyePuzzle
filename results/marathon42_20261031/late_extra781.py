from common781 import *
from saved781 import desc
from independent_source781 import books
from menu781 import ev
import subprocess
def run():
 clock('late_descriptive_before');capacities=[]
 for slot in range(2):
  tag=f'capacity_final{slot}';log=(G/(tag+'.log')).open('wb');rc=subprocess.run([str(G/'watch781'),tag,'300',str(D/'nodebridge781.py'),tag,str(D/'capacity781.cjs'),str(slot),str(G/f'capacity_final{slot}.json')],stdin=subprocess.PIPE,stdout=log,stderr=subprocess.STDOUT).returncode;log.close();assert rc==0;capacities.extend(read(G/f'capacity_final{slot}.json'))
 independent=[]
 for book,b in books().items():
  text=b['text'];c=collections.Counter(text[i:i+24] for i in range(len(text)-23));n=sum(v>=3 for v in c.values());mx=max(c.values());last=c[text[-24:]];r=next(q for q in capacities if q['book']==book);assert (n,mx)==(r['at_least_three'],r['top_count']);independent.append(dict(book=book,language=b['language'],characters=len(text),at_least_three=n,top_count=mx,last_window_occurrence_count=last,at_least_three_if_last_window_omitted=n-(last==3)))
 save('BOOK_REPEAT_CAPACITY.json',dict(status='DONE',method='Every length24 substring, including the final possible start; normalized by pinned751 source code. Independent JS Map and Python Counter agree for all9 books.',books=sorted(independent,key=lambda q:(q['language'],q['book'])),correction='Kalevala EN5375/top69 confirmed; FI7407/top187 under the pinned normalization and full start range, one above the quoted7406. No capacity value is a seed or a source selector.'))
 old=[]
 for r in rows(ROOT/'results/marathon37_20261030/generated/pilot/rows.jsonl'):
  if r['id'] in ['RECORD_SLOTS__K0','RECORD_SLOTS__K0_NULL']:old.append(r)
 save('OWNER_RECORD_RECOUNT.json',{id:dict(n=len(x),J=desc([r['J'] for r in x]),S2=desc([r['S2'] for r in x]),E8=desc([r['E8'] for r in x if r['E8'] is not None])) for id in ['RECORD_SLOTS__K0','RECORD_SLOTS__K0_NULL'] if (x:=[r for r in old if r['id']==id])})
 owner=read(D/'OWNER_PROSE_RECOUNT.json');by=collections.Counter(str(q['book']['id'] if isinstance(q['book'],dict) else q['book']) for q in owner['qualifying']);save('OWNER_10_BOOKS.json',dict(n=len(owner['qualifying']),books=dict(by),distinct_source_trials=len({q['trial'] for q in owner['qualifying']}),trials=sorted({q['trial'] for q in owner['qualifying']})))
 saved={**read(D/'SAVED_TABLES_PART0.json'),**read(D/'SAVED_TABLES_PART1.json')}
 save('SAVED_SMALL_CLASS_PROBABILITY.json',{k:dict(**v['detected_small_given_plain_small'],exact95=ev(v['detected_small_given_plain_small']['k'],v['detected_small_given_plain_small']['n'])['exact95']) for k,v in saved.items()})
 # Collect completed prefix/source validation receipts without rerunning passed checks.
 for slot in range(2):
  p=read(G/f'prefixcheck{slot}.json');assert p['sources']==13*1024;save(f'VALIDATION_PREFIX_PART{slot}.json',p)
 save('SOURCE_VALIDATION.json',dict(status='PASS',sources=26624,independent_literal_census_sources=13*64,settles=[0,3],per_part=[read(D/f'VALIDATION_SOURCE_PART{k}.json')['sources'] for k in range(2)],prefix_sources=sum(read(G/f'prefixcheck{k}.json')['sources'] for k in range(2)),dropped_source_seed_replays=sum(read(G/f'prefixcheck{k}.json')['dropped_seed_replays'] for k in range(2)),whole_source_objects_first4_each_language_law=13*8,independence='Python word recipes plus independently normalized pinned public books; shared permitted frozen TB3 base replayed separately. Native literal-run census checked against substring-anchor/BFS implementation.'))
 save('LATE_DESCRIPTIVE_SCOPE.json',dict(role='DESCRIPTIVE',status='LATE_DESCRIPTIVE',tables=['BOOK_REPEAT_CAPACITY','OWNER_RECORD_RECOUNT','OWNER_10_BOOKS','SAVED_SMALL_CLASS_PROBABILITY'],selection_or_verdict_effect=False,rule='These tables complete saved descriptive reporting. No source, menu, parameter, key, counter, gate or power setting changes.'))
 checkpoint('late_descriptive',1,status='DONE');return True
