"""Minimal read-only helpers for the shared exact source likelihood."""
class old:
    @staticmethod
    def tree(pt):
        return [next((t for t,(a,b) in enumerate(zip(pt[i],pt[j])) if a!=b),min(len(pt[i]),len(pt[j]))) for i in range(len(pt)) for j in range(i+1,len(pt))]
def openings(p):
    mat=[[0]*9 for _ in range(9)];z=0
    for i in range(9):
        for j in range(i+1,9):mat[i][j]=mat[j][i]=p['prefix'][z];z+=1
    return list(map(max,mat))
