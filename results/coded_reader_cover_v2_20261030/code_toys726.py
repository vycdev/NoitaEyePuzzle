from common726 import *
import toy_controls726 as T
def main():
    clock('stage2_code_toys_before');toys=load(G/'toy_keys.json');nframes=0;nforks=0;inside=0;unequal=0
    inv={tuple(v):a for a,v in enumerate(T.CODE)}
    def parse(ds):
        letters=[];q=[]
        for d in ds:
            q.append(d)
            if tuple(q) in inv:letters.append(inv[tuple(q)]);q=[]
            else:assert tuple(q) in T.PREFIX
        return letters,q
    for toy in toys:
        k=toy['k'];U=k['actions'];read=k['read']
        for length in range(4):
            for letters in itertools.product(range(len(T.CODE)),repeat=length):
                digits=[d for a in letters for d in T.CODE[a]]
                for tail in ([],[1],[1,1],[2]):
                    frame=digits+tail;em=T.physical(k,frame)
                    # Independent inverse-position physical decode.
                    pos=T.inv(k['deck']);decoded=[]
                    for c in em:
                        a=read.index(pos[c]);decoded.append(a);back=T.inv(U[a]);pos=[back[x] for x in pos]
                    assert decoded==frame;ll,tt=parse(decoded);assert ll==list(letters) and tt==tail;nframes+=1
        for q in T.PREFIX:
            legal=[d for d in range(3) if T.delta(q,d) is not None]
            for a,b in itertools.combinations(legal,2):
                qa,qb=T.delta(q,a),T.delta(q,b)
                for L in range(1,5):
                    paths=T.paths(qa,qb,L);Q=set()
                    for w,c in paths:
                        x=read[c]
                        for d in reversed(w):x=U[d][x]
                        Q.add(x)
                    expected=all(U[a][x]!=U[b][x] for x in Q)
                    actual=all(T.physical(k,[*q,a,*w,c])[-1]!=T.physical(k,[*q,b,*w,c])[-1] for w,c in paths)
                    assert expected==actual;nforks+=1;inside+=bool(q);unequal+=qa!=qb
    save('CODE_TOY_CONTROLS.json',dict(status='PASS',prime_sizes=[7,11],keys=len(toys),physical_code_frames=nframes,legal_parser_fork_tests=nforks,inside_codeword_forks=inside,unequal_resulting_parser_forks=unequal,terminal_prefixes_tested=[[],[1],[1,1],[2]]))
    clock('stage2_code_toys_checkpoint')
if __name__=='__main__':main()
