"""Frozen supplied-key Noita practice generator; no Eye decoding or key fit."""
from tk1310_common import *
import argparse

def corpora(source_file=ROOT/'results/eyegeom_1279_20261110/SOURCES.json'):
    out=collections.defaultdict(list)
    for b in read(source_file)['books']:
        path=ROOT/b['body']['path'];assert pin(path)==b['body']
        s=unicodedata.normalize('NFKD',path.read_text().lower())
        s=''.join(c for c in s if not unicodedata.combining(c));s=re.sub('[^a-z]+',' ',s).strip()
        assert len(s)>5000
        out[b['language'].lower()].append((b['id'],[26 if c==' ' else ord(c)-97 for c in s]))
    assert all(len(out[k])>=2 for k in ('en','fi'))
    return out

def tree_source(corpus,seed,model,q=.75):
    """1274 source tree, q=3/4; P refreshes every child's prose suffix."""
    assert model in ('P','T');rng=random.Random(seed);m=max(L);draws=[]
    def fresh():
        off=rng.randrange(len(corpus)-m);draws.append(off);return corpus[off:off+m]
    rows=[fresh()]*9
    for depth,children in NODES:
        parent=rows[children[0][0]][:];used=set()
        for ci,child in enumerate(children):
            if model=='P':row=parent[:depth]+fresh()[depth:]
            else:
                row=parent[:]
                if ci:
                    for t in range(depth,m):
                        if rng.randrange(8)<int(8*q):
                            a=rng.randrange(A-1);row[t]=a+(a>=row[t])
            if row[depth] in used:row[depth]=rng.choice([a for a in range(A) if a not in used])
            used.add(row[depth])
            for b in child:rows[b]=row
    text=[row[:n] for row,n in zip(rows,L)]
    assert all(lcp(text[i],text[j])==depth for i,j,depth in PAIRS)
    return text,draws

def source(corpus,seed,model,q=.75):
    text,draws=tree_source(corpus,seed,model,q);g=geometry();br=g['S3']
    # Project every full-copy class once, avoiding sequential-overwrite artifacts
    # in overlapping windows. Its lexicographically first cell is the source.
    edges=list(br['fixed_background'])
    for w in br['windows']:
        edges.extend([[[w['i'],w['s']+k],[w['j'],w['t']+k]] for k in range(w['n'])])
    full=partition(L,edges);projected=[row[:] for row in text]
    for group in full:
        b,t=group[0];value=text[b][t]
        for b,t in group:projected[b][t]=value
    rng=random.Random(seed+3*10**12);changes=[]
    for b,t in br['edit_cells']:
        old=projected[b][t];v=rng.randrange(A-1);v+=v>=old
        projected[b][t]=v;changes.append(dict(body=b,position=t,before=old,after=v))
    assert all(projected[a[0]][a[1]]==projected[b[0]][b[1]] for a,b in br['fixed_background']+br['retained_copy_equalities'])
    assert all(lcp(projected[i],projected[j])==d for i,j,d in PAIRS)
    assert all(v['before']!=v['after'] for v in changes)
    # Every nominal copy cell is equal unless incident to one selected edit;
    # every incident comparison is actually changed, not merely unconstrained.
    holes=set(map(tuple,br['edit_cells']))
    for w in br['windows']:
        for k in range(w['n']):
            a=(w['i'],w['s']+k);b=(w['j'],w['t']+k)
            assert (projected[a[0]][a[1]]==projected[b[0]][b[1]])==(a not in holes and b not in holes)
    return projected,dict(prose_draw_offsets=draws,changes=changes,projection='Full-copy equality components, lexicographically first original prose cell; then two different-letter edits. Background fixed. P/T describe pre-projection prose, not a natural unedited passage.')

def validate_key(law,deck,moves):
    assert sorted(deck)==list(range(N)) and len(moves)==A
    assert all(sorted(u)==list(range(N)) for u in moves)
    assert all(moves[a][r]!=READERS[a] for a in range(A) for r in READERS)
    if law!='C0nd':
        T=[[(x-1)%N for x in u] for u in moves]
        assert legal(T) if law=='L1249' else wide_legal(T,N,A,int(law[1:]))

def packet(law,language,model,seed,corpus,book_index=0,q=.75):
    assert law in LAWS and language in ('en','fi') and model in ('P','T')
    book,body=corpus[language][book_index%len(corpus[language])]
    text,provenance=source(body,seed,model,q)
    key_seed=seed+10**13*(LAWS.index(law)+1)
    deck,moves,meta=key(law,key_seed);validate_key(law,deck,moves)
    ct=encode(text,deck,moves)
    assert all(lcp(ct[i],ct[j])==d for i,j,d in PAIRS)
    assert all(x!=y for row in ct for x,y in zip(row,row[1:]))
    solver=dict(ciphertext=ct,n=N,a=A,readers=READERS,body_order=NAMES,
                openings=[dict(i=i,j=j,length=lcp(ct[i],ct[j])) for i in range(9) for j in range(i+1,9)],detected_windows=discover(ct))
    answer=dict(seed=seed,key_seed=key_seed,law=law,language=language,model=model,template_q=q if model=='T' else None,book=book,book_index=book_index,plaintext=text,reset_deck=deck,moves=moves,key_metadata=meta,source=provenance)
    return solver,answer

def roundtrip(solver,answer):
    text=answer['plaintext'];deck=answer['reset_deck'];moves=answer['moves'];ct=solver['ciphertext']
    assert physical(text,deck,moves)==ct
    assert persistent_decode(ct,deck,moves)==text
    return dict(physical_reencryption=True,known_key_plaintext_roundtrip=True,characters=sum(L),no_doubles=True)

def main():
    p=argparse.ArgumentParser();p.add_argument('--seed',type=int,required=True);p.add_argument('--language',choices=['en','fi'],required=True);p.add_argument('--model',choices=['P','T'],default='T');p.add_argument('--law',choices=LAWS,default='L1249');p.add_argument('--sources',type=Path,default=R/'SOURCES.json');p.add_argument('--book-index',type=int,default=0);p.add_argument('--solver-out',type=Path,required=True);p.add_argument('--answer-out',type=Path,required=True);args=p.parse_args()
    # Answers must stay in ignored task-owned generated storage.
    assert args.answer_out.resolve().is_relative_to(G.resolve())
    solver,answer=packet(args.law,args.language,args.model,args.seed,corpora(args.sources),args.book_index)
    answer['verification']=roundtrip(solver,answer)
    write(args.answer_out,answer);write(args.solver_out,solver)
    print(json.dumps(dict(solver=pin(args.solver_out),answer=pin(args.answer_out))))
if __name__=='__main__':main()
