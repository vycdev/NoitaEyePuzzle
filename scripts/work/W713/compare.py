"""Recheck the block reduction on frozen full-width inputs."""
from random import Random
import ctypes as C
from time import perf_counter,process_time
import frames
import feature
import field


def main():
    before,wall = process_time(),perf_counter()
    lib = C.CDLL(str(frames.ROOT/'generated/work_W713/compare.dylib'))
    fn = lib.compare_blocks
    fn.argtypes = [C.c_int,C.c_char_p,C.POINTER(C.c_int)]
    fn.restype = C.c_int
    rng = Random(713)
    count = 0
    inputs = frames.inputs()
    decks = frames.decks()
    for b,f,u in frames.MACHINES:
        y,error = frames.packet(decks[b],f,u,inputs)
        assert not error
        for basis in feature.kernel(y,8,22 if f=='F2' else 24,3):
            values = [[0 if r==0 else v[81*j+r-1] for v in basis] for r in range(82) for j in range(9)]
            data = bytes(x for row in values for x in row)
            sums = [[sum(col)%3 for col in zip(*values[j::9])] for j in range(9)]
            centered = [field.packed(enumerate(x-y for x,y in zip(row,sums[i%9])),3)
                        for i,row in enumerate(values)]
            for _ in range(64):
                ids = rng.sample(range(82),4)
                p = [None]*len(basis)
                total = field.ZERO
                for r in ids:
                    total = field.plus(total,centered[9*r],3)
                    for j in range(1,9):
                        field.insert(p,centered[9*r+j],3)
                field.insert(p,total,3)
                assert p.count(None)==fn(len(basis),data,(C.c_int*4)(*ids))
                count += 1
    result = dict(quartets=count,forms=count*2*82*9,cpu=round(process_time()-before,3),
                  seconds=round(perf_counter()-wall,3))
    print(result)
    frames.save('compare.json',result)


if __name__=='__main__':
    main()
