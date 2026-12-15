"""Independent draw and decision replay, and crossed filter diagnostics."""
from common import *
import source_replay as SR
import json
from time import perf_counter
from operator import itemgetter

MODES = ("plain","veto","spans","interior")


def regen(lang,law,i):
    book,abc = SR.BOOK[lang],W.TEXT[lang][1]
    rng = stream("main",lang,law,i)
    raw,ks,retries = SR.letters(rng,"N",book)
    state = rng.getstate()
    no = SR.emit(rng,law,len(abc),raw)
    order = iter(rng.sample(range(9),8))
    whole,edited = list(raw),list(raw)
    planted = []
    for p,q in zip(order,order):
        a,b = 0,0
        while a==b:
            a = 49+rng.randrange(L[p]-92)
            b = 49+rng.randrange(L[q]-92)
        seq = raw[p][a:a+44]
        whole[q] = raw[q][:b]+seq+raw[q][b+44:]
        j = 10+rng.randrange(24)
        new = rng.choice(bytes(range(seq[j]+1,len(abc))) + bytes(range(seq[j])))
        edited[q] = whole[q][:b+j]+bytes([new])+whole[q][b+j+1:]
        assert new!=seq[j] and a!=b
        if p<q:
            planted.append((p,a,q,b,j))
        else:
            planted.append((q,b,p,a,j))
    triples = []
    for tex in (edited,whole,raw):
        rng.setstate(state)
        flat = bytes(SR.emit(rng,law,len(abc),tex)) if tex!=raw else bytes(no)
        triples.append((selection.split(flat),tex))
    return triples,planted


def seedhits(r):
    n = replay.seeds(b"".join(r),replay.size,replay.buf,replay.CAP)
    return sorted(tuple(replay.buf[j:j+6]) for j in range(0,n*6,6))


def variants(rows,hits):
    # Zero-based indices, mark all original overlaps. A compatible union
    # would imply each shorter maximal interval could have grown.
    coverage = Counter()
    seen = defaultdict(int)
    for p,a,q,b,n,r in hits:
        i,k = a-1,b-1
        x,y = rows[p][i:i+n],rows[q][k:k+n]
        for j in range(n):
            pair = p,i+j,q,k+j
            coverage[pair]+=1
            if 4<=j<n-4:
                seen[pair] = max(seen[pair],len(set(x[:j]) & set(x[j+1:])))
                assert len(set(x[:j]) & set(x[j+1:]))==len(set(y[:j]) & set(y[j+1:]))
    out = {}
    for mode in MODES:
        blocks = defaultdict(list)
        for (p,a,q,b),d in seen.items():
            if mode in ("spans","interior") and d<2:
                continue
            if mode in ("veto","interior") and coverage[p,a,q,b]!=1:
                continue
            blocks[p,q,b-a].append(a)
        picked = set()
        for (p,q,d),run in blocks.items():
            for _,group in groupby(enumerate(sorted(run)), lambda v:v[1]-v[0]):
                col = list(map(itemgetter(1),group))
                if len(col)>=8:
                    picked.update((p,t,q,t+d) for t in col)
        out[mode] = picked
    return out


def evaluate(edges,tx,plants,arm):
    wrong = {e for e in edges if tx[e[0]][e[1]]!=tx[e[2]][e[3]]}
    obs = Counter(useful_copies=0,correct_in=0,packets=1,nonempty=int(bool(edges)),pairs=len(edges),wrong=len(wrong),
                  error=int(bool(wrong)),clean=int(bool(edges) and not wrong))
    body,diag = set(),set()
    if arm!="none":
        for p,a,q,b,j in plants:
            block = [(p,a+t,q,b+t) for t in range(44)]
            body.update(block)
            diag.add((p,q,b-a))
            ok = ''.join('Y' if e in edges and e not in wrong else '.' for e in block)
            obs["useful_copies"]+=int('YYYYYYYY' in ok)
            obs["correct_in"]+=ok.count('Y')
    obs["useful"]=int(bool(obs["useful_copies"]))
    obs["safe_useful"]=int(not wrong and obs["useful"]>0)
    obs["edits"]=len(wrong & body)
    obs["side"]=sum((p,q,b-a) in diag for p,a,q,b in wrong-body)
    obs["other"]=len(wrong)-obs["edits"]-obs["side"]
    for k in ("edit","side","other"):
        obs[k+"_packets"]=int(obs[k+("s" if k=="edit" else "")]>0)
    return obs


