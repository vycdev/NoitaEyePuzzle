from threshold import *
# Use the row-pair column of the CSV to rebuild the weakest clauses directly.
def edges(k):
    groups={}
    for r in csv.DictReader(open('data/derived/trigrams.csv')):
        if int(r['index'])>=2:
            groups.setdefault((r['message'],r['row_pair']),[]).append(int(r['value']))
    return [p[t:t+k] for p in groups.values() for t in range(len(p)+1-k)]

def main():
    t=time.monotonic()
    E=edges(4); signs=sorted(set(sum(E,[])))
    b,c=verify([[signs.index(v) for v in e] for e in E],len(signs),len(signs))
    assert b=='-'
    print(len(E),len(signs),c,time.monotonic()-t)
    (D/'replay.json').write_text(json.dumps(dict(width=4,windows=len(E),signs=len(signs),nodes=c,seconds=time.monotonic()-t))+'\n')
if __name__=='__main__': main()
