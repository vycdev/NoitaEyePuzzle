"""Fresh K1/A29 gate under the owner's rule, without969's extra guard."""
from alph971_ops import *
from alph971_gate_source import packet,provenance
from alph971_nulls import null904
from alph971_nullcheck import certcheck
from alph971_freshness import body,overlaps
import urllib.request
OLD=ROOT/'results/alphabet2_969_20261103'
def sourcebooks():
 sf=read(OLD/'SOURCE_FREEZE.json');own=read(OLD/'SOURCES.json');m66=read(ROOT/'results/marathon66_20261103/SOURCES.json')
 excluded=set(sf['excluded_book_ids'])|set(flatten(list(own['chosen'].values())))|set(m66.get('excluded',[]))|{r['book']for r in m66['books']}
 candidates=list(range(79312,79279,-1));write(R/'K1A29_SOURCE_FREEZE.json',dict(before_selection=True,candidates=candidates,selection='First four Finnish books with >10000 A29 characters, not excluded; source metadata/overlap only before key/plant generation.',excluded=sorted(excluded)))
 rows=[];rejected=[]
 for bid in candidates:
  if bid in excluded:continue
  url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt';p=G/'books'/f'pg{bid}.txt'
  try:
   if not p.exists():p.write_bytes(urllib.request.urlopen(url,timeout=30).read())
   raw=p.read_text(encoding='utf-8-sig');lang=re.search(r'^Language:\s*(.*)',raw,re.M);title=re.search(r'^Title:\s*(.*)',raw,re.M)
   if not lang or 'Finnish'not in lang[1]:rejected.append(dict(book=bid,reason='language',language=lang[1]if lang else None));continue
   text=strip(body(raw),'A29')
   if len(text)<10000:rejected.append(dict(book=bid,reason='short'));continue
   checks=[]
   for old in own['books']:
    if 'normalized'not in old:continue
    other=strip(body((OLD/'generated/books'/f'pg{old["book"]}.txt').read_text(encoding='utf-8-sig')),'A29');hit=overlaps(text,other);checks.append(dict(book=old['book'],overlap=hit))
   for old in m66['books']:
    other=strip(body((G/'books'/f'm66_pg{old["book"]}.txt').read_text(encoding='utf-8-sig')),'A29');checks.append(dict(book=old['book'],overlap=overlaps(text,other)))
   for old in rows:
    checks.append(dict(book=old['book'],overlap=overlaps(text,(G/'books'/f'A29_{old["book"]}.txt').read_text())))
   if any(c['overlap']for c in checks):rejected.append(dict(book=bid,reason='window_overlap',checks=checks));continue
   out=G/'books'/f'A29_{bid}.txt';out.write_text(text);rows.append(dict(book=bid,url=url,title=title[1]if title else None,raw_sha256=sha(p),normalized_sha256=sha(out),characters=len(text),overlap_checks=checks))
   clock('gate_book_checkpoint',book=bid,selected=len(rows))
   if len(rows)==4:break
  except (OSError,ValueError)as e:rejected.append(dict(book=bid,reason=repr(e)))
 write(R/'K1A29_SOURCES.json',dict(books=rows,rejected=rejected,excluded_sha256=digest(sorted(excluded))))
 assert len(rows)==4,'Fresh public Finnish source acquisition exhausted candidate list'
 return[r['book']for r in rows]
