import sys,pathlib;sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from controls757 import *
import re

def main():
 clock('pre_frontier_supplement_before');books={};manifest=load(G/'pinned745/generated/closure/vendor/results/fingerprint_catalogue_20261029/PROTOCOL.json')['source']['books']
 for b in manifest:
  path=G/'pinned745/generated/public'/b['path'];assert sha(path)==b['sha256'];text=path.read_text();m=re.search(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG[^\n]*\n',text,re.I)
  if m:text=text[m.end():]
  m=re.search(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG',text,re.I)
  if m:text=text[:m.start()]
  text=re.sub('[^A-Z]+' if b['language']=='en' else '[^A-ZÄÖÅ]+',' ',text.upper()).strip();books[str(b['book'])]=text
 by=collections.defaultdict(dict);characters=0;count=0;attempts=collections.Counter()
 for s in stream(G/'source_audit.jsonl'):
  if s.get('status'):continue
  wholecheck(s);count+=1;ids={};graph=[]
  for i in range(9):
   for t,tag in enumerate(s['provenance'][i]):
    if tag not in ids:ids[tag]=len(ids)
    graph.append(ids[tag])
    if tag.startswith('protected:'):continue
    book,at=tag.split(':');assert s['alphabet'][s['pt'][i][t]]==books[book][int(at)];characters+=1
  by[s['law']][s['trial']]=objsha(graph);attempts[s['law']]+=s['attempts']
 duplicates=[]
 for a,b in itertools.combinations(by,2):
  ts=by[a].keys()&by[b].keys()
  if ts and all(by[a][t]==by[b][t] for t in ts):duplicates.append([a,b])
 assert not duplicates
 save('PUBLIC_DONOR_AND_DUPLICATE_AUDIT.json',dict(status='PASS',normalized_public_books=len(books),source_objects=count,independently_verified_donor_characters=characters,whole_law_equality_graph_duplicates=duplicates,scope='All post-protected donor coordinates, private fillers and both window types; independent Python normalization of hash-pinned raw public corpora. Protected openings supplied by unchanged745 pipeline.'))
 # Source acceptance is a structural preflight: illegal status removes both machine cells,
 # before either cipher is generated; it never rekeys, redraws or uses a cipher value.
 def legal(cells,sources):
  bad={s['law'] for s in sources if s.get('status')=='ILLEGAL_SOURCE'}
  return [a for a in cells if a.split('__')[0] not in bad],sorted(bad)
 fixture_cells=['BAD__K0','BAD__IRREG_R6_3','GOOD__K0'];kept,bad=legal(fixture_cells,[dict(law='BAD',status='ILLEGAL_SOURCE'),dict(law='GOOD')]);assert kept==['GOOD__K0'] and bad==['BAD']
 arms=['AW__K0','AW__IRREG_R6_3','ALT__K0'];rr=[]
 for t in range(64):
  rr.extend([primitive(t,'BASELINE__K0',False,False),primitive(t,'BASELINE__IRREG_R6_3',False,False)])
  rr.extend(primitive(t,a,t<(16 if a.endswith('IRREG_R6_3') else 32)) for a in arms)
 fr=frontier(json.loads(canon(rr)),arms);assert fr['selected']==arms[:2],fr['selected']
 save('RANK_SOURCE_GUARD_CONTROLS.json',dict(status='PASS',same_setting_other_machine_preferred=fr['selected'],source_illegal_drops_both_machines=True,no_cipher_value_in_source_guard=True,positive_fixture=fixture_cells,kept=kept))
 proto=load(P/'PROTOCOL.json');proto['source_legality_each_stage']='Run all required fresh sources before cipher generation. Any source exhausting the frozen20000-proposal guard marks that setting ILLEGAL_SOURCE for the stage; omit both machine cells, with no source or key redraw. Legal sources are cached and used unchanged. Illegal settings and partial source attempts remain in receipts.';save('PROTOCOL.json',proto)
 ck=load(P/'CONTROL_CHECKLIST.json');ck['items']['every_null']['receipt']='INSTRUMENT_CHECKPOINT.json';ck['items']['known_map_exact_truth']=dict(role='VERDICT',status='DONE',receipt='STRICT_KNOWN_MAP_CONTROL.json');ck['items']['public_donor_coordinates_and_no_duplicate_laws']=dict(role='VERDICT',status='DONE',receipt='PUBLIC_DONOR_AND_DUPLICATE_AUDIT.json');ck['items']['source_guard_and_rank_pair_preference']=dict(role='VERDICT',status='DONE',receipt='RANK_SOURCE_GUARD_CONTROLS.json');save('CONTROL_CHECKLIST.json',ck)
 rep=load(P/'REPAIRS.json');rep['preblock_no_value'].append('Resume helper initially shadowed its controls-module alias via wildcard import; corrected alias, no measurements changed.');save('REPAIRS.json',rep);seal(checklist_sha256=sha(P/'CONTROL_CHECKLIST.json'));save('PRE_FRONTIER_SUPPLEMENT.json',dict(status='PASS',all_checklist_entries_done=all(e['status']=='DONE' for e in ck['items'].values()),logic_repairs=len(rep['wrong_value_logic']),source_guard_semantics=proto['source_legality_each_stage']));clock('pre_frontier_supplement_checkpoint')
if __name__=='__main__':main()
