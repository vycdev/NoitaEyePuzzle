"""Reproduce the24 independent brute-force ball-rule comparisons."""
import random
from fractions import Fraction
from solver289 import ball_center,aligned_distance
from common import save,clock

def main():
    r=random.Random(289030000);checks=[]
    for a in (3,4):
        for trial in range(12):
            texts={tuple(r.randrange(a) for _ in range(25)):Fraction(r.randrange(1,20),37) for _ in range(12)}
            radius=r.randrange(4,22)
            expected={x:sum(w for y,w in texts.items() if aligned_distance(x,y,a)<=radius) for x in texts}
            best=min(x for x,w in expected.items() if w==max(expected.values()))
            assert ball_center(texts,a,radius)==best
            checks.append(dict(a=a,trial=trial,radius=radius,match=True))
    save('BALL_OPTIMIZATION_CHECK.json',dict(status='PASS',checks=checks,checkpoint=clock('ball_rule_check')))
    print('24 exact ball-rule comparisons pass')
if __name__=='__main__':main()
