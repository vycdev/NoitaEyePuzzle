"""Static literal-link continuation of the already inspected25 October alchemy assets.
No Eye input, game/source execution, external source, seed experiment or native scan.
Stages: prepare records roots/index and extracts links only; follow reads one recorded
frontier; finalize writes compact receipts after manual inspection of linked source.
"""
import argparse
import hashlib
import json
import re
import struct
from pathlib import Path

WAK='results/historical_first_release_v1/generated/payload-2326595580679356504/data/data.wak'
FULL_SHA='4afafaa1598444488132e9fe80b76ba6ec999496728fef454404e11b6fed3a4f'
INDEX_SHA='a68b903dfc76bc20401f0e10251b3eea4ac51a0ca737777f720a205e15f5aa83'
PRIOR='results/tier1_game_codebooks_20261010/INPUTS.json'
PRIOR_SHA='61b4707d41d93099284fcdc6333a8b4d81ade51f64c8204de2f661dc6f8676a0'
DOCS=['AGENTS.md','notes/SOLVE_GOAL.md','notes/IDEAS.md','notes/UNCLEAR_TRIAGE.md','notes/GAME_MECHANISMS_LOCAL.md','notes/DEV_STATEMENTS.md']
ROOTS=[
'data/scripts/animals/enlightened_alchemist_init.lua',
'data/scripts/animals/failed_alchemist_b_death.lua',
'data/scripts/biomes/alchemist_secret.lua',
'data/scripts/buildings/failed_alchemist_orb.lua',
'data/scripts/buildings/failed_alchemist_orb_death.lua',
'data/biome/alchemist_secret.xml',
'data/buildings_gfx/failed_alchemist_orb.xml',
'data/enemies_gfx/alchemist.xml',
'data/enemies_gfx/enlightened_alchemist.xml',
'data/enemies_gfx/failed_alchemist.xml',
'data/enemies_gfx/failed_alchemist_b.xml',
'data/entities/animals/alchemist.xml',
'data/entities/animals/enlightened_alchemist.xml',
'data/entities/animals/failed_alchemist.xml',
'data/entities/animals/failed_alchemist_b.xml',
'data/entities/animals/boss_alchemist/boss_alchemist.xml',
'data/entities/animals/boss_alchemist/boss_alchemist_sprite.xml',
'data/entities/animals/boss_alchemist/enlightened_alchemist_boss.xml',
'data/entities/animals/crypt/enlightened_alchemist.xml',
'data/entities/animals/crypt/failed_alchemist.xml',
'data/entities/buildings/failed_alchemist_orb.xml',
'data/particles/enlightened_alchemist_halo_dark.xml',
'data/particles/enlightened_alchemist_halo_elec.xml',
'data/particles/enlightened_alchemist_halo_fire.xml',
'data/particles/enlightened_alchemist_halo_light.xml']
# Predeclared resource boundary. No selection based on any candidate output.
MAX_NEW_MEMBERS=80
MAX_NEW_BYTES=1048576
MAX_DEPTH=3
PATH_RE=re.compile(r'data/[A-Za-z0-9_./-]+\.(?:lua|xml|txt|png)(?![A-Za-z0-9_])')


def sha(b):return hashlib.sha256(b).hexdigest()
def pin(b):return {'bytes':len(b),'sha256':sha(b),'canonical_LF_sha256':sha(b.replace(b'\r\n',b'\n').replace(b'\r',b'\n'))}
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def save(p,x):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')

def index(wak):
 size=wak.stat().st_size
 with wak.open('rb') as f:
  h=f.read(16)
  if len(h)!=16:raise ValueError('truncated header')
  version,count,first,padding=struct.unpack('<4I',h)
  if (version,count,first,padding)!=(0,12144,654784,0) or size!=34614072:raise ValueError('October metadata differs')
  f.seek(0);b=f.read(first)
 if sha(b)!=INDEX_SHA:raise ValueError('October index pin differs')
 rows=[];cursor=16;names=set()
 for _ in range(count):
  if cursor+12>first:raise ValueError('short entry')
  off,sizeentry,n=struct.unpack_from('<3I',b,cursor);cursor+=12
  if cursor+n>first:raise ValueError('short name')
  name=b[cursor:cursor+n].decode('utf-8');cursor+=n
  if name in names or not name.startswith('data/') or '..' in name.split('/') or off<first or off+sizeentry>size:raise ValueError('invalid entry')
  names.add(name);rows.append({'member':name,'offset':off,'bytes':sizeentry})
 if cursor!=first:raise ValueError('index endpoint')
 return {x['member']:x for x in rows},{'path':WAK,'bytes':size,'entry_count':count,'header_index_bytes':first,'header_index_sha256':sha(b),'inherited_full_sha256':FULL_SHA,'full_hash_recomputed':False,'full_hash_attribution':PRIOR+' and notes/GAME_MECHANISMS_LOCAL.md; stat/header/index verified, individual selected payloads separately pinned'}

