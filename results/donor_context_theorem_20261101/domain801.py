"""Complete finite menu, frozen before pilot outcomes. No sampling."""
from itertools import product
from model801 import construct

THRESHOLDS=((3,0),(3,1),(4,0),(4,1))
def plans2():
    # write=(body,start,book,book_start,requested_length,donor)
    return [[],[(0,0,0,0,3,'A'),(1,1,0,0,3,'A')],
            [(0,1,0,0,2,'A'),(1,2,0,0,2,'A')],
            [(0,0,0,0,2,'A'),(1,1,0,0,2,'A'),
             (0,2,0,0,2,'B'),(1,0,0,0,2,'B')],
            [(0,3,0,0,3,'A'),(1,1,0,0,3,'A')],
            [(0,0,0,0,3,'A'),(1,1,0,0,3,'A'),(0,1,0,1,2,'B')]]

def plans3():
    return [[],[(0,0,0,0,2,'A'),(1,0,0,0,2,'A'),
                (1,1,0,0,2,'B'),(2,0,0,0,2,'B')],
            [(0,0,0,0,2,'A'),(1,1,0,0,2,'A'),
             (1,0,0,1,2,'B'),(2,1,0,1,2,'B')]]

def domain(slice_limit=None):
    for bodycount,n,bookn,plans in ((2,4,4,plans2()),(3,3,3,plans3())):
        words=[''.join(x) for x in product('ab',repeat=n)]
        for bi,letters in enumerate(product('ab',repeat=bookn)):
            if slice_limit is not None and bi>=slice_limit:break
            book=''.join(letters)
            for basei,bases in enumerate(product(words,repeat=bodycount)):
                for pi,plan in enumerate(plans):
                    yield f'{bodycount}:{bi}:{basei}:{pi}',construct(list(bases),[book],plan)

COUNTS=dict(two_body_constructs=16*16**2*6,three_body_constructs=8*8**3*3,
            constructs=36864,thresholds=4,evaluations=147456,
            pilot_constructs=16**2*6+8**3*3,pilot_evaluations=12288,
            category_orders=24)
