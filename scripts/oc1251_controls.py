"""Known-key synthetic prose controls and bounded edit localisation pilot."""
from oc1251_closure import *

CORPORA={}
def corpus(lang):
    if lang not in CORPORA:
        path=ROOT/f'results/near_class_replication_20261025/generated/sources/pg{1400 if lang=="en" else 11940}.txt'
        s=path.read_text(encoding='utf-8-sig');a=s.find('*** START OF');b=s.find('*** END OF')
        if a>=0:s=s[s.find('\n',a)+1:b if b>a else None]
        s=unicodedata.normalize('NFKD',s.lower());s=''.join(c for c in s if not unicodedata.combining(c))
        s=re.sub('[^a-z]+',' ',s);CORPORA[lang]=[26 if c==' 'else ord(c)-97 for c in s]
    return CORPORA[lang]
def source(ws,base,lang,seed):
    rng=random.Random(seed);c=corpus(lang);raw=[];offsets=[]
    for n in L:
        t=rng.randrange(len(c)-n);raw.extend(c[t:t+n]);offsets.append(t)
    d=source_partition(ws,base);z=[raw[d.find(i)]for i in range(sum(L))]
    return [z[o:o+n]for o,n in zip(OFF,L)],offsets
def key(seed,kind='C0'):
    rng=random.Random(seed);deck=rng.sample(range(N),N);us=[]
    for a in range(27):
        if kind=='C0':u=rng.sample(range(N),N)
        elif kind=='TC2':
            t=list(range(N));sites=rng.sample([x for x in range(N)if x!=3*a],4)
            for x,y in zip(sites[::2],sites[1::2]):t[x],t[y]=t[y],t[x]
            u=[(x+1)%N for x in t]
        else:raise ValueError(kind)
        us.append(u)
    return deck,us
def encode(z,deck,us):
    out=[]
    for row in z:
        d=deck[:];c=[]
        for a in row:c.append(d[3*a]);d=[d[x]for x in us[a]]
        out.append(c)
    return out
def physical(z,deck,us):
    iv=[]
    for u in us:
        v=[0]*N
        for i,x in enumerate(u):v[x]=i
        iv.append(v)
    out=[]
    for row in z:
        loc=[deck.index(g)for g in range(N)];c=[]
        for a in row:c.append(loc.index(3*a));loc=[iv[a][p]for p in loc]
        out.append(c)
    return out
def eligible(ws):
    cover=collections.Counter()
    for w in ws:
        for k in range(w['n']):cover[w['i'],w['s']+k]+=1;cover[w['j'],w['t']+k]+=1
    return dict(inside=sorted(c for c,n in cover.items()if n>=2),outside=sorted(c for c,n in cover.items()if n==1))
def mutate(z,cells,seed):
    rng=random.Random(seed);z=[r[:]for r in z]
    for b,t in cells:
        v=rng.randrange(26);v+=v>=z[b][t];z[b][t]=v
    return z
def location(ct,ws,base,candidates):
    # Exhaustive necessary locations under the declared one-physical-cell edit
    # model: cut every asserted equality incident on that cell, rebuild runs.
    from oc1251_native import Native
    native=Native(ct,base)
    return [c for c in candidates if native(ws,holes=[c])]