def payload(wak,row):
 with wak.open('rb') as f:f.seek(row['offset']);b=f.read(row['bytes'])
 if len(b)!=row['bytes']:raise ValueError('short payload')
 return b

def references(member,b,depth):
 text=b.decode('utf-8-sig');edges=[];dynamic=[]
 for number,line in enumerate(text.splitlines(),1):
  for m in PATH_RE.finditer(line):
   target=m.group(0)
   if '..' in target.split('/'):raise ValueError('unsafe literal link')
   edges.append({'origin_member':member,'line':number,'literal_target':target,'origin_depth':depth,'context':line.strip(),'text_member':target.endswith(('.lua','.xml','.txt')),'comment_or_inactive_possible':line.lstrip().startswith(('--','<!--'))})
  if 'data/' in line and ( '..' in line or 'string.format' in line) and not PATH_RE.search(line):
   dynamic.append({'origin_member':member,'line':number,'context':line.strip(),'status':'nonliteral target not resolved'})
 return edges,dynamic

def frontier(state,lookup):
 seen=set(ROOTS)|{x['member'] for x in state['read_new']};targets={};excluded=[]
 for e in state['edges']:
  n=e['literal_target']
  if n in seen:continue
  if not e['text_member']:
   excluded.append({**e,'reason':'image payload not opened; no text generator capacity'});continue
  if n not in lookup:
   excluded.append({**e,'reason':'exact literal member absent from pinned October index'});continue
  if e['origin_depth']>=MAX_DEPTH:
   excluded.append({**e,'reason':'predeclared linked-depth boundary'});continue
  targets.setdefault(n,{'member':n,**lookup[n],'depth':e['origin_depth']+1,'origin_links':[]})['origin_links'].append(e)
 selected=list(targets.values())
 total=sum(x['bytes'] for x in state['read_new'])+sum(x['bytes'] for x in selected)
 if len(state['read_new'])+len(selected)>MAX_NEW_MEMBERS or total>MAX_NEW_BYTES:
  return [],excluded,{'status':'resource cap before new payload access','pending_exact_targets':selected,'selected_total_bytes_if_read':total}
 return selected,excluded,None

def fixture():
 e,d=references('fixture.xml',b'<Entity><Base file="data/a.xml"/><Lua script="data/b.lua"/><Sprite file="data/c.png"/></Entity>',0)
 assert [x['literal_target'] for x in e]==['data/a.xml','data/b.lua','data/c.png'] and [x['text_member'] for x in e]==[True,True,False]
 e,d=references('fixture.lua',b'EntityLoad("data/entities/" .. typ .. ".xml")',0)
 assert e==[] and len(d)==1
 return {'literal_XML_Lua_and_image_classification':'PASS','dynamic_paths_not_invented':'PASS'}