def case(lang,law):
    start = perf_counter()
    fingerprint = hashlib.sha256()
    results = {a:{k:Counter() for k in MODES} for a in ARMS}
    diagnosis = defaultdict(Counter)
    example = None
    abc = W.TEXT[lang][1]
    orig = json.loads((OUT/(lang+"-"+law+".json")).read_text())
    for i in range(1000):
        triplets,plants = regen(lang,law,i)
        allsets = []
        for arm,(rows,tx) in zip(ARMS,triplets):
            fingerprint.update(b"".join(rows+tx))
            hits = seedhits(rows)
            choices = variants(rows,hits)
            allsets.append(choices)
            for name,edges in choices.items():
                results[arm][name].update(evaluate(edges,tx,plants,arm))
        r,t = triplets[0]
        for p,a,q,b,j in plants:
            x,y = r[p][a:a+44],r[q][b:b+44]
            edit = p,a+j,q,b+j
            def iso(x,y):
                return len(set(x))==len(set(y))==len(set(zip(x,y)))
            assert iso(x[:j],y[:j]) and iso(x[j+1:],y[j+1:])
            full = iso(x,y)
            omit = iso(x[:j]+x[j+1:],y[:j]+y[j+1:])
            status = "whole" if full else ("gap_only" if omit else "flanks_disagree")
            prev = (x[j],y[j]) in zip(x[:j],y[:j])
            post = (x[j],y[j]) in zip(x[j+1:],y[j+1:])
            assert not prev
            if full:
                assert x[j] not in x[:j] and y[j] not in y[:j]
            rec = diagnosis[status]
            rec["copies"]+=1
            rec["post_pair"]+=int(post)
            for name in MODES:
                e = edit in allsets[0][name]
                u = edit in allsets[1][name]
                rec[name]+=e
                rec[name+"_mate"]+=u
                rec[name+"_both"]+=u and e
            if full and edit in allsets[0]["interior"] and example is None:
                run = next(run for run in I.runs({(u,v+1,w,z+1) for u,v,w,z in allsets[0]["interior"]})
                           if run[0]==p and run[2]==q and run[3]-run[1]==b-a and run[1]<=a+j+1<run[1]+run[4])
                txs,ky,pls,draws,retries = sample(lang,law,i)
                assert encode(law,ky,txs[0],True)==r
                assert [bytes(s) for s in txs[0]]==t
                example = dict(packet=i,copy=[NAMES[p],a+1,NAMES[q],b+1],offset=j,run=run,
                               changed_pair=[abc[t[p][a+j]],abc[t[q][b+j]]],x=list(x),y=list(y),
                               repeats_over_edit=sorted(set(zip(x[:j],y[:j])) & set(zip(x[j+1:],y[j+1:]))))
    assert fingerprint.hexdigest()==orig["sha256_rows_then_letters"]
    for a in ARMS:
        for name in ("plain","interior"):
            assert results[a][name]==Counter(orig["arms"][a][name]), (a,name,results[a][name],orig["arms"][a][name])
    return dict(ablation=results,diagnosis=diagnosis,example=example,
                digest_match=True,seconds=round(perf_counter()-start,3))


def main():
    start = perf_counter()
    got = {}
    for lang,law in CELLS:
        res = case(lang,law)
        print(lang,law,res["seconds"],dict(res["diagnosis"]),flush=True)
        got[lang+"-"+law] = res
    plan = SR.header()
    for i in range(99):
        alt = SR.labels(stream("N3",i),plan)
        assert alt==b"".join(bytes(row[1:]) for row in W.n3_packet(stream("N3",i)))
    rows = [bytes(row[1:]) for row in I.E]
    choices = variants(rows,seedhits(rows))
    import main as primary
    tables = {name:primary.table({(p,a+1,q,b+1) for p,a,q,b in ed}) for name,ed in choices.items()}
    obs = json.loads((OUT/"decision.json").read_text())
    for name in ("plain","interior"):
        assert json.loads(json.dumps(tables[name]))==obs["eye"][name]
    save("diagnose.json",dict(cases=got,eye=tables,n3_replayed=99,seconds=round(perf_counter()-start,3)))


if __name__=="__main__":
    main()
