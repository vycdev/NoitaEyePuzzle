# Independent test matrix fixed before importing or executing the producer.
# Each row is (body, source, width, assignment cases).
CASES = [
    ((0,), '', 3, ({}, {'unused':'x'})),
    ((0,), 'a', 3, ({}, {0:'a'}, {0:'aa'})),
    ((0,), 'aaaa', 3, ({}, {0:'a'}, {0:'aa'}, {0:'aaa'})),
    ((0,1), 'a  .*\\n', 3, ({}, {0:'a'}, {1:' .*'}, {0:'a',1:'\\n'})),
    ((0,1,0), 'aaa--a.*\\n', 3, ({}, {0:'a'}, {1:'--'}, {0:'a',1:'.*\\n'})),
    ((4,9,4), 'x y\t\n', 2, ({}, {4:'x',9:' y'}, {4:'y',9:'x'})),
    ((0,1,2), 'ababa', 3, ({}, {0:'a',1:'b',2:'a'}, {0:'a',1:'ba',2:'b'})),
    ((1,1,0), 'x\n.**x', 3, ({}, {1:'x',0:'\n.'}, {1:'',0:'q'})),
]
# Exhaustive whole-body scalar oracle: assigned labels emit their literal;
# every unassigned occurrence emits an independent 1..width substring.
def scalar_starts(body, source, width, assigned):
    starts = []
    for start in range(len(source)+1):
        frontier = {start}
        for label in body:
            nxt = set()
            if label in assigned:
                unit = assigned[label]
                nxt.update(p+len(unit) for p in frontier if source.startswith(unit,p))
            else:
                for p in frontier:
                    nxt.update(p+n for n in range(1,width+1) if p+n <= len(source))
            frontier = nxt
        if frontier:
            starts.append(start)
    return starts