def prepare(root,out):
 if (out/'INPUTS.json').exists():inp=load(out/'INPUTS.json')
 else:
  inp={'date':'2026-10-11','purpose':'Existing LOCAL LC/AP generator locator; source-only dependency continuation, not Eye/cipher screen.','owned_paths':['scripts/tier1_alchemy_linked_locator.py',str(out)],'initial_read_allowlist':DOCS,'document_pins':{n:pin((root/n).read_bytes()) for n in DOCS},'metadata_allowlist_recorded_before_read':[{'path':PRIOR,'origin':'notes/GAME_MECHANISMS_LOCAL.md:15, original S04 INPUTS receipt'}],'archive_allowlist':[{'path':WAK,'origin':'notes/GAME_MECHANISMS_LOCAL.md:21'}],'new_payload_allowlist':[],'Eye_input_reads':0,'cipher_trials':0,'execution':'Static text/metadata only; no game/source/native execution or new source retrieval.'}
  save(out/'INPUTS.json',inp)
 prior=(root/PRIOR).read_bytes()
 if sha(prior)!=PRIOR_SHA or load(root/PRIOR)['archive']['sha256']!=FULL_SHA:raise ValueError('prior pin differs')
 lookup,archive=index(root/WAK)
 old=[lookup[n] for n in ROOTS]
 assert len(old)==25 and sum(x['bytes'] for x in old)==59992
 inp.update(archive=archive,method='Literal data/*.lua/xml/txt dependencies only from25 already inspected roots; root text reopened ONLY to extract links, not to repeat alchemy audit. PNG links recorded but payload not read.',resource_caps={'new_members':MAX_NEW_MEMBERS,'new_bytes':MAX_NEW_BYTES,'linked_depth':MAX_DEPTH},previously_inspected_roots_recorded_before_reference_extraction=[{**x,'origin':'notes/GAME_MECHANISMS_LOCAL.md:75..96 and115..116; prior25-member scope'} for x in old],fixture_checks=fixture(),execution_source=pin(Path(__file__).read_bytes()))
 save(out/'INPUTS.json',inp)
 (out/'generated').mkdir(exist_ok=True);(out/'generated/EXECUTED_SOURCE.py').write_bytes(Path(__file__).read_bytes())
 state={'read_new':[],'edges':[],'dynamic_unresolved':[],'root_reference_extractions':[],'pending':[],'excluded':[],'cap':None}
 concat=b''
 for i,row in enumerate(old):
  b=payload(root/WAK,row)
  if i<20:concat+=b
  edges,dynamic=references(row['member'],b,0)
  state['edges']+=edges;state['dynamic_unresolved']+=dynamic
  state['root_reference_extractions'].append({**row,**pin(b),'literal_reference_occurrences':len(edges),'purpose':'dependency reference extraction only, no repeated content audit'})
 if sha(concat)!='5bd6be2401709e07db1b4d43ada3f6a7dac258a5c046acbfe0c6b88994a6e0ea':raise ValueError('prior20 raw byte concatenation differs')
 state['pending'],state['excluded'],state['cap']=frontier(state,lookup)
 inp['new_payload_allowlist']=state['pending'];save(out/'INPUTS.json',inp);save(out/'generated/DEPENDENCY_STATE.json',state)
 print(json.dumps({'prior_roots':25,'root_link_occurrences':len(state['edges']),'new_exact_frontier':len(state['pending']),'bytes':sum(x['bytes'] for x in state['pending']),'cap':state['cap']}))
 for x in state['pending']:print(x['member'],x['bytes'],'FROM',x['origin_links'][0]['origin_member'],x['origin_links'][0]['line'])

