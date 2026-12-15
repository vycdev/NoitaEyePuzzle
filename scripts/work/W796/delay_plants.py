"""Fresh hidden-delay mixture, generating cell only."""
from affine import verify_cell
import core as c
import statistics
import time

tic = time.monotonic()
rows = []
for lang,q in c.STRATA:
    v = []
    for i in range(999):
        rand = c.rng('delay','plant',lang,q,i)
        A = len(c.W.TEXT[lang][1])
        retries = 0
        while True:
            j,f,d,gap = rand.randrange(3),rand.choice((1,3)),rand.randrange(4),rand.randrange(65536)
            offset = [9,82,83][j]+gap
            B = c.BASE[j!=0]
            S,_ = c.m.H.shuffle(c.m.START*pow(c.m.M,offset,c.m.P)%c.m.P)
            bank = c.m.Banks(S,A)
            if bank.total:
                break
            retries+=1
        sign = [int(c.plus(x,d)) for x in c.I]
        num,den = verify_cell(rand,lang,q,f,B,S,sign,bank)
        rows.append([lang,q,j,f,d,gap,retries,num,den])
        v.append(num/den)
    print(lang,q,sum(x>.02 for x in v),min(v),statistics.median(v),time.monotonic()-tic,flush=True)
c.m.table('delay_plants.tsv','lang q stop frame d delay retries num den'.split(),rows)
