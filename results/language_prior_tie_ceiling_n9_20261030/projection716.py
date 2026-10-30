"""Report-only LOO real-text transplant. Never generates a cipher packet."""
from common import *
import sys,re,unicodedata,random,math,collections
import numpy as np

def normalized(raw,lang):
    text=unicodedata.normalize('NFC',raw.decode('utf-8-sig')).upper()
    start=re.search(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG[^\n]*\n',text)
    if start:text=text[start.end():]
    end=re.search(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG',text)
    if end:text=text[:end.start()]
    if lang=='en':text=''.join(c for c in unicodedata.normalize('NFKD',text) if not unicodedata.combining(c))
    alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZ'+('ÄÖÅ' if lang=='fi' else '')+' '
    text=re.sub('[^'+alphabet[:-1]+']+',' ',text).strip();code={c:i for i,c in enumerate(alphabet)}
    return alphabet,np.fromiter((code[c] for c in text),dtype=np.uint8)

def balanced(counts,A):
    if A==len(counts):return list(range(A))
    masses=[0]*A;mapping=[0]*len(counts)
    for letter in sorted(range(len(counts)),key=lambda x:(-int(counts[x]),x)):
        b=min(range(A),key=lambda x:(masses[x],x));mapping[letter]=b;masses[b]+=int(counts[letter])
    return mapping

def prepare():
    clock('stage5_before_projection_prepare');design=json.loads((FAST/'SOURCE_DESIGN.json').read_text());books=[]
    for b in design['books']:
        path=REPO/b['path'];assert path.exists(),'Missing pinned public book: '+str(path)
        assert digest(path)==b['sha256'];alphabet,tokens=normalized(path.read_bytes(),b['language']);target=ROOT/f'generated/projection/book{b["book"]}.npy';target.parent.mkdir(exist_ok=True);np.save(target,tokens)
        books.append(dict(b,alphabet=alphabet,normalized_length=len(tokens),normalized_sha256=digest(target),cache=str(target.relative_to(ROOT))))
    maps=[]
    for book in books:
        other=[b for b in books if b['language']==book['language'] and b['book']!=book['book']];assert other
        counts=np.zeros(len(book['alphabet']),dtype=np.int64)
        for b in other:
            seq=np.load(ROOT/b['cache']);counts+=np.bincount(seq[:int(.6*len(seq))],minlength=len(counts))
        seq=np.load(ROOT/book['cache']);begin=int(.8*len(seq));rng=random.Random(716400000+book['book']);starts=sorted(rng.sample(range(begin,len(seq)-125+1),512))
        for A in (3,6,12,len(book['alphabet'])):
            mapping=balanced(counts,A);merged=np.bincount(mapping,weights=counts,minlength=A)
            maps.append(dict(book=book['book'],language=book['language'],A=A,alphabet=book['alphabet'],mapping=mapping,training_books=[b['book'] for b in other],training_counts=counts.tolist(),merged_counts=merged.astype(np.int64).tolist(),window_starts=starts))
    save('PROJECTION_FREEZE.json',dict(status='FROZEN_BEFORE_SCORING',books=books,models=maps,k=3,alpha='1/2',patterns_sha256=digest(ROOT/'RIVAL_ROWS.json'),protocol_sha256=digest(ROOT/'PROTOCOL.json'),differences='Fixed actual toy positions and counts. Cyclic replacement in merged alphabet, independent of heldout scores; first d changed sites in per-pattern hash order. Full d=9 retains the complete saved geometry.',weighting='Each whole saved tie weight1, divided evenly among its rivals; windows and held-out books weighted equally. Book folds and transplants reuse text, so no independent-binomial CI is claimed.',checkpoint=clock('projection_maps_frozen_before_scoring')))
    print('Projection maps frozen:',len(maps),'models;',len(books),'pinned books',flush=True)

def train(seqs,A):
    counts=[np.zeros(A**n,dtype=np.int64) for n in range(1,4)]
    for seq in seqs:
        x=np.asarray(seq,dtype=np.int64)
        for n in range(1,4):
            codes=np.zeros(len(x)-n+1,dtype=np.int64)
            for j in range(n):codes=A*codes+x[j:j+len(codes)]
            counts[n-1]+=np.bincount(codes,minlength=A**n)
    tables=[]
    for c in counts:
        cc=c.reshape(-1,A);tables.append(np.log2((cc+.5)/(cc.sum(axis=1,keepdims=True)+A*.5)).ravel())
    return tables

def scores(windows,tables,A):
    total=np.zeros(len(windows));offset=0
    for length in [13,13,13,13,21,13,13,13,13]:
        body=windows[:,offset:offset+length];context=np.zeros(len(windows),dtype=np.int64)
        for t in range(length):
            n=min(t+1,3);code=context*A+body[:,t];total+=tables[n-1][code];context=code%(A**min(t+1,2))
        offset+=length
    assert offset==125;return total

def pattern_plan(row,A):
    key=f'716400000:{row["stem"]}:{row["rival_index"]}'
    pairs={tuple(p) for p in row['transition_types']};shifts={p:1+int.from_bytes(hashlib.sha256((key+f':{A}:{p}').encode()).digest()[:8],'little')%(A-1) for p in pairs}
    zipped=list(zip(row['flat_positions'],map(tuple,row['transition_types'])))
    return sorted(zipped,key=lambda x:hashlib.sha256((key+':position:'+str(x[0])).encode()).digest()),shifts

def run():
    clock('stage5_before_projection_scoring');fr=read('PROJECTION_FREEZE.json');assert digest(ROOT/'RIVAL_ROWS.json')==fr['patterns_sha256'];books={b['book']:b for b in fr['books']};rivals=read('RIVAL_ROWS.json')['rows'];tie_counts=collections.Counter(r['stem'] for r in rivals);out=[]
    for fold in fr['models']:
        bid=fold['book'];lang=fold['language'];A=fold['A'];mapping=np.array(fold['mapping'],dtype=np.uint8);book=books[bid]
        training=[]
        for ob in fold['training_books']:
            x=np.load(ROOT/books[ob]['cache']);training.append(mapping[x[:int(.6*len(x))]])
        tables=train(training,A);x=mapping[np.load(ROOT/book['cache'])];starts=np.array(fold['window_starts']);windows=np.stack([x[s:s+125] for s in starts]).astype(np.int64);truth=scores(windows,tables,A)
        accum={n:{d:dict(wins=0.,strict=0.,equal=0.,margin=0.,count=0.) for d in range(1,10)} for n in (7,9)}
        for row in rivals:
            order,shifts=pattern_plan(row,A);altered=windows.copy();weight=1/tie_counts[row['stem']]
            assert len(order)==9
            for d,(at,pair) in enumerate(order,1):
                altered[:,at]=(altered[:,at]+shifts[pair])%A;assert np.all(altered[:,at]!=windows[:,at])
                delta=truth-scores(altered,tables,A);equal=np.abs(delta)<=1e-12;strict=(delta>1e-12);v=accum[row['n']][d]
                v['wins']+=weight*float(np.sum(strict)+.5*np.sum(equal));v['strict']+=weight*int(np.sum(strict));v['equal']+=weight*int(np.sum(equal));v['margin']+=weight*float(delta.sum());v['count']+=weight*len(delta)
        for n,curve in accum.items():
            for d,v in curve.items():
                out.append(dict(book=bid,language=lang,A=A,N=n,differing_characters=d,win_rate=v['wins']/v['count'],strict_win_rate=v['strict']/v['count'],tie_rate=v['equal']/v['count'],mean_margin_bits=v['margin']/v['count'],margin_per_character=v['margin']/v['count']/d,weighted_pairs=v['count'],windows=512))
        save('PROJECTION_PROGRESS.json',dict(rows=out));print('projection',bid,lang,A,'9char',[(n,accum[n][9]['wins']/accum[n][9]['count']) for n in (7,9)],flush=True)
    save('PROJECTION_ROWS.json',dict(status='PASS',rows=out))
    pooled=[]
    for lang in ('en','fi'):
        for A in (3,6,12,27 if lang=='en' else 30):
            for d in range(1,10):
                for cohort in ('pooled','N7','N9'):
                    rs=[r for r in out if r['language']==lang and r['A']==A and r['differing_characters']==d and (cohort=='pooled' or r['N']==int(cohort[1:]))]
                    # Equal book weights, then whole-tie weights within each.
                    den=sum(r['weighted_pairs'] for r in rs);wr=sum(r['win_rate']*r['weighted_pairs'] for r in rs)/den;mr=sum(r['mean_margin_bits']*r['weighted_pairs'] for r in rs)/den
                    pooled.append(dict(language=lang,A=A,d=d,cohort=cohort,win_rate=wr,mean_margin_bits=mr,margin_per_character=mr/d))
    threshold={}
    for lang,A in [('en',27),('fi',30)]:
        curve=[r for r in pooled if r['language']==lang and r['A']==A and r['cohort']=='pooled'];eligible=[r['d'] for r in curve if r['win_rate']>=.98]
        bybook={str(bid):next((d for d in range(1,10) if sum(r['win_rate']*r['weighted_pairs'] for r in out if r['book']==bid and r['A']==A and r['differing_characters']==d)/sum(r['weighted_pairs'] for r in out if r['book']==bid and r['A']==A and r['differing_characters']==d)>=.98),None) for bid,b in books.items() if b['language']==lang}
        threshold[lang]=dict(A=A,minimum_d_at_98=min(eligible) if eligible else None,status='OBSERVED_TRANSPLANT_THRESHOLD' if eligible else 'NOT_REACHED_WITHIN_1_TO_9',by_book=bybook,full_curve=curve)
    save('PROJECTION.json',dict(status='PASS',pooled=pooled,threshold=threshold,report_only=True,no_verdict_dependency=True,warning='These are point-corruption patterns transplanted from a three-class toy, not rivals of a wide-alphabet machine. The real text windows have nine different starting letters; the toy rivals change nine copies of one shared root token. Balanced3 merges also differ from the POS vowel/consonant/space map. Heldout model favors prose over artificial cyclic edits; no recovery/rung/eye claim follows.',checkpoint=clock('stage5_complete_checkpoint')))
    print('threshold',threshold,flush=True)
if __name__=='__main__':{'prepare':prepare,'score':run}[sys.argv[1]]()
