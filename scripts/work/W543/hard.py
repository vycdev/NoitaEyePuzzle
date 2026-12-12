"""Fresh matched native and foreign controls with fixed edge fragments."""
from screen import *
import recount543 as replay


def hard(verse,starts,rng):
    cuts = []
    invariant = []
    packets = {a:[] for a in ARMS}
    attempts = 0
    for i,n in zip(starts,LENGTHS):
        words = verse.cut(i,n)
        left = int(i>0 and i not in verse.ends)
        stop = len(words)-int(i+n not in verse.ends)
        assert stop-left>=2
        cuts.append((words,left,stop))
        packets["intact"].append("".join(words))
        invariant.extend(w for w in words if len(w)>=4)
        indices = list(range(len(words)))
        for k in range(1,1001):
            order = indices[left:stop]
            rng.shuffle(order)
            ix = indices[:left]+order+indices[stop:]
            if all(y!=x+1 for x,y in zip(ix,ix[1:])):
                break
        else:
            raise RuntimeError("word permutation cap")
        attempts = max(attempts,k)
        assert sorted(ix)==indices and ix[:left]==indices[:left] and ix[stop:]==indices[stop:]
        twin = "".join(words[u] for u in ix)
        packets["words"].append(twin)
    for words,l,h in cuts:
        inside = list("".join(words[l:h]))
        rng.shuffle(inside)
        packets["letters"].append("".join(words[:l]+inside+words[h:]))
    for p,w,b in zip(*packets.values()):
        assert sorted(p)==sorted(w)==sorted(b)
    return packets,invariant,attempts


def main():
    start = time.monotonic()
    books = {k:load(k) for k in LANG}
    tables = train(books)
    models = {k:replay.Model(replay.parse(k),PALETTES[k]) for k in LANG}
    cuts = json.loads((OUT/"screen.json").read_text())["threshold"]
    out = {}
    maxerr = tries = 0
    for src in LANG:
        rows = []
        for r in range(26,51):
            verse = books[src][r]
            for t in range(32):
                rng = seed("hard-"+src,32*(r-26)+t)
                starts = [rng.randrange(len(verse.text)-n+1) for n in LENGTHS]
                packets,same,attempts = hard(verse,starts,rng)
                tries = max(tries,attempts)
                n = sum(len(w)-3 for w in same)
                row = dict(r=r,within=n)
                for j in LANG:
                    scores = {a:score(p,j,tables) for a,p in packets.items()}
                    for a,p in packets.items():
                        v = models[j].score(p)
                        maxerr = max(maxerr,abs(v-scores[a]))
                        assert maxerr<1e-10 and (v>=cuts[j])==(scores[a]>=cuts[j])
                    fixed = sum(sum(models[j].series(w)) for w in same)
                    row[j] = dict(**scores,within_log_sum=fixed)
                rows.append(row)
        out[src] = rows
        for j in LANG:
            print(src,j,"fixed",sum(x["within"] for x in rows)/800000,flush=True)
            for a in ARMS:
                counts = [sum(x[j][a]>=cuts[j] for x in rows if x["r"]==r) for r in range(26,51)]
                print(a,sum(counts),min(counts),max(counts),
                      sum(x[j][a] for x in rows)/800,flush=True)
            fixed = sum(x[j]["within_log_sum"] for x in rows)
            n = sum(x["within"] for x in rows)
            print("within, across I, across W",fixed/n,
                  *[(sum(x[j][a]*1000 for x in rows)-fixed)/(800000-n)
                    for a in ("intact","words")],flush=True)
    out.update(seconds=time.monotonic()-start,max_tries=tries,max_error=maxerr)
    print(out["seconds"],tries,maxerr)
    write("hard.json",out)


if __name__=="__main__":
    main()
