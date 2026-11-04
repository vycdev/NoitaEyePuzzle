"""All raw Finnish word starts, retaining1002 sections, maps, tree and tiers."""
from fw1009_common import *
from fw1009_extract import segments,normalized_map
from fw1009_tree import prefix,all_count,tuples
from fw1009_ordered import census,oracle
from fw1009_tree_recount import census as independent
import bisect

def windows(s,A,rep):
 rows=[];audit=[]
 for section,lines in segments(s):
  raw,text,mapping=normalized_map(''.join(x for _,x in lines),A,rep)
  offsets=[];z=0
  for lineid,line in lines:offsets.append((z,lineid));z+=len(unicodedata.normalize('NFC',line.lower()))
  seen=set()
  for m in re.finditer(r'(?<![a-zäöå])[a-zäöå]+',raw):
   off=mapping[m.start()]
   while off<len(text)and text[off]==' ':off+=1
   if off in seen or off>=len(text):continue
   seen.add(off);j=max(0,bisect.bisect_right([p for p,_ in offsets],m.start())-1)
   rows.append(dict(line=len(rows)+1,source_line=offsets[j][1],runo=section,offset=off,raw_offset=m.start(),text=text[off:off+max(L)+1],start_kind='word_start'))
  audit.append(dict(section=section,lines=len(lines),characters=len(text),normalized_sha256=hashlib.sha256(text.encode()).hexdigest(),raw_word_starts=len(list(re.finditer(r'(?<![a-zäöå])[a-zäöå]+',raw)))))
 return rows,audit

def contiguous_entries(rows):
 lookup={r['line']:r for r in rows};seen=set();out=[]
 import heapq
 for tier in ['A','B']:
  gens=[]
  for section in sorted({r['runo']for r in rows}):
   rs=[r for r in rows if r['runo']==section]
   if all_count(rs):gens.append(tuples(rs,increasing=tier=='A'))
  for ls in heapq.merge(*gens):
   if tier=='B'and ls==sorted(ls):continue
   strings=tuple(lookup[k]['text'][:n]for k,n in zip(ls,SHAPES['A4']))
   if strings in seen:continue
   seen.add(strings);out.append(dict(id=tier+':'+':'.join(map(str,ls)),tier=tier,lines=ls,runos=[lookup[k]['runo']for k in ls],prefixes=list(strings)))
 return out

def main():
 clock('stage2_before');oracle();assert not(R/'EYE_HIT1009.json').exists()
 specs=[s for s in read(OG/'source_specs.json')if s['id']in ['KAL_FI','KANTELETAR']];stats=[];started=time.monotonic();pilot=None
 for s in specs:
  source_start=time.monotonic()
  for rep in ['R1','R2']:
   for A in [27,30]:
    clock('wordstart_cell_before',source=s['id'],representation=rep,A=A)
    t=time.monotonic();rows,audit=windows(s,A,rep);wp=G/f'wordstarts_{s["id"]}_{rep}_{A}.json';write(wp,rows);write(G/f'wordstart_segments_{s["id"]}_{rep}_{A}.json',audit)
    # Independent weighted census first. If same-section total is zero, tiers A/B
    # are proved zero without positional enumeration.
    x=independent(rows);same=sum(independent([r for r in rows if r['runo']==k])['total']for k in sorted({r['runo']for r in rows}))
    c=census(rows);assert x['total']==c['total']and c['A']+c['B']==same
    es=contiguous_entries(rows)if same else[]
    old=set()
    for a in read(OLD/'MENU1004.json')['arms']:
     if a['A']==A:
      m=read(OG/f'menu_{a["arm"]}.json');old.update(tuple(e['prefixes'])for es in m.values()for e in es)
    fresh=[e for e in es if tuple(e['prefixes'])not in old]
    for i,e in enumerate(fresh,1):e.update(id=f'WS_{s["id"]}_{rep}_A{A}:{i}',source=s['id'],representation=rep,A=A,kind='real',rank=i)
    mp=G/f'contiguous_{s["id"]}_{rep}_{A}.json';write(mp,fresh)
    item=dict(cell=f'{s["id"]}_{rep}_A{A}',source=s['id'],representation=rep,A=A,windows=len(rows),passages=len(audit),counts=c,independent_total=x['total'],independent_same_section=same,distinct_contiguous=len(es),overlap_removed=len(es)-len(fresh),new_contiguous=len(fresh),entries_path=str(mp.relative_to(ROOT)),entries_sha256=sha(mp),windows_sha256=sha(wp),seconds=time.monotonic()-t)
    stats.append(item);write(R/'WORDSTART_COUNTS1009.json',dict(cells=stats,complete=len(stats)==8,pilot=pilot,start_rule='Every maximal a-z/äöå word start in NFC lowercase raw passage, before representation deletion; normalized duplicate offsets removed',tier_definition='A:one1002passage, ascendingpositions;B:onepassage,otherorder;C:multiplepassages; tiers concern positions, not whole1027charactertext continuity',budget_seconds=2400));print(canon(item),flush=True)
  if pilot is None:
   pilot=dict(source=s['id'],cells=4,seconds=time.monotonic()-source_start,projected_total_seconds=2*(time.monotonic()-source_start),full_count_fits_40minutes=2*(time.monotonic()-source_start)<2400);write(R/'WORDSTART_PILOT1009.json',pilot)
   assert pilot['full_count_fits_40minutes'],'40minute count limit: checkpoint retained'
  assert time.monotonic()-started<2400,'40minute count limit'
 clock('stage2_count_checkpoint',cells=len(stats),tierA=sum(c['counts']['A']for c in stats),tierB=sum(c['counts']['B']for c in stats))
if __name__=='__main__':main()
