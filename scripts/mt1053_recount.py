"""Saved-packet/source/physical recount; no recovery solver or new draws."""
from mt1053_common import *
from mt1053_plants import choose,normalize
from mt1053_ties import ties
def graph_counts(maps,opening=False):
 # Independent breadth-first components, separate from the builder union-find.
 adj=[set()for _ in range(sum(L))];direct=set()
 def edge(b,s,c,t):
  a=OFF[b]+s;d=OFF[c]+t;adj[a].add(d);adj[d].add(a);direct.add(tuple(sorted((a,d))))
 for h in maps:
  for k in range(h['length']):edge(h['i'],h['start']+k,h['j'],h['other_start']+k)
 if opening:
  for i,j in itertools.combinations(range(9),2):
   for k in range(target_lcp(i,j)):edge(i,k,j,k)
 seen=set();classes=[]
 for i,neighbors in enumerate(adj):
  if i in seen or not neighbors:continue
  seen.add(i);todo=[i];component=[]
  while todo:
   j=todo.pop();component.append(j)
   for k in adj[j]:
    if k not in seen:seen.add(k);todo.append(k)
  classes.append(sorted(component))
 return dict(positions=sum(map(len,classes)),classes=len(classes),rank=sum(len(c)-1 for c in classes),histogram=dict(collections.Counter(map(len,classes))),direct_pairs=len(direct),closure_pairs=sum(len(c)*(len(c)-1)//2 for c in classes))
def main():
 clock('closeout_recount_before');pinned=read(R/'PINS1053.json')
 for p in pinned['files']:assert sha(p['path'])==p['sha256'],('historical_pin_changed',p['path'])
 assert sha(pinned['geometry']['path'])==pinned['geometry']['sha256']
 maps=read(R/'GEOMETRY1053.json')['passages'];graph=graph_counts(maps);combined=graph_counts(maps,True)
 assert(graph['positions'],graph['classes'],graph['direct_pairs'],graph['closure_pairs'])==(363,111,365,482)
 assert(combined['positions'],combined['classes'])==(514,153)
 phy={};definitions(ROOT/'scripts/hy1019_physical.py',{'physical_key','encrypt','decode'},phy)
 independent=dict(globals(),LENGTHS=L);definitions(ROOT/'scripts/mtn973_independent.py',{'pattern','equivalent','independent_blocks'},independent)
 res=read(R/'RESERVATIONS1053.json');books=read(R/'SOURCES_DEVELOPMENT1053.json')['books'];old=read(G/'freshness_inventory.json')
 assert not({b['book']for b in books}&set(old['ids']))
 for b in books:
  assert not({b['raw_sha256'],b['normalized_sha256'],b['collapsed_sha256']}&set(old['hashes']))
  for key in ['raw','normalized','segments']:assert sha(b[key]['path'])==b[key]['sha256']
 retired=read(ROOT/'results/redteam_p1_anneal_1052_20261105/RESERVATIONS1052.json')['retired_used_ids'];assert set(retired)<=set(old['ids'])
 original=json.loads(subprocess.check_output(['git','show','6e08638f9:results/map_tied_p1_1053_20261105/RESERVATIONS1053.json']))
 assert original['plant_count']==0 and original['reserved_ids']==res['reserved_ids']
 stage0utc=next(json.loads(s)['utc']for s in(R/'CLOCK1053.jsonl').read_text().splitlines()if json.loads(s)['stage']=='stage0_checkpoint')
 firstplant=next(json.loads(s)['utc']for s in(R/'CLOCK1053.jsonl').read_text().splitlines()if json.loads(s)['stage']=='stage1_development_built')
 published=subprocess.check_output(['git','show','-s','--format=%cI','6e08638f9'],text=True).strip();assert dt.datetime.fromisoformat(published)<dt.datetime.fromisoformat(firstplant)
 rows=[];measured=read(R/'TIES1053.json')['rows'];seal=read(R/'DEV_SEAL1053.json')
 for c in seal['cases']:
  for key in ['input','answer']:assert sha(c[key]['path'])==c[key]['sha256']
  p=read(c['input']['path']);answer=read(c['answer']['path']);text=answer['text'];framing(text);framing(p['ct']);assert p['cr']==[row[:n]for row,n in zip(text,SHAPE)]
  rebuilt,source=choose(books,1053100000+c['case']);assert rebuilt==text and canon(source)==canon(answer['source'])==canon(c['source'])
  assert encrypt(answer['w'],answer['q'],text,27)==p['ct']
  assert phy['encrypt']('M61_A4',answer['w'],answer['q'],text,27)==p['ct']
  assert phy['decode']('M61_A4',answer['w'],answer['q'],p['ct'],27)==text
  assert decode_legal(answer['w'],answer['q'],p['ct'],p['cr'],27)==text
  map_checks=[]
  for h in maps:
   assert text[h['i']][h['start']:h['end']]==text[h['j']][h['other_start']:h['other_end']]
   ca=p['ct'][h['i']][h['start']:h['end']];cb=p['ct'][h['j']][h['other_start']:h['other_end']]
   isomorphic=independent['pattern'](ca)==independent['pattern'](cb);assert isomorphic
   rich=len(ca)-len(set(ca));literal=sum(a==b for a,b in zip(ca,cb))
   map_checks.append(dict(i=h['i'],j=h['j'],start=h['start'],other_start=h['other_start'],length=h['length'],isomorphic=True,rich=rich,literal=literal,passes759_strength_and_literal=rich>=3 and 4*literal<=len(ca)))
  chars=0
  for w in source['copy_windows']:
   corpus=(G/f'books/A27_{w["book"]}.txt').read_text();expected=[ABC[27].index(c)for c in corpus[w['offset']:w['offset']+w['length']]]
   for b,t in w['locations']:assert text[b][t:t+w['length']]==expected;chars+=w['length']
  assert chars==363
  z=ties(p['ct']);assert z==read(measured[c['case']]['ties']['path']);assert z['passages']==independent['independent_blocks'](p['ct'])
  flat=sum(text,[]);true=sum(flat[a]==flat[b]for a,b in z['pairs']);false=len(z['pairs'])-true
  assert(true,false,z['positions'])==(measured[c['case']]['true_pairs'],measured[c['case']]['false_pairs'],measured[c['case']]['positions'])
  # Report the untrimmed diagnostic without changing m=6 or its gate outcome.
  rawpairs={(OFF[h['i']]+h['s']+k,OFF[h['j']]+h['u']+k)for h in z['passages']for k in range(h['n'])}
  rawpositions=len({i for p in rawpairs for i in p})
  rows.append(dict(case=c['case'],plaintext_characters=1027,all36opening_forks=True,all18exact_copies=True,all18ciphertext_windows_isomorphic=True,map_window_diagnostics=map_checks,geometry_replayed=True,deterministic_source_seed_replay=True,independent_physical_encrypt_and_decode=True,source_window_characters_checked=chars,overlay_windows=len(source['copy_windows']),overlay_joins=len(source['overlay_joins']),base_joins=len(source['base1040']['joins']),individual_copy_ends_both_word_boundaries=sum(w['start_word_boundary']and w['end_word_boundary']for w in source['passage_boundaries']),individual_copy_end_pairs=36,detector_exact_agreement=True,detector_hits=len(z['passages']),trimmed_positions=z['positions'],true_pairs=true,false_pairs=false,raw_untrimmed_positions_diagnostic=rawpositions,raw_diagnostic_changes_gate=False))
 assert not(R/'REQUEST_DRAFT_1053.json').exists()
 assert read(R/'PILOT1053.json')['search_calls']==0 and read(R/'GATE1053.json')['search_calls']==0
 write(R/'RECOUNT1053.json',dict(status='PASS',qualification='Recount validates the failed development prerequisite; no Stage2 decoder validation or recovery-power claim.',historical_pins_verified=len(pinned['files']),rows=rows,physical_characters_per_implementation=2054,graph=graph,combined_graph=combined,initial_reservation_commit='6e08638f9',initial_reservation_commit_utc=published,first_plant_utc=firstplant,reservation_pushed_before_plant=True,retired1052_ids_in_freshness_audit=retired,selected_books_fresh_by_id_and_three_hashes=True,source_hashes_checked=True,search_calls=0,request_draft_exists=False))
 clock('closeout_recount_checkpoint',physical_characters=2054,plants=2,search_calls=0)
if __name__=='__main__':main()
