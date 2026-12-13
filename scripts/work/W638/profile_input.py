"""Generate input for the independent unpruned traversal workload estimate."""
from draws import *

for c in generate(sources()[0],'development',False):
    for p in running.PAIRS:
        w=emit(c['plain'],(*p,c['key'][2]))
        if samples.full(w):
            for b in w:
                print(len(b),*b)