def follow(root,out,member=None):
 inp=load(out/'INPUTS.json');state=load(out/'generated/DEPENDENCY_STATE.json');lookup,archive=index(root/WAK)
 if inp['execution_source']['sha256']!=sha(Path(__file__).read_bytes()):raise ValueError('executed source changed')
 pending=state['pending']
 if member is not None:
  candidates=state['pending']+(state['cap']['pending_exact_targets'] if state['cap'] else [])
  pending=[x for x in candidates if x['member']==member]
  if len(pending)!=1:raise ValueError('selected member not exactly one recorded frontier path')
  if len(state['read_new'])+1>MAX_NEW_MEMBERS or sum(x['bytes'] for x in state['read_new'])+pending[0]['bytes']>MAX_NEW_BYTES:raise ValueError('selected text-source cap')
  if not any(x['member']==member for x in inp['new_payload_allowlist']):inp['new_payload_allowlist'].append(pending[0])
  inp.setdefault('selected_frontier_decisions',[]).append({'member':member,'origin_links':pending[0]['origin_links'],'reason':'Root authorized prioritizing exact potion-content/LC/AP literal links; unrelated recorded branches remain unexamined.','recorded_before_payload_access':True})
  save(out/'INPUTS.json',inp)
 # These exact payloads and originating references were saved by the preceding stage.
 if not pending:print('NO UNREAD RECORDED FRONTIER');return
 assert all(x in inp['new_payload_allowlist'] for x in pending)
 printed=[]
 for row in pending:
  b=payload(root/WAK,row);n=len(state['read_new'])+1
  rel=f'generated/linked-{n:03d}-{Path(row["member"]).name}'
  (out/rel).write_bytes(b)
  entry={**row,**pin(b),'generated_path':rel}
  state['read_new'].append(entry)
  e,d=references(row['member'],b,row['depth']);state['edges']+=e;state['dynamic_unresolved']+=d
  printed.append({'member':row['member'],'depth':row['depth'],'bytes':len(b),'sha256':sha(b),'references':len(e),'nonliteral_paths':len(d),'recipe_term_lines':[{'line':i,'text':l.strip()} for i,l in enumerate(b.decode('utf-8-sig').splitlines(),1) if re.search(r'precursor|concoction|lively|alchemy|alchemic|magic_liquid_hp_regeneration|magic_liquid_random_polymorph',l,re.I)]})
 state['pending'],state['excluded'],state['cap']=frontier(state,lookup)
 for row in state['pending']:
  if not any(x['member']==row['member'] for x in inp['new_payload_allowlist']):inp['new_payload_allowlist'].append(row)
 save(out/'INPUTS.json',inp);save(out/'generated/DEPENDENCY_STATE.json',state)
 print(json.dumps({'opened':printed,'new_exact_frontier':len(state['pending']),'pending_bytes':sum(x['bytes'] for x in state['pending']),'cap':state['cap']},ensure_ascii=False))
 for x in state['pending']:print('NEXT',x['member'],x['bytes'],'FROM',x['origin_links'][0]['origin_member'],x['origin_links'][0]['line'])

def finalize(root,out):
 inp=load(out/'INPUTS.json');state=load(out/'generated/DEPENDENCY_STATE.json')
 gen=['generated/EXECUTED_SOURCE.py','generated/DEPENDENCY_STATE.json']+[n for n in ['generated/EXECUTED_SOURCE_INITIAL.py','generated/EXECUTED_SOURCE_SELECTED.py'] if (out/n).exists()]+[x['generated_path'] for x in state['read_new']]
 result={'date':'2026-10-11','purpose':inp['purpose'],'status':'SOURCE INSPECTION PENDING','Eye_input_reads':0,'cipher_trials':0,'prior_root_reference_extractions':25,'repeated_prior_content_audits':0,'new_linked_members':len(state['read_new']),'new_linked_bytes':sum(x['bytes'] for x in state['read_new']),'member_pins':state['read_new'],'literal_dependency_occurrences':len(state['edges']),'unopened_recorded_frontier':state['pending'],'resource_cap':state['cap'],'unresolved_nonliteral_paths':state['dynamic_unresolved'],'excluded_or_absent_links':state['excluded'],'source_pin':inp['execution_source'],'generated_manifest':{n:{'path':n,**pin((out/n).read_bytes())} for n in gen},'regenerate':['python -X utf8 scripts/tier1_alchemy_linked_locator.py --repo . --out <new-output-directory> --stage '+v for v in ['prepare','follow','follow','follow --member data/scripts/items/potion.lua','finalize']],'dependencies':'Python standard library; exact existing pinned October archive; metadata receipts only, no game source imports','seeds':None,'limits':['Only literal edges from25 prior alchemy-name roots, text-linked traversal depth<=3/new80 members/1MiB.','Absent links and nonliteral path constructions not invented. Image payloads not opened.','No May/current archive sweep, native game binaries, Eye inputs or game execution.','Not archive-wide absence, individual author attribution, native-generator inference, or Eye/seed-rule claim.']}
 save(out/'RESULT.json',result);print(json.dumps({k:result[k] for k in ['new_linked_members','new_linked_bytes','literal_dependency_occurrences','resource_cap']}))

def main():
 a=argparse.ArgumentParser(description=__doc__);a.add_argument('--repo',type=Path,required=True);a.add_argument('--out',type=Path,required=True);a.add_argument('--stage',choices=['prepare','follow','finalize'],required=True);a.add_argument('--member',default=None,help='Only one exact previously recorded frontier member; no path invention');v=a.parse_args();
 if v.stage=='follow':follow(v.repo.resolve(),v.out.resolve(),v.member)
 else:globals()[v.stage](v.repo.resolve(),v.out.resolve())
if __name__=='__main__':main()
