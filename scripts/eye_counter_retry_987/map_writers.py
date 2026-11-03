"""Cross-build writer partners: call-graph anchors plus local code similarity."""
import collections,difflib,json,re
from common import *
from discover import Image

def norm(rows,field):
 out=[]
 for i in rows:
  m=i.mnemonic;o=i.op_str
  if m=='call' or m.startswith('j'):o='TARGET'
  o=re.sub(r'0x[0-9a-f]{6,}','ADDR',o)
  o=o.replace(hex(field),'FIELD')
  out.append(m+' '+o)
 return out
def main():
 clock('stage3_writer_mapping_start');images={b:Image(b) for b in BUILDS};censuses={b:load_census(b) for b in BUILDS};allwrites={}
 for b,c in censuses.items():
  allwrites[b]=[r for r in c['accesses'] if r['base_class'] in ('GAME','UNKNOWN') and r['kind'] in ('WRITE','ZERO','INC','DEC','COPY','RANGE')]
 contexts={}
 for b,rows in allwrites.items():
  im=images[b]
  for r in rows:
   a=int(r['address'],16);f=int(r['function'],16);start=max(f,a-80);raw=im.bytes(start,a-start+80);ins=im.ins(f,a-f+80);around=[i for i in ins if a-70<=i.address<=a+70];contexts[b,a]=(raw,norm(around,im.cfg['field']))
 mappings=[]
 for r in allwrites['current']:
  a=int(r['address'],16);raw,ns=contexts['current',a];candidates=[]
  for old in allwrites['october']:
   if old['kind']!=r['kind'] or old.get('width')!=r.get('width'):continue
   oldraw,oldns=contexts['october',int(old['address'],16)];byte=difflib.SequenceMatcher(None,raw,oldraw,autojunk=False).ratio();asm=difflib.SequenceMatcher(None,ns,oldns,autojunk=False).ratio();score=.35*byte+.65*asm
   candidates.append(dict(october=old['address'],october_function=old['function'],raw_byte_similarity=round(byte,6),normalized_instruction_similarity=round(asm,6),score=round(score,6)))
  candidates.sort(key=lambda r:-r['score']);known=a==BUILDS['current']['zero'];partner=hex(BUILDS['october']['zero']) if known else None
  mappings.append(dict(current=r['address'],current_function=r['function'],current_class=r['base_class'],partner=partner,status='PROVED_ANCHOR_ROLE' if known else 'UNKNOWN_CANDIDATE_PARTNERS_ONLY',call_graph_evidence='Both addresses are the field-zero stores inside the constructor called by the independently pinned lazy singleton getter.' if known else 'Possible same-kind/width field store; generic object type and caller role unresolved.',informative_string_evidence='No field-name string is attached to this store; no name is invented.',similarity_candidates=candidates[:3]))
 out=dict(builds={b:dict(field=hex(BUILDS[b]['field']),Game_writers=[r for r in rows if r['base_class']=='GAME'],UNKNOWN_possible_writers=[r for r in rows if r['base_class']=='UNKNOWN'],range_copy_candidates=censuses[b]['range_copy_candidates'],compiler_store_runs_receipt='STRUCT_COPIES_'+b+'.json') for b,rows in allwrites.items()},current_to_october=mappings,limits='Every unresolved possible writer remains listed. Local byte similarity is a candidate ranking, not proof of equivalent object types or lifecycle.')
 (OUT/'WRITERS_both.json').write_text(json.dumps(out,separators=(',',':'))+'\n');clock('stage3_writer_mapping_complete',Game_writers={b:len(out['builds'][b]['Game_writers']) for b in BUILDS},unknown_writers={b:len(out['builds'][b]['UNKNOWN_possible_writers']) for b in BUILDS})
if __name__=='__main__':main()
