"""Public prose parents and exact inherited strict puzzle nulls."""
from tt1111_check import *
import ctypes, urllib.request, unicodedata
import numpy as np
target_lcp=fork
defs(ROOT/'scripts/rt1065_screen.py',{'independent_detect','frozen_detect','closure','merged','getmaps','commutation'},globals())
defs(ROOT/'scripts/m87_1091_source.py',{'structural','measures','facts','build_detectors'},globals())
transport_facts=facts
defs(ROOT/'scripts/m81_1054_model.py',{'facts'},globals())
invariant_facts=facts
COPIES=[(i,54+3*i,j,54+3*j,34)for i,j in itertools.combinations(range(3),2)]+[(i,50+2*(i-3),j,50+2*(j-3),34)for i,j in itertools.combinations(range(3,9),2)]
defs(ROOT/'scripts/m86_1084_nulls.py',{'make_null'},globals())
defs(ROOT/'scripts/ct1085_sources.py',{'fetch'},globals())
defs(ROOT/'scripts/rt1065_controls.py',{'opening','plaintext'},globals())

def fresh_books(count=8):
    res=read(R/'RESERVATIONS1111.json');inv=read(G/'freshness_1111_sources_inventory.json');old=set(inv['hashes']);books=[];rejected=[]
    for bid in res['reserved_ids']:
        assert bid not in inv['ids']
        try:
            b=fetch(bid)
            assert not {b['raw']['sha256'],b['normalized']['sha256'],b['collapsed_sha256'],b['normalized_newline_sha256']}&old,'Prior source hash collision'
            old.update([b['raw']['sha256'],b['normalized']['sha256'],b['collapsed_sha256'],b['normalized_newline_sha256']]);books.append(b)
            print('BOOK',bid,b['title'].replace('\n',' '),flush=True)
        except Exception as e:
            rejected.append(dict(book=bid,error=repr(e)));print('BOOK_SKIP',bid,str(e),flush=True)
        write(R/'POWER_SOURCE1111.json',dict(books=books,used_ids=[b['book']for b in books],rejected=rejected,before_any_plant=True,freshness=pin(R/'FRESHNESS1111.json')))
        if len(books)==count:break
    assert len(books)==count,'Frozen public prose candidate pool exhausted'
    res['used_ids']=[b['book']for b in books];write(R/'RESERVATIONS1111.json',res)
    return books

def source_parent(m,seed,corpus):
    """Natural bridges match total ticks and the literal exposed mask."""
    for draw in range(1000):
        ss=seed+10000*draw;pt,prov=plaintext(ss,corpus);rng=random.Random(ss+5000);joins=[]
        pt[1][28:32]=pt[0][28:32];pt[1][36:49]=pt[0][36:49]
        for start in [24,32]:
            ref=pt[0][start:start+4]
            for attempt in range(100000):
                off=rng.randrange(len(corpus)-4);part=[ABC.index(c)for c in corpus[off:off+4]]
                if sum(a in m['R']for a in ref)!=sum(a in m['R']for a in part):continue
                if start==24 and part[0]in [ref[0],pt[2][24]]:continue
                pt[1][start:start+4]=part
                pair=encode(m,[pt[0][:start+4],pt[1][:start+4]],list(range(83)))
                if [a==b for a,b in zip(pair[0],pair[1])]!=MASK[:start+4]:continue
                joins.append(dict(start=start,offset=off,attempts=attempt+1,ticks=sum(a in m['R']for a in part)));break
            else:raise RuntimeError('Frozen100000rank-class synchronized bridge cap')
        assert all(lcp(pt[i],pt[j])==f for i,j,f in TREE)
        sig=list(range(83));random.Random(seed+3000).shuffle(sig);ct=encode(m,pt,sig)
        assert [a==b for a,b in zip(ct[0][:49],ct[1][:49])]==MASK
        assert all(lcp(ct[i],ct[j])==f for i,j,f in TREE)
        # The sole source rejection is the actual chart-switch double premise;
        # no score, checker verdict, detector output, or null is consulted.
        doubles=[(b,t)for b,row in enumerate(ct)for t in range(len(row)-1)if row[t]==row[t+1]]
        if doubles:continue
        literal,tr=physical(m,pt,sig);assert literal==ct
        return dict(ciphertext=ct),dict(member=m,plaintext=pt,naming=sig,ticks=tr,seed=seed,draw=draw,source_windows=prov,bridges=joins,condition='Natural4character bridge windows, equal total rank-class ticks and literal pre49MASK; first source draw without actual chart-switch doubles, max1000')
    raise RuntimeError('Frozen1000source-draw no-double conditioning cap')

def screen_words():
    clock('stage1_W_screen_before');xp=read(ROOT/'generated/lt1105/exposed_sources.json');ms=read(G/'word_catalogue.json');rows=[];kept=[];counts=collections.Counter(initial=len(ms))
    for i,m in enumerate(ms):
        cts=[encode(m,x['text'],x['naming'])for x in xp];inv=[invariant_facts(ct,0)for ct in cts];row=dict(member=m['name'],invariants=inv)
        if not all(z['pass']for z in inv):row['status']='1054_REJECT'
        else:
            counts['after1054']+=1;fd=fact_domain(m,[(4,30),(2,31)]);f2=fact_domain(m,[(4,66),(4,126)]);row.update(F_sites=fd,F2_sites=f2)
            if not fd or not f2:row['status']='F_F2_REJECT'
            else:
                counts['after_F_F2']+=1;mm=[measures(ct,COPIES)[0]for ct in cts];row['transport']=mm
                ok=all(all(v for k,v in transport_facts(z).items()if k in ['copies','non_identity','detected','merged','closures','noncommuting'])for z in mm)
                if ok:row['status']='RETAINED';kept.append(m);counts['after1085']+=1
                else:row['status']='1085_REJECT'
        counts[row['status']]+=1;rows.append(row)
        if i%100==0:print('W_SCREEN',i,dict(counts),flush=True)
    write(G/'word_screen.json',rows);write(G/'word_members.json',kept)
    write(R/'W_SCREEN1111.json',dict(counts=dict(counts),retained=pin(G/'word_members.json'),details=pin(G/'word_screen.json'),source=pin(ROOT/'generated/lt1105/exposed_sources.json'),exposed_only=True,gate_credit=0,scope='Same two exposed1094sources and exact1054/F/F2/1085checks as1105; finite source-prior admission, not universal cipher exclusion'))
    clock('stage1_W_screen_complete',**dict(counts));return kept
