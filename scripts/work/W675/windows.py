"""Generate primary keys plus the other continuing orientations for windows.cpp."""
import screen as s
import replay as r
from timing import generate,variants

def window_inputs(audit):
    for (sched,book,kind),read,qs in (r.banks() if audit else s.primary()):
        tag=sched+'_'+str(len(book))+'_'+('first' if book[0]==' ' else 'last')+'_'+kind
        yield tag,0,qs,[read]
        if sched=='continue' and kind=='raw' and book[0]!=' ':
            for name,acts in variants(qs,audit):
                if name!='raw':
                    yield tag+'_'+name,0,acts,[bytes(q[0] for q in acts)]

if __name__=='__main__':
    generate('window',window_inputs)
