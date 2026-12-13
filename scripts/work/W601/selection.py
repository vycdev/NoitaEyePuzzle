"""Dynamic minimum remaining values selection for sparse padded embeddings."""
from bisect import bisect_left


def choose(bank,types,distinct=True):
    def visit(remaining,used,path):
        if not remaining:
            return path
        best = None
        for c in remaining:
            options = []
            for v,row in bank[c]:
                if distinct and v in used:
                    continue
                for a,b in row:
                    j = bisect_left(path,(a,))
                    if (j and path[j-1][1]>b) or (j<len(path) and path[j][1]<b):
                        break
                else:
                    options.append((v,row))
                    if best is not None and len(options)>=len(best):
                        break
            if not options:
                return None
            if best is None or len(options)<len(best):
                best = options
                letter = c
        for v,row in best:
            out = visit([c for c in remaining if c!=letter],used|{v},sorted(path+row))
            if out is not None:
                return out
    return visit(types,set(),[])
