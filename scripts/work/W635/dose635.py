"""Disjoint held text, same keys and assignment lists. Run once per edition."""
import sys,json,time,struct,hashlib
from collections import defaultdict
from bisect import bisect_left
from common import OUT,TMP,t,lit,rep
from main import vector,source
from verify_fresh import lib,edges,out,C

def tables(lang):
    book=t.verse.book(lang)
    rows,vocab,index=lit.dictionary(lang)
    starts={k:a[::-1] for k,a in index.items()}
    return book,(rows,vocab,index),starts

def draw(book,dct,starts,tokens,blocked,base,i,j,literal):
    rows=dct[0] if literal else book[0]
    suffix='-E' if literal else '-B'
    g=t.rng(base+suffix,i)
    avail=list(range(17,34) if literal else range(33,50))
    if j==0: first=g.sample(avail,9)
    result=[]
    coords=[]
    for p,n in enumerate(t.L):
        m=n-1
        for k in ([first[p]] if not j else g.sample(avail,len(avail))):
            row=rows[k]
            if j==0:
                pos=(g.choice([a for a in dct[2][k,m] if row[a]!=tokens[66]]) if literal
                     else g.randrange(len(row)-m+1))
            else:
                cuts=sorted(blocked[k])
                gaps=[(a,b-m+1) for a,b in zip([0]+[v for u,v in cuts],[u for u,v in cuts]+[len(row)]) if a+m<=b]
                if not gaps: continue
                if literal:
                    idx=starts[k,m]
                    legal=[a for lo,hi in gaps for a in idx[bisect_left(idx,lo):bisect_left(idx,hi)]
                           if row[a]!=tokens[66]]
                    if not legal: continue
                    pos=g.choice(legal)
                else:
                    drawnum=g.randrange(sum(b-a for a,b in gaps))
                    for a,b in gaps:
                        if drawnum<b-a:
                            pos=a+drawnum
                            break
                        drawnum-=b-a
                    else: raise AssertionError
            assert k in avail and 0<=pos<=len(row)-m
            avail.remove(k)
            blocked[k].append((pos,pos+m))
            coords.append([k,pos])
            piece=row[pos:pos+m]
            if literal:
                y=[66]+[tokens.index(x) for x in piece]
                assert all(a!=b for a,b in zip(y,y[1:]))
                result.append(y)
            else: result.append(piece)
            break
        else: raise ValueError((base,i,p,'no legal window'))
    return result,coords

def score(y,name,i):
    v=vector(y,name,i)[1]
    wire=b''.join(map(bytes,y))
    words=(C.c_uint32*8)(*struct.unpack('>8I',rep.seed(name,i).to_bytes(32,'big')))
    buf=C.create_string_buffer(199*1027)
    rep.lib.regenerate(words,wire,rep.geometry,buf)
    lib.recount(wire+buf.raw,edges,out)
    assert list(out)==v
    return v

def run(tag,tables):
    book,dct,starts=tables
    fresh='fresh-'+tag
    tic=time.monotonic()
    lists=[json.loads((OUT/(fresh+'.json')).read_text())['data']['blind'],
           json.loads((OUT/('hard-'+tag+'.json')).read_text())]
    with (TMP/('dose-'+tag+'.jsonl')).open('w') as f:
        for i,line in enumerate((TMP/(fresh+'.jsonl')).open()):
            key,vec=json.loads(line)
            g,k=t.pools(book[1],fresh+'-key',i)
            h,o=t.pools(book[1],fresh+'-new',i)
            assert all(key[u]==k[u] for u in t.K)
            tokens=t.rng(fresh+'-tokens',i).sample(dct[1],83)
            taken=[defaultdict(list),defaultdict(list)]
            needed={z:sorted({q for d in lists for x in d[i][a] for q in x[:2]}) for z,a in zip('BCE','AAD')}
            data=[]
            for j in range(8):
                name=('dose-'+tag+'-'+str(j)) if j else fresh
                b,bc=draw(book,dct,starts,tokens,taken[0],name,i,j,False)
                e,ec=draw(book,dct,starts,tokens,taken[1],name,i,j,True)
                if not j:
                    assert b==source(book,'B',fresh,i) and e==source(dct,'E',fresh,i,tokens)
                wire=[t.verse.encode(b,pools,pkey,t.rng(name+'-emit'+z,i),tag.endswith('cycle'))
                      for pools,pkey,z in [(g,k,'B'),(h,o,'C')]]+[e]
                values={}
                for z,y in zip('BCE',wire):
                    r=score(y,name+'-M'+z,i) if j else vec[z][1]
                    values[z]=[r[q] for q in needed[z]]
                data.append([bc,ec,values])
            # Audit using individual coordinates, without the interval logic.
            for s in range(2):
                cells={(k,a) for entry in data for (k,pos),n in zip(entry[s],t.L) for a in range(pos,pos+n-1)}
                assert len(cells)==8*1018 and all(len({k for k,_ in entry[s]})==9 for entry in data)
            print(json.dumps([needed,data],separators=(',',':')),file=f,flush=True)
            if i%32==31: print(tag,i+1,time.monotonic()-tic,flush=True)
    assert i==255
    (OUT/('dose-'+tag+'.json')).write_text(json.dumps(dict(seconds=time.monotonic()-tic,
          keys=256,extraPackets=256*21,graphsChecked=256*21*200,positionsPerSeries=8144))+'\n')

if __name__=='__main__':
    for lang in sys.argv[1:]:
        data=tables(lang)
        for tag in [lang+'-cycle',lang+'-iid']: run(tag,data)
