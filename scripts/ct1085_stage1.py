from ct1085_measure import *
from ct1085_sources import sources

def freeze():
 clock('stage1_before')
 write(R/'TRANSPORT_FREEZE1085.json',dict(before_plants=True,books='First four disjoint fresh English prose books from reserved slot0, no recovery/detector based source redraw.',seeds=[1085010000+i for i in range(4)],models=['CYL7','MATRIX9','CARILLON','RETE','TOPDECK'],source='Pinned1079/1065 joined verbatim prose with36opening forks and18 source copies. Each emit-state arm additionally uses1079two5character mask bridges. Deck positive control uses the same base source without bridge conditioning.',power='Run TOPDECK positive plus one histogram/fork/no-double4character-block null per book FIRST. Each positive must cover>=12/18 imposed copies by>=24 aligned positions in a detector hit; each null must have<=1 detected passage. If not, TRANSPORT_WEAK, no emit-state measurements and theory-only design.',detector=pin(ROOT/'scripts/m61_core751.cpp'),independent=pin(ROOT/'scripts/rt1065_native.cpp'),positive='TC-style fixed bank3a, emit before right-composing C or (1 4)C according to rank parity. Arbitrary initial deck, no fitted key. Exact copies transport with zero flush; C and transposition generateS83. Existing primitive used as a positive control only.',null_caveat='Power null disrupts copies. The1084strict recovery null locks them and cannot be a <=1-hit detector negative. Recovery still uses1084strict nulls.'))
 checkpoint('freeze copy transport diagnosis and detector power rule')

def main():
 freeze();build_detectors();books=sources('BRAID','diagnosis');power=[];saved=[]
 for k,b in enumerate(books):
  seed=1085010000+k;corpus=(ROOT/b['normalized']['path']).read_text();(pt,prov),copies=base_source(seed,corpus);sig=list(range(83));random.Random(seed+3000).shuffle(sig);ct=encode('TOPDECK',0,pt,sig);null,nr=loose_block_null(ct,seed+1000);ms,h=measures(ct,copies);nm,nh=measures(null);p=G/f'diagnosis/power{k}.json';write(p,dict(seed=seed,book=b['book'],plaintext=pt,provenance=prov,naming=sig,ciphertext=ct,null=null,null_receipt=nr,copies=copies,hits=h,null_hits=nh));saved.append((seed,corpus,copies));power.append(dict(book=b['book'],seed=seed,positive=ms,null=nm,artifact=pin(p)))
 ok=all(r['positive']['copies_found']>=12 and r['null']['detected']<=1 for r in power);write(R/'TRANSPORT_POWER1085.json',dict(pass_=ok,status='POWERED'if ok else'TRANSPORT_WEAK',rows=power))
 rows=[]
 if ok:
  for m in ['CYL7','MATRIX9','CARILLON','RETE']:
   for k,(seed,corpus,copies)in enumerate(saved):
    sd=seed+10000;q=random.Random(sd).randrange(83);pt,prov=source_join_old(m,q,sd,corpus);ct=old_encode(m,q,pt);ms,h=measures(ct,copies);p=G/f'diagnosis/{m}{k}.json';write(p,dict(model=m,seed=sd,q=q,plaintext=pt,provenance=prov,ciphertext=ct,copies=copies,hits=h));rows.append(dict(model=m,seed=sd,metrics=ms,artifact=pin(p)))
 write(R/'TRANSPORT1085.json',dict(status='POWERED_DIAGNOSIS'if ok else'TRANSPORT_WEAK',power=pin(R/'TRANSPORT_POWER1085.json'),rows=rows,screen_only=True,eye_exclusion=False,theorem='See TRANSPORT_THEORY1085.md; no detected window is assumed a source copy.'))
 clock('stage1_complete',powered=ok,cases=len(rows));checkpoint('measure native source-copy transport with powered positive and block nulls')
if __name__=='__main__':main()