def stage1():
    clock('stage1_before');ws,selections=windows();bb=bases();rows=[]
    for tag in ('S3','D','U'):
        chosen=[w for w in ws if w['id']in selections[tag]];base=bb[tag]
        cells=sorted(set(eligible(chosen)['inside']+eligible(chosen)['outside']))
        for i in range(20):
            lang='en'if i%2==0 else'fi';kind='TC2'if i%4<2 else'C0';seed=1251000000+10000*['S3','D','U'].index(tag)+i
            z,offsets=source(chosen,base,lang,seed);deck,us=key(seed+100000,kind);ct=encode(z,deck,us)
            assert ct==physical(z,deck,us)
            assert closure(ct,chosen,base)['survives'],'FALSE_CONTRADICTION'
            cell=random.Random(seed+200000).choice(cells);mut=mutate(z,[cell],seed+300000);mct=encode(mut,deck,us)
            assert closure(mct,chosen,base,holes=[cell])['survives'],'TRUE_EDIT_LOCATION_REJECTED'
            detected=not closure(mct,chosen,base)['survives']
            rows.append(dict(selection=tag,index=i,language=lang,key_kind=kind,seed=seed,source_offsets=offsets,
                literal_survives=True,physical_replay=True,edit=list(cell),edit_detected=detected,
                undetectable_certificate=None if detected else 'Full asserted-copy chart equality closure extends injectively despite this known physical edit; necessary test has no witness. Not a claim of an alternative complete key.'))
    dump('CORRECTNESS',dict(rows=rows,positive_packets=60,physical_characters=60*1027,false_contradictions=0,edited_packets=60,
        edits_detected=sum(r['edit_detected']for r in rows),scope='Openly reused English/Finnish prose projected to exact source equalities; general K0 right actions. The TC2 diagnostic label means common+1 rotation plus two disjoint swaps fixing the reader, not the full canonical TC prior (T0=id and all-pair no-doubles are not imposed). The copy law needs neither restriction. No natural-copy frequency or held-out recovery claim.'))
    clock('stage1_complete',positive_packets=60,false_contradictions=0)

def stage2():
    from oc1251_native import Native
    clock('stage2_before');ws,selections=windows();bb=bases();rows=[]
    # 10 per language per kind and selection, paired source/key draws.
    for tag in ('S3','U'):
        chosen=[w for w in ws if w['id']in selections[tag]];base=bb[tag];opts=eligible(chosen)
        allcells=sorted(set(opts['inside']+opts['outside']))
        for i in range(20):
            lang='en'if i%2==0 else'fi';seed=1251200000+10000*(tag=='U')+i
            z,offsets=source(chosen,base,lang,seed);deck,us=key(seed+100000,'C0');ct=encode(z,deck,us)
            assert Native(ct,base)(chosen)
            rows.append(dict(selection=tag,index=i,lang=lang,kind='literal',detected=False,edits=[]))
            for count,region in itertools.product((1,2),('inside','outside')):
                rr=random.Random(seed+200000+10*count+(region=='inside'));cells=rr.sample(opts[region],count)
                mut=mutate(z,cells,seed+300000+10*count);mct=encode(mut,deck,us)
                det=not Native(mct,base)(chosen);loc=[]
                if count==1 and det:
                    loc=location(mct,chosen,base,allcells);assert tuple(cells[0])in loc
                rows.append(dict(selection=tag,index=i,lang=lang,kind=f'{count}_{region}',detected=det,edits=cells,
                     one_cell_feasible_locations=loc,location_count=len(loc),
                     location_intervals=[dict(body=b,start=min(t for c,t in loc if c==b),end=1+max(t for c,t in loc if c==b))for b in sorted({c for c,t in loc})]))
            print('pilot',tag,i,'rows',len(rows),flush=True)
        clock('stage2_selection_checkpoint',selection=tag,rows=len(rows))
    write(G/'pilot_rows.json',rows)
    summary=[]
    for tag in ('S3','U'):
        for kind in ('literal','1_inside','1_outside','2_inside','2_outside'):
            sub=[r for r in rows if r['selection']==tag and r['kind']==kind]
            widths=[sum(v['end']-v['start']for v in r.get('location_intervals',[]))for r in sub if r['detected']and kind.startswith('1')]
            summary.append(dict(selection=tag,kind=kind,n=len(sub),detected=sum(r['detected']for r in sub),
                EN_detected=sum(r['detected']for r in sub if r['lang']=='en'),FI_detected=sum(r['detected']for r in sub if r['lang']=='fi'),
                feasible_envelope_widths=widths,powered_at_80pct=all(sum(r['detected']for r in sub if r['lang']==lang)>=8 for lang in ('en','fi'))))
    dump('PILOT',dict(summary=summary,rows_pin=pin(G/'pilot_rows.json',False),
        declared_power_rule='At least8/10 detected separately in EN and FI for each use; 20 pooled is descriptive when either language fails. Zero false positives required.',
        location_scope='All one-cell holes exhaustively tried for detected one-edit cases. Width sums per-body half-open envelopes; sparse feasible coordinates retained in bulk. Two-edit localisation is not inferred from one-edit tests.'))
    clock('stage2_complete',packets=len(rows))