def main():
 clock('stage3_before');pushed(R/'EYE_FREEZE971.json');pushed(R/'EYE_RUN971.md');books=sourcebooks();m='K1';alpha='A29';A=29
 fr=dict(cell='K1_A29',before_generation=True,books=books,source_seed=971310000,key_seed=971320000,null_seed=971330000,case_rule='base+i, i0..3',alphabet_order=ALPH[alpha],model='Unchanged969 K1 cumulative keyword deck, full(u,v,q) legal domain.',source='969 frozen six-history-letter source construction with all18 copy and context checks; new public books.',solver='Same frozen120s complete legal census, first numeric legal key. No score, crib, book or source coordinates in input.',pilot='969 PILOT_RECOVERS, sealed result pinned; no new pilot or regrade.',owner_rule='>=3/4 plants >=98% of1027 characters, every residual under legal selected key re-encrypts all nine bodies exactly, matched nulls no readable text. Unique plaintext classes require exact. No all-alternative tightness guard.',nulls='Four matched904/759 nulls with all18 synthetic37-character copies protected, no rerolls; every null exhaustive and zero legal keys is a sufficient no-readable-text condition.',budget=dict(seconds_per_call=120,ring_candidate_capacity=10000,workers=1),files=runtime_files(),sources_sha256=sha(R/'K1A29_SOURCES.json'),sealing='All eight input-only solves durably sealed before any answer file is opened for grading. Same-executor procedural separation, not an OS-enforced enclave.')
 write(R/'K1A29_GATE_FREEZE.json',fr);inputs=[];certs=[]
 for i,bid in enumerate(books):
  name=f'K1A29_{i}';src=packet(alpha,bid,971310000+i);key=ring.drawkey(m,A,971320000+i);provenance(src);ct=ring.encode(m,A,key,src['plaintext']);assert physical(m,A,key,src['plaintext'])==ct;validate_framing(ct);assert all(x!=y for row in ct for x,y in zip(row,row[1:]))
  for pairs in[src['pairs'],src['contexts']]:
   assert len(pairs)==18
   for b,s,c,t,n in pairs:assert pattern(ct[b][s:s+n])==pattern(ct[c][t:t+n])
  write(G/'answers'/f'{name}.json',dict(source=src,key=key));write(G/'inputs'/f'{name}.json',dict(model=m,alphabet=alpha,ciphertext=ct));inputs.append(name)
  null,cert=null904(ct,971330000+i,src['contexts']);assert null is not None;certcheck(ct,null,cert,src['contexts']);certs.append(dict(name=name,certificate=cert));write(G/'inputs'/f'{name}_NULL.json',dict(model=m,alphabet=alpha,ciphertext=null));inputs.append(name+'_NULL')
 write(R/'K1A29_NULL_CERTIFICATES.json',dict(rows=certs,before_search=True));seals=[]
 for name in inputs:
  p=G/'outputs'/f'{name}.json';assert not p.exists(),('NO_RERUN',name);out=solve(read(G/'inputs'/f'{name}.json'));write(p,out);seals.append(dict(path=str(p.relative_to(ROOT)),sha256=sha(p)))
 write(R/'K1A29_OUTPUT_SEAL.json',dict(rows=seals,before_answer_reveal=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()));rows=[];audits=[]
 for i,bid in enumerate(books):
  name=f'K1A29_{i}';inp=read(G/'inputs'/f'{name}.json');out=read(G/'outputs'/f'{name}.json');nullinp=read(G/'inputs'/f'{name}_NULL.json');no=read(G/'outputs'/f'{name}_NULL.json');ans=read(G/'answers'/f'{name}.json');true=ans['source']['plaintext'];selected=min(out['hits'],key=keyorder)if out['hits']else None;classes=len({digest(h['plaintext'])for h in out['hits']});correct=sum(x==y for x,y in zip(flatten(true),flatten(selected['plaintext'])))if selected else 0;certified=bool(selected and physical(m,A,selected['key'],selected['plaintext'])==inp['ciphertext']==physical(m,A,ans['key'],true));qualifies=bool(selected and out['status']=='EXHAUSTIVE'and correct>=.98*1027 and certified and(classes!=1 or correct==1027));audits.extend([dict(name=name,**compare(inp,out)),dict(name=name+'_NULL',**compare(nullinp,no))]);rows.append(dict(case=i,book=bid,correct=correct,characters=1027,fraction=correct/1027,qualifies=qualifies,selected_key=selected['key']if selected else None,planted_key=ans['key'],legal=len(out['hits']),plaintext_classes=classes,certified=certified,residuals=[[b,j,x,y]for b,(a,z)in enumerate(zip(true,selected['plaintext']))for j,(x,y)in enumerate(zip(a,z))if x!=y]if selected else None,null_legal=len(no['hits']),null_exhaustive=no['status']=='EXHAUSTIVE',copies_pass=18,context_copies_pass=18))
 success=sum(r['qualifies']for r in rows)>=3 and all(r['null_legal']==0 and r['null_exhaustive']for r in rows);result=dict(label='GATE_PASSES'if success else'GATE_FAILS',rows=rows,qualified=sum(r['qualifies']for r in rows),independent_audits=audits,seal_sha256=sha(R/'K1A29_OUTPUT_SEAL.json'),old969_outputs_regraded=False)
 write(R/'K1A29_GATE.json',result)
 if success:
  ef=read(R/'EYE_FREEZE971.json');ef['cells'].append(dict(ef['conditional_last_cell'],planned_index=29,condition='Satisfied fresh owner-rule gate; this amended freeze must be pushed before access.',gate_sha256=sha(R/'K1A29_GATE.json')));ef['owner_gate_sha256']=sha(R/'K1A29_GATE.json');ef['amended_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();write(R/'EYE_FREEZE971.json',ef);(R/'EYE_RUN971.md').write_text('# Step971 frozen one-shot Eye calls\n\n'+json.dumps(ef,indent=2,ensure_ascii=False)+'\n')
 clock('stage3_checkpoint',label=result['label'],qualified=result['qualified'],correct=[r['correct']for r in rows])
if __name__=='__main__':stage('K1A29_gate',main)
