"""Containment test for all short Unicode-sorted keyword moves."""
import argparse
from math import comb
import subprocess
import time
from inputs703 import ROOT, deals, eyes, books, banks, EN, FI, save
from machines import SELECTORS, encrypt_text

TEMP = ROOT / 'generated/work_W703'


def execute(msgs, decks, start, end, pattern=(), fast=False, part=0):
    data = bytearray()
    for msg in msgs:
        data.extend(len(msg).to_bytes(2,'little'))
        data.extend(msg)
    for deck in decks.values():
        data.extend(deck)
    for x in (start, end, *pattern):
        data.extend(x.to_bytes(2,'little'))
    cmd = [TEMP/'patterns'] + (['fast',str(part)] if fast else [])
    proc = subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    proc.stdin.write(data)
    proc.stdin.close()
    for line in proc.stdout:
        n, dt, count, *rest = line.split()
        cells = list(map(int,rest))
        assert len(cells) == 157
        yield dict(length=int(n), seconds=float(dt), patterns=int(count),
                   by_groups=cells[:11], e3=cells[11:59], packet=cells[59:107], checks=cells[107:155],common=cells[-2],early=cells[-1])
    assert proc.wait()==0


def plant(decks,fast=False):
    texts = books()
    total = 0
    for word in ('NOITA', 'KOLMISILMÄ', 'ÄÄÖÅ', 'ABAB', 'A'):
        order = sorted(set(word))
        pattern = [order.index(c) for c in word]
        for inv,g,d in banks(word,'unicode_sort'):
            for s,sel in enumerate(SELECTORS):
                b = total%8
                deck = tuple(decks.values())[b//4]
                msgs = []
                for i in range(9):
                    f = 3 if b&2 else 1
                    frame = (deck[74+i],66,5)[:f]
                    j = (total//2)%3
                    offset = 30000+234*i
                    sample = texts[int(j!=0)][offset:offset+118] + (EN if j==0 else FI)
                    msgs.append(encrypt_text(sample,word,i%2,j,frame,deck,b&1,d,sel,len(word)))
                (rep,) = execute(msgs,decks,0,len(word),pattern,fast)
                assert rep['packet'][24*inv+8*s+b] == 1
                assert rep['checks']==[1]*48
                total += 1
    return total


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('lo',type=int)
    parser.add_argument('hi',type=int)
    parser.add_argument('--fast', action='store_true')
    parser.add_argument('--part', type=int, default=0, choices=(0,1,2))
    args = parser.parse_args()
    assert not args.part or args.fast and args.lo>=2
    start = time.monotonic()
    decks = deals()
    np = plant(decks,args.fast)
    print('packets', np, 'seconds', time.monotonic()-start, flush=True)
    for rep in execute(eyes(decks)[1], decks, args.lo,args.hi,fast=args.fast,part=args.part):
        n = rep['length']
        counts = [sum((-1)**(g-k)*comb(g,k)*k**n for k in range(g+1)) for g in range(11)]
        if args.part:
            tied = [sum((-1)**(g-k)*comb(g,k)*k**(n-1) for k in range(g+1)) for g in range(11)]
            counts = [(x+(-1 if args.part==1 else 1)*y)//2 for x,y in zip(counts,tied)]
        assert counts == rep['by_groups'] and sum(counts) == rep['patterns']
        assert all(c >= h >= p for c,h,p in zip(rep['checks'],rep['e3'],rep['packet']))
        print(n,rep['seconds'],rep['patterns'],sum(rep['e3']),sum(rep['packet']),sum(rep['checks']),flush=True)
        tag = f'_{args.part}' if args.part else ''
        if args.fast and n<10 and not args.part:
            import json
            ref = json.loads((ROOT / f'results/work/W703/orders_{n}.json').read_text())
            for key in ('patterns','by_groups','e3','packet'):
                assert ref[key] == rep[key]
            print('fast check',n,rep['common'],rep['early'],flush=True)
        else:
            save(f'orders_{n}{tag}.json',dict(rep,plant_packets=np))


if __name__ == '__main__':
    main()