def matched():
    clock('stage2_matched_before');ws,sel=windows();bb=bases()
    old=read(ROOT/'results/extraties_1246_20261110/CONTRAST1246.json');rows=[]
    lane=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2')
    for k,item in enumerate(old['rows'][0]['cases'][1:]):
        p=lane/item['input']['path'];assert pin(p,False)['sha256']==item['input']['sha256'];ct=read(p)['ct']
        rng=random.Random(1251400000+k);pi=rng.sample(range(N),N);renamed=[[pi[x]for x in row]for row in ct]
        result={}
        for tag in ('S3','D','U'):
            chosen=[w for w in ws if w['id']in sel[tag]];a=closure(ct,chosen,bb[tag],detail=True);b=closure(renamed,chosen,bb[tag],detail=True)
            counts=lambda c:dict(direct=len(c['direct_conflicts']),rows=len(c['row_conflicts']),survives=c['survives'])
            assert counts(a)==counts(b),'GLYPH_RELABEL_INVARIANCE'
            result[tag]=counts(a)
        rows.append(dict(packet=item['packet'],pin=pin(p,False),counts=result,global_relabelling_invariant=True))
    dump('MATCHED_CONTROLS',dict(rows=rows,n=16,
        scope='Eight1246 parents and eight1246 shuffles, exactly authenticated, read only in lane2. They preserve all U/S3 windows, one-cell borders, first49/mask, bridge prefixes, histograms and no doubles. Global random glyph relabellings preserve openings, geometry and contradiction counts. Relabelled copies are invariance checks, not additional independent nulls. Protected conflicts are inherited, so no Eye-versus-null discrimination may be claimed.'))
    clock('stage2_matched_complete',packets=16)

def chance():
    clock('stage4_chance_shuffle_before');ws,sel=windows();bb=bases();rows=[]
    for tag in ('S3','U'):
        chosen=[w for w in ws if w['id']in sel[tag]];base=bb[tag]
        for i in range(20):
            seed=1251800000+10000*(tag=='U')+i;lang='en'if i%2==0 else'fi'
            z,_=source(chosen,base,lang,seed);deck,us=key(seed+100000);ct=encode(z,deck,us)
            rng=random.Random(seed+200000);null=[]
            for row in ct:
                tail=row[49:];rng.shuffle(tail);null.append(row[:49]+tail)
            assert all(collections.Counter(a)==collections.Counter(b)and a[:49]==b[:49]for a,b in zip(ct,null))
            pi=rng.sample(range(N),N);renamed=[[pi[g]for g in row]for row in null]
            a=closure(null,chosen,base,detail=True,witness_limit=0)
            from oc1251_native import Native
            assert a['survives']==Native(renamed,base)(chosen)
            counts=dict(survives=a['survives'],direct=len(a['direct_conflicts']),rows=len(a['row_conflicts']))
            rows.append(dict(selection=tag,index=i,lang=lang,seed=seed,counts=counts))
    dump('CHANCE_SHUFFLES',dict(rows=rows,n=40,
        scope='Fresh suffix Fisher-Yates shuffles of known-key paired literal projected prose packets, then global glyph relabelling. Preserve body lengths, histograms, first49 and shared openings; use exactly the same declared window coordinates/lengths. Individual-window isomorphism is NOT preserved or selected, so this is a raw chance-contradiction baseline, not a finder-conditioned Eye p-value. Added as descriptive closeout calibration; no new significance rule.',
        window_preserving_comparator='MATCHED_CONTROLS.json separately supplies16 authenticated1246 parents/shuffles preserving every U window and its inherited contradictions.'))
    clock('stage4_chance_shuffle_complete',packets=40)

if __name__=='__main__':globals()[sys.argv[1]]()
