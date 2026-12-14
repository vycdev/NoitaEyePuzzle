"""Supply all 83 permutations. No choice or fitting of letter names."""
import screen as s
import replay as r
from timing import variants, generate

def wide(audit):
    if audit:
        streams=((tag,[r.shuffled(state(i,i*82)) for i in range(83)])
                 for tag,state in r.schedules())
    else:
        streams=((tag,s.rows(tag,[s.I]*83)) for tag in s.SCHEDULES)
    for tag,rows in streams:
        for mode,qs in variants(rows,audit):
            yield tag+'_'+mode,0,qs,[]

if __name__=='__main__':
    generate('width',wide)
