"""Known-block permutation controls on a fresh balanced cohort."""
import hashlib
import time
from joins import LANG, books_and_tables, sample, intervals, write
from rank578 import scorer


def block_bags(cuts,width):
    result = []
    for w,a,b in cuts:
        pieces = ["".join(w[j:min(j+width,b)]) for j in range(a,b,width)]
        result.append((w[:a],pieces,w[b:],w[a:b]))
    return result


def event(bags,g,inspect=False):
    packet = []
    stats = [0]*4
    for l,p,r,words in bags:
        if inspect:
            idx = list(range(len(p)))
            g.shuffle(idx)
            out = [p[j] for j in idx]
            # Use explicit indices even if two blocks have identical spelling.
            k = 0
            pieces = []
            for block in p:
                u = k
                n = 0
                while n<len(block):
                    n += len(words[k])
                    k += 1
                pieces.append(range(u,k))
            indices = [j for i in idx for j in pieces[i]]
            assert sorted(indices)==list(range(len(words)))
            assert "".join(out)=="".join(words[j] for j in indices)
            stats[0] += sum(words[i]!=words[j] for i,j in enumerate(indices))
            stats[1] += len(indices)
            stats[2] += sum(j!=i+1 for i,j in zip(indices,indices[1:]))
            stats[3] += len(indices)-1
        else:
            out = p.copy()
            g.shuffle(out)
        packet.append(l+out+r)
    return packet,stats


def evaluate(cuts,g,score):
    original = score([w for w,a,b in cuts])
    trials,stats,checks = [],[],[]
    for width in range(1,5):
        bags = block_bags(cuts,width)
        fixed = [l+p+r for l,p,r,_ in bags]
        # Merging words into blocks removes terms internal to each block.
        # Add them back for comparison with the width-one references.
        internal = original-score(fixed)
        target,changes = event(bags,g,True)
        y = internal+score(target)
        refs = [internal+score(event(bags,g)[0]) for _ in range(199)]
        if width==1:
            baseline = refs
        trials.extend([1+sum(v>=u for v in sample) for u,sample in
                       ((original,refs),(y,refs),(y,baseline))])
        stats.append(changes)
        checks.extend([original,y,*refs])
    return trials,stats,hashlib.sha256(str(checks).encode()).hexdigest()


def main():
    t = time.monotonic()
    books,tables = books_and_tables()
    report,groups = {},{}
    for lang in LANG:
        score = scorer(lang,tables[lang])
        groups[lang] = [[] for _ in range(25)]
        rows = []
        for i in range(800):
            g,r,x,cuts = sample(books[lang],lang,"scale",i,26+i//32)
            ranks,stats,digest = evaluate(cuts,g,score)
            groups[lang][r-26].append([int(k<=10) for k in ranks])
            rows.append([r,x,ranks,stats,digest])
        write(lang+"_scale.json",rows)
        counts = [list(map(sum,zip(*v))) for v in groups[lang]]
        totals = list(map(sum,zip(*counts)))
        moves = [list(map(sum,zip(*(row[3][k] for row in rows)))) for k in range(4)]
        report[lang] = dict(clusters=counts,counts=totals,changes=moves,
                            passed=[a>=640 and b<=80 for a,b in zip(totals[::3],totals[1::3])])
        print(lang,totals,time.monotonic()-t,flush=True)
    report["ci"] = intervals(groups,"boot-E")
    report["seconds"] = time.monotonic()-t
    write("scale.json",report)


if __name__=="__main__":
    main()
